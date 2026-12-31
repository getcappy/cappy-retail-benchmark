"""Materialize and verify the agent-visible Cappy project for a benchmark arm."""

from __future__ import annotations

import json
from urllib.error import HTTPError

from benchmarks.text_to_sql.config import REPO_ROOT, load_doris_config
from benchmarks.text_to_sql.runners.cappy import Cappy
from benchmarks.text_to_sql.testset import load_json, write_json

PAIRS = "cappy_question_sql_pairs"
ICL_PROFILES = ("cappy_schema_only", "cappy_semantic", PAIRS)
PROFILES = ("cappy", *ICL_PROFILES)


def canonical_profile(profile):
    # Read existing archives and accept old CLI commands without advertising the typo.
    return "cappy_semantic" if profile == "cappy_sematic" else profile


def profile_order(name):
    name = canonical_profile(name)
    return PROFILES.index(name) if name in PROFILES else len(PROFILES)


def documents(profile):
    profile = canonical_profile(profile)
    if profile not in PROFILES:
        raise ValueError(f"Unknown Cappy profile: {profile}")
    root = REPO_ROOT / "contexts"
    # Both suites use the same semantic documents in separate Cappy projects.
    context = root / ("cappy" if profile == "cappy_semantic" else profile)
    docs = {}
    for folder, relative_to in [(root / "tables", root), (context, context)]:
        for path in sorted(folder.rglob("*.md")):
            name = path.relative_to(relative_to).as_posix()
            if name in docs or path.is_symlink():
                raise ValueError(f"Unexpected context file: {path}")
            docs[name] = path.read_text(encoding="utf-8")
    if "agent.md" not in docs or sum(name.startswith("tables/") for name in docs) != 25:
        raise ValueError(f"Incomplete {profile} project context")
    return docs


def check_separation(docs, benchmark):
    context = "\n".join(docs.values())
    for q in load_json(benchmark)["questions"]:
        if q["question"] in context or q["expected_sql"] in context:
            raise ValueError(f"Evaluation question or reference SQL in context: q{q['id']}")


def check_project(app, docs):
    """Validate the read workspace, including unexpected visible files."""

    def paths(entries):
        for item in entries:
            if item["type"] == "file":
                yield item["path"].lstrip("/")
            else:
                yield from paths(item.get("children", []))

    tree = app.trpc("contextExplorer.getFileTree", {"workspace": "read"})
    visible = set(paths(tree["entries"])) - {"config.yaml", ".cappyignore"}
    if visible != set(docs):
        raise ValueError(f"Project context file mismatch: {sorted(visible ^ set(docs))}")
    for name, content in docs.items():
        remote = app.trpc("contextExplorer.readFile", {"path": name, "workspace": "read"})
        if remote["content"] != content:
            raise ValueError(f"Project context changed: {name}")


def project_config():
    config = load_doris_config()
    if config.database not in ("retail", "internal.retail"):
        raise ValueError("The Doris fixtures use internal.retail")
    return f"""databases:
  - type: doris
    name: contoso
    host: {json.dumps(config.host)}
    port: {config.port}
    catalog: internal
    database: retail
    schema_name: retail
    user: {json.dumps(config.user)}
    password: "{{{{ env('CONTOSO_READER_PASSWORD') }}}}"
    include: ["retail.*"]
    templates: [columns]
"""


def initialize(url, auth_file, profile, name, *, selection_dir=None):
    """Create a new project. A name collision never modifies the existing project."""
    docs = documents(profile)
    config = project_config()
    api = Cappy(url, "", auth_file)
    existing = api.trpc("project.listForCurrentUser", {"includeArchived": True})
    if any(p["name"] == name for p in existing):
        raise ValueError(f"Project {name!r} already exists. Choose a fresh --name.")
    project_id = api.trpc("project.createBuiltin", {"name": name}, mutation=True)["projectId"]
    print(f"Created {name} ({project_id})", flush=True)
    app = Cappy(url, project_id, auth_file)
    files = {**docs, "config.yaml": config, ".cappyignore": "config.yaml\n.meta/\n"}
    # These are the two template files in a newly created, empty Cappy project.
    for filename in ("agent.md", "config.yaml"):
        app.trpc("contextExplorer.deleteEntry", {"path": filename}, mutation=True)
    for filename, content in files.items():
        app.trpc(
            "contextExplorer.createFile",
            {"path": filename, "content": content},
            mutation=True,
        )
    app.trpc(
        "project.updateEnvVars",
        {"envVars": {"CONTOSO_READER_PASSWORD": load_doris_config().password}},
        mutation=True,
    )
    saved = app.trpc(
        "contextExplorer.commitChanges",
        {"paths": list(files), "message": "Install benchmark context"},
        mutation=True,
    )
    # Cappy 26.6 keeps the agent's read workspace on its previous commit.
    if isinstance(saved, dict) and saved.get("commit"):
        try:
            app.trpc("contextExplorer.pinReadCommit", {"commit": saved["commit"]}, mutation=True)
        except HTTPError as exc:
            if exc.code != 404:  # Older versions publish immediately without this route.
                raise
    check_project(app, docs)
    target = (selection_dir or REPO_ROOT / "runs") / f"project-{profile}.json"
    write_json(target, {"url": app.base, "project": project_id, "name": name})
    print(f"Verified {len(docs)} documents. Saved project selection to {target}.")
    return project_id
