"""Collect the original saved chat and the actual delivered objects."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath

from benchmarks.text_to_sql.testset import write_json

QUERY_LINK = re.compile(r"""<citation-number\b[^>]*\bid\s*=\s*(['"])(query_[^'"]+)\1""")
FILE_LINK = re.compile(r"""<saved-file\b[^>]*\bpath\s*=\s*(['"])([^'"]+)\1""")


def _exports(parts):
    """Yield successful tool exports, including sandbox files without size metadata."""
    for part in parts:
        kind = part.get("type", "")
        result = part.get("output")
        if not (kind.startswith("tool-") or kind == "dynamic-tool"):
            continue
        if part.get("state") != "output-available" or not isinstance(result, dict):
            continue
        if result.get("success") is False:
            continue
        files = {}
        saved = result.get("saved_file")
        if isinstance(saved, dict) and isinstance(saved.get("path"), str) and saved["path"]:
            files[saved["path"]] = saved.get("size")
        paths = result.get("saved_files")
        if isinstance(paths, list):
            for path in paths:
                if isinstance(path, str) and path:
                    files.setdefault(path, None)
        if files:
            yield files


def delivered_outputs(parts, *, menu_parts=None):
    """Extract user-visible outputs and their query and file references."""
    outputs, query_ids, file_paths = [], [], []
    for part in parts:
        if part.get("type") == "text":
            content = part.get("text", "")
            outputs.append({"type": "text", "text": content})
            query_ids.extend(match[1] for match in QUERY_LINK.findall(content))
            for match in FILE_LINK.findall(content):
                if match[1] not in file_paths:
                    file_paths.append(match[1])
                    outputs.append({"type": "file", "path": match[1]})
        elif part.get("type") == "tool-display_chart" and (part.get("output") or {}).get("success"):
            config = part.get("input") or {}
            query_id = config.get("query_id")
            kind = "table" if config.get("chart_type") == "table" else "chart"
            outputs.append({"type": kind, "result_id": query_id, "config": config})
            if query_id:
                query_ids.append(query_id)
    # Cappy's conversation menu shows the last export from each successful tool call.
    for files in _exports(parts if menu_parts is None else menu_parts):
        path = next(reversed(files))
        if path not in file_paths:
            file_paths.append(path)
            outputs.append({"type": "file", "path": path, "source": "artifacts_menu"})
    return outputs, list(dict.fromkeys(query_ids)), file_paths


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Cappy:
    def __init__(self, base_url, project_id, auth_file):
        url = urllib.parse.urlsplit(base_url)
        if url.scheme != "http" or url.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError("Cappy URL must identify a local HTTP instance")
        if url.username or url.password or url.query or url.fragment or url.path.rstrip("/"):
            raise ValueError("Cappy URL must contain only the scheme and local authority")
        self.base = base_url.rstrip("/")
        self.project = project_id
        self.headers = {"x-cappy-project-id": project_id, "Content-Type": "application/json"}
        token = os.environ.get("CAPPY_TOKEN")
        auth = json.loads(auth_file.read_bytes()) if auth_file and not token else {}
        token = token or auth.get("token")
        if token:
            self.headers["Authorization"] = "Bearer " + token
        if auth.get("cookies"):
            self.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in auth["cookies"].items())
        if not ("Authorization" in self.headers or "Cookie" in self.headers):
            raise ValueError("Provide --auth-file or CAPPY_TOKEN")
        self.opener = urllib.request.build_opener(NoRedirect())

    def request(self, path, *, data=None, timeout=45):
        request = urllib.request.Request(self.base + path, data=data, headers=self.headers)
        return self.opener.open(request, timeout=timeout)

    def trpc(self, method, params=None, *, mutation=False, output=None):
        encoded = json.dumps({"json": params}).encode()
        path = "/api/trpc/" + method
        if not mutation:
            path += "?" + urllib.parse.urlencode({"input": encoded.decode()})
        with self.request(path, data=encoded if mutation else None) as response:
            raw = response.read()
        if output:
            output.write_bytes(raw)
        return json.loads(raw)["result"]["data"]["json"]

    def wait_session(self, chat_id, path, deadline):
        while time.monotonic() < deadline:
            try:
                chat = self.trpc("chat.get", {"chatId": chat_id}, output=path)
                if not chat.get("activeMessageId") and any(
                    message["role"] == "assistant" for message in chat["messages"]
                ):
                    return chat
            except (OSError, KeyError, ValueError):
                pass
            time.sleep(2)
        raise TimeoutError("Timed out waiting for the Cappy session")

    def query_results(self, chat_id, ids, messages, folder):
        calls = {}
        for message in messages:
            if message["role"] != "assistant":
                continue
            for part in message["parts"]:
                output = part.get("output") or {}
                if (
                    part.get("type") in ("tool-execute_sql", "tool-execute_semantic_query")
                    and output.get("id")
                    and part.get("state") == "output-available"
                ):
                    calls[output["id"]] = part
        results = {}
        for index, query_id in enumerate(ids, start=1):
            try:
                call = calls[query_id]
                data = self.trpc(
                    "chat.getQueryRows",
                    {"chatId": chat_id, "toolCallId": call["toolCallId"], "queryId": query_id},
                    output=folder / f"query-{index}.http.json",
                )
                if len(data["rows"]) != data["totalRows"]:
                    raise ValueError("Incomplete persisted query result")
                columns = data["columns"]
                results[query_id] = {
                    "sql": (call.get("input") or {}).get("sql_query"),
                    "columns": columns,
                    "rows": [[row[column] for column in columns] for row in data["rows"]],
                    "row_count": data["totalRows"],
                    "capture": "complete",
                }
            except (KeyError, ValueError, OSError) as error:
                results[query_id] = {"capture": "unknown", "error": str(error)}
        return results

    def fetch_files(self, paths, outputs, messages, folder):
        exported = {}
        for message in messages:
            if message["role"] != "assistant" or message.get("isForked"):
                continue
            for files in _exports(message["parts"]):
                exported.update(files)
        files = {}
        for index, path in enumerate(paths, start=1):
            try:
                if not path.startswith("/home/") or ".." in PurePosixPath(path).parts:
                    raise ValueError("Invalid attachment path")
                suffix = PurePosixPath(path).suffix.lower()
                if suffix not in (".csv", ".parquet"):
                    raise ValueError("Attachment format is not supported by the evaluator")
                if path not in exported:
                    raise ValueError("No saved-file record in the original conversation")
                url = "/api/attachments/file?" + urllib.parse.urlencode({"path": path})
                with self.request(url) as response:
                    content = response.read()
                (folder / f"attachment-{index}{suffix}").write_bytes(content)
                if exported[path] is not None and exported[path] != len(content):
                    raise ValueError("Downloaded file size differs from the original export")
                if suffix == ".parquet":
                    encoded = base64.b64encode(content).decode("ascii")
                    files[path] = {"parquet_base64": encoded, "bytes": len(content)}
                else:
                    files[path] = {"csv": content.decode("utf-8-sig"), "bytes": len(content)}
            except (OSError, ValueError) as error:
                files[path] = {"error": str(error)}
        for output in outputs:
            if output["type"] == "file":
                output.update(files[output["path"]])

    def collect(self, question, folder: Path, model, timeout):
        entry = folder / "dispatch.json"
        chat_file = folder / "chat-id.json"
        stream_error = None
        if not entry.exists():
            with entry.open("x") as stream:
                json.dump({"message_sha256": hashlib.sha256(question.encode()).hexdigest()}, stream)
            payload = {
                "message": {"text": question},
                "model": {"provider": "deepseek", "modelId": model},
                "timezone": "Asia/Shanghai",
            }
            try:
                with (
                    self.request(
                        "/api/agent", data=json.dumps(payload).encode(), timeout=timeout
                    ) as response,
                    (folder / "agent.sse").open("wb") as stream,
                ):
                    for line in response:
                        stream.write(line)
                        if not line.startswith(b"data:") or line[5:].strip() in (b"", b"[DONE]"):
                            continue
                        event = json.loads(line[5:])
                        if event.get("type") == "data-newChat":
                            write_json(chat_file, {"chat_id": event["data"]["id"]})
                        if event.get("type") == "error":
                            stream_error = event.get("errorText", "Cappy stream error")
            except (ValueError, OSError) as error:
                stream_error = str(error)
                if isinstance(error, urllib.error.HTTPError):
                    (folder / "agent.error.json").write_bytes(error.read())
        try:
            if not chat_file.exists():
                raise ValueError(stream_error or "An earlier dispatch has no recoverable chat ID")
            chat_id = json.loads(chat_file.read_bytes())["chat_id"]
            chat = self.wait_session(chat_id, folder / "chat.http.json", time.monotonic() + timeout)
            messages = chat["messages"]
            users = [message for message in messages if message["role"] == "user"]
            assistants = [m for m in messages if m["role"] == "assistant" and not m.get("isForked")]
            used = chat.get("lastUsedModel") or {}
            if chat["projectId"] != self.project or used.get("modelId") != model:
                raise ValueError("Original chat has a different project or model")
            if (
                len(users) != 1
                or "".join(part["text"] for part in users[0]["parts"] if part["type"] == "text")
                != question
            ):
                raise ValueError("Original chat does not contain the dispatched question")
            menu_parts = (part for message in assistants for part in message["parts"])
            parts = assistants[-1]["parts"] if assistants else []
            outputs, ids, files = delivered_outputs(parts, menu_parts=menu_parts)
            if not outputs and stream_error:
                return {"error": {"kind": "infrastructure", "message": stream_error},
                        "empty_interruption": True}
            if not assistants:
                raise ValueError("No assistant response")
            self.fetch_files(files, outputs, messages, folder)
            linked_data = self.query_results(chat_id, ids, messages, folder)
            return {
                "chat_id": chat_id,
                "model": used,
                "stream_error": stream_error,
                "delivery": {"outputs": outputs, "linked_data": linked_data},
            }
        except (KeyError, OSError, ValueError) as error:
            return {"error": {"kind": "infrastructure", "message": str(error)}}
