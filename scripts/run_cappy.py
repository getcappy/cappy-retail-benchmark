"""Run a Cappy conversation per question and save the delivered answer."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchmarks.text_to_sql.runners.cappy import Cappy
from benchmarks.text_to_sql.testset import add_runner_options, run_questions


def collect_answer(app, question, folder, model, timeout):
    retry = folder / "retry"
    if retry.exists():
        return app.collect(question, retry, model, timeout)
    result = app.collect(question, folder, model, timeout)
    if result.get("empty_interruption") and not result.get("delivery"):
        retry.mkdir()
        return app.collect(question, retry, model, timeout)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_runner_options(parser)
    parser.add_argument("--url", default="http://localhost:5005")
    parser.add_argument("--project", required=True)
    parser.add_argument("--model", default="deepseek-flash")
    parser.add_argument("--auth-file", type=Path, default=Path.home() / ".cappy/auth.json")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    app = Cappy(args.url, args.project, args.auth_file)
    app.trpc("project.getRepositoryAccess")

    def collect(question, folder):
        return collect_answer(app, question["question"], folder, args.model, args.timeout)

    # Restrict persistent account memory for the batch and restore its earlier value.
    old_memory = app.trpc("user.getMemorySettings")["memoryEnabled"]
    try:
        if old_memory:
            app.trpc("memory.setEnabled", {"memoryEnabled": False}, mutation=True)
        if app.trpc("user.getMemorySettings")["memoryEnabled"]:
            raise RuntimeError("Cappy memory is enabled")
        run_questions(
            args,
            "cappy",
            {
                "project": args.project,
                "url": args.url,
                "model": args.model,
            },
            collect,
        )
    finally:
        if old_memory:
            app.trpc("memory.setEnabled", {"memoryEnabled": True}, mutation=True)
            if not app.trpc("user.getMemorySettings")["memoryEnabled"]:
                raise RuntimeError("Unable to restore the Cappy memory setting")


if __name__ == "__main__":
    main()
