"""Browse Harbor jobs and move finished trials to a local trash directory."""

import argparse
import difflib
import json
import math
import tempfile
import threading
import tomllib
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
STATIC = Path(__file__).with_name("static")
TASKS = ROOT / "tasks"
PAGE_SIZE = 50
MAX_LOG = 64 * 1024
TRIAL_LOGS = {
    "trial.log": "trial.log",
    "oracle.txt": "agent/oracle.txt",
    "trajectory.json": "agent/trajectory.json",
    "test-stdout.txt": "verifier/test-stdout.txt",
    "test-stderr.txt": "verifier/test-stderr.txt",
    "metrics.json": "verifier/metrics.json",
}


def safe_path(root, relative):
    path = root / relative
    try:
        resolved = path.resolve()
        if resolved == path and path.is_relative_to(root):
            return path
    except (OSError, RuntimeError):
        pass
    return None


_CACHE = {}
_CACHE_LOCK = threading.Lock()
_CACHE_MAX = 4096


def cached(path, tag, load):
    """Reuse a parsed value while the file's mtime and size are unchanged."""
    try:
        stat = path.stat()
    except OSError:
        return None
    key = (str(path), stat.st_mtime_ns, stat.st_size, tag)
    with _CACHE_LOCK:
        if key in _CACHE:
            return _CACHE[key]
    value = load()
    with _CACHE_LOCK:
        if len(_CACHE) >= _CACHE_MAX:
            _CACHE.clear()
        _CACHE[key] = value
    return value


def load_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else None
    except (OSError, ValueError):
        return None


def read_json(root, relative):
    path = safe_path(root, relative)
    if not path or not path.is_file():
        return {}
    value = cached(path, None, lambda: load_json(path))
    return value if isinstance(value, dict) else {}


def fields(value, *keys):
    value = value if isinstance(value, dict) else {}
    return {key: value[key] for key in keys if isinstance(value.get(key), str)}


def numbers(value):
    value = value if isinstance(value, dict) else {}
    return {
        k: v for k, v in value.items()
        if type(v) is int or (type(v) is float and math.isfinite(v))
    }


def directories(root):
    try:
        return [
            child for child in root.iterdir()
            if not child.name.startswith(".") and not child.is_symlink() and child.is_dir()
        ]
    except OSError:
        return []


def job_summary(folder):
    result = read_json(folder, "result.json")
    config = read_json(folder, "config.json")
    if not result and not config:
        return None
    raw_stats = result.get("stats") or {}
    stats = numbers(raw_stats)
    progress = {
        "total": result.get("n_total_trials"),
        "completed": stats.get("n_completed_trials", stats.get("n_trials")),
        "errors": stats.get("n_errored_trials", stats.get("n_errors")),
        "active": stats.get("n_running_trials"),
    }
    evaluations = []
    for name, group in (raw_stats.get("evals") or {}).items():
        means = []
        for metric in group.get("metrics") or []:
            mean = numbers(metric).get("mean")
            if mean is not None:
                means.append(mean)
        evaluations.append({
            "name": name,
            "scored": group.get("n_trials"),
            "errors": group.get("n_errors"),
            "mean": means[0] if len(means) == 1 else None,
        })
    return {
        "id": folder.name,
        "evaluations": evaluations,
        "status": "finished" if result.get("finished_at") else "running",
        "progress": progress,
        **fields(result, "started_at", "finished_at", "updated_at"),
    }


def trial_summary(folder):
    result = read_json(folder, "result.json")
    config = read_json(folder, "config.json") if not result else {}
    if not result and not config:
        return None
    info = result.get("agent_info") or config.get("agent") or {}
    task_config = config.get("task") or {}
    task_path = task_config.get("path")
    rewards = numbers((result.get("verifier_result") or {}).get("rewards"))
    error = result.get("exception_info") or {}
    if result.get("reward_valid", not error) is False:
        rewards = {}
    if "timeout" in str(error.get("exception_type", "")).lower():
        status = "timeout"
    elif error:
        status = "error"
    elif result.get("finished_at"):
        status = "finished"
    else:
        status = "running"
    return {
        "id": folder.name,
        "task": result.get("task_name") or (Path(task_path).name if isinstance(task_path, str) else folder.name),
        "status": status,
        "agent": info.get("name"),
        "model": (info.get("model_info") or {}).get("name") or info.get("model_name"),
        "rewards": rewards,
        "error": fields(error, "exception_type", "exception_message"),
        **fields(result, "started_at", "finished_at"),
    }


def trial_detail(folder):
    trial = trial_summary(folder)
    if trial is None:
        return None
    result = read_json(folder, "result.json")
    trial["phases"] = {
        key: fields(result.get(key), "started_at", "finished_at")
        for key in ("environment_setup", "agent_setup", "agent_execution", "verifier")
    }
    trial["usage"] = {
        key: value for key, value in numbers(result.get("agent_result")).items()
        if key in {"n_input_tokens", "n_cache_tokens", "n_output_tokens", "cost_usd"}
    }
    metrics = read_json(folder, "verifier/metrics.json")
    if metrics.get("task") == "fir_events":
        trial["fir_metrics"] = metrics
    trial["logs"] = [
        name for name, relative in TRIAL_LOGS.items()
        if (path := safe_path(folder, relative)) and path.is_file()
    ]
    return trial


def load_text(path, limit):
    try:
        with path.open("rb") as file:
            raw = file.read(limit + 1)
        if len(raw) <= limit and b"\0" not in raw:
            return raw.decode("utf-8")
    except (OSError, UnicodeError):
        pass
    return None


def read_text(root, name, limit=256 * 1024):
    path = safe_path(root, name)
    if not path or not path.is_file():
        return None
    return cached(path, limit, lambda: load_text(path, limit))


def task_catalog():
    tasks = []
    for folder in sorted(directories(TASKS)):
        raw = read_text(folder, "task.toml")
        if raw is None:
            continue
        try:
            config = tomllib.loads(raw)
        except tomllib.TOMLDecodeError:
            continue
        task = config.get("task") or {}
        metadata = config.get("metadata") or {}
        name = task.get("name") or folder.name
        instruction = read_text(folder, "instruction.md") or ""
        title = next((line[2:].strip() for line in instruction.splitlines() if line.startswith("# ")), name)
        artifacts = [
            entry if isinstance(entry, str) else entry.get("source")
            for entry in config.get("artifacts", [])
            if isinstance(entry, (str, dict))
        ]
        verifier = config.get("verifier") or {}
        tasks.append({
            "id": folder.name,
            "name": name,
            "project": name.partition("/")[0] if "/" in name else ROOT.name.lower(),
            "title": metadata.get("title") or title,
            "description": task.get("description") or "",
            "category": metadata.get("category"),
            "difficulty": metadata.get("difficulty"),
            "hardware": metadata.get("hardware"),
            "tags": metadata.get("tags") or [],
            "schema": config.get("schema_version"),
            "version": task.get("version"),
            "budget": (config.get("agent") or {}).get("timeout_sec"),
            "environment": numbers(config.get("environment")),
            "verifier_budget": verifier.get("timeout_sec"),
            "verifier_mode": verifier.get("environment_mode") or ("separate" if verifier.get("environment") else "shared"),
            "artifacts": [source for source in artifacts if isinstance(source, str)],
        })
    return tasks


def run_catalog(jobs, tasks):
    names = {key: task["name"] for task in tasks for key in (task["id"], task["name"])}
    rows = []
    for job in directories(jobs):
        summary = job_summary(job)
        if summary is None:
            continue
        for folder in directories(job):
            row = trial_summary(folder)
            if row is not None:
                row["task"] = names.get(row["task"], row["task"])
                row["job"] = job.name
                row.setdefault("started_at", summary.get("started_at"))
                rows.append(row)
    return sorted(rows, key=lambda row: (row.get("started_at") or "", row["job"], row["id"]), reverse=True)


def leaderboard(rows, tasks, selected):
    counts = defaultdict(int, {task["name"]: 0 for task in tasks})
    for row in rows:
        counts[row["task"]] += 1
    groups = [{"task": task, "runs": count} for task, count in sorted(counts.items())]
    selected = selected if selected in counts else (groups[0]["task"] if groups else None)
    models = defaultdict(list)
    for row in rows:
        if row["task"] != selected or not row["model"] or not row["rewards"]:
            continue
        if row["agent"] in {"oracle", "nop"}:
            continue
        rewards = row["rewards"]
        reward = rewards.get("reward")
        if reward is None and len(rewards) == 1:
            reward = next(iter(rewards.values()))
        if reward is not None:
            models[row["model"]].append({
                "job": row["job"], "id": row["id"], "agent": row["agent"], "reward": reward,
            })
    rankings = []
    for model, trials in models.items():
        rewards = [trial["reward"] for trial in trials]
        rankings.append({
            "model": model,
            "mean": sum(value / len(rewards) for value in rewards),
            "best": max(rewards),
            "trials": trials,
        })
    rankings.sort(key=lambda row: (-row["mean"], row["model"]))
    return {"groups": groups, "task": selected, "rankings": rankings}


def content_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part["text"] for part in content
            if isinstance(part, dict) and isinstance(part.get("text"), str)
        )
    return ""


def trajectory_page(folder, query):
    raw = read_text(folder, TRIAL_LOGS["trajectory.json"], limit=24 * 1024 * 1024)
    try:
        steps = json.loads(raw or "{}").get("steps") or []
    except (AttributeError, ValueError):
        steps = []
    search = query.get("q", [""])[0].casefold()
    rows = []
    for step in steps:
        if not isinstance(step, dict):
            continue
        tools = [
            {"name": call.get("function_name") or "Tool",
             "arguments": json.dumps(call.get("arguments"), ensure_ascii=False)[:8000]}
            for call in step.get("tool_calls") or [] if isinstance(call, dict)
        ]
        outputs = [
            content_text(result.get("content"))[:12000]
            for result in (step.get("observation") or {}).get("results") or []
            if isinstance(result, dict)
        ]
        message = content_text(step.get("message"))[:18000]
        row = {"id": step.get("step_id"), "source": step.get("source"),
               "timestamp": step.get("timestamp"), "message": message,
               "tools": tools, "outputs": [output for output in outputs if output]}
        if not search or search in json.dumps(row, ensure_ascii=False).casefold():
            rows.append(row)
    return paginate(rows, query)


def submission_diff(folder, task):
    if task is None:
        return []
    starter = TASKS / task["id"] / "environment"
    artifacts = safe_path(folder, "artifacts")
    if not artifacts or not artifacts.is_dir():
        return []
    manifest = read_text(artifacts, "manifest.json")
    try:
        entries = json.loads(manifest or "[]") or []
    except ValueError:
        entries = []
    destinations = {
        entry.get("source"): entry["destination"].removeprefix("artifacts/")
        for entry in entries if isinstance(entry, dict) and entry.get("status") == "ok"
        and isinstance(entry.get("destination"), str)
    }
    diffs = []
    for source in task["artifacts"]:
        if not source.startswith("/app/"):
            continue
        name = source.removeprefix("/app/")
        original = read_text(starter, name)
        submitted = read_text(artifacts, destinations.get(source, source.lstrip("/")))
        if original is None or submitted is None:
            continue
        patch = list(difflib.unified_diff(
            original.splitlines(), submitted.splitlines(),
            fromfile=f"baseline/{name}", tofile=f"submitted/{name}", lineterm="",
        ))
        diffs.append({"name": name, "lines": patch[:1200], "truncated": len(patch) > 1200})
    return diffs


def read_log(folder, relative):
    path = safe_path(folder, relative)
    if not path or not path.is_file():
        return None
    try:
        with path.open("rb") as file:
            length = file.seek(0, 2)
            file.seek(max(0, length - MAX_LOG))
            prefix = "[showing the last 64 KiB of the log]\n" if length > MAX_LOG else ""
            return prefix + file.read(MAX_LOG).decode("utf-8", errors="replace")
    except OSError:
        return None


def matches(record, query, keys):
    return query in " ".join(str(record.get(key) or "") for key in keys).casefold()


def paginate(rows, query):
    try:
        page = max(1, int(query.get("page", ["1"])[0]))
    except ValueError:
        page = 1
    pages = max(1, (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(page, pages)
    start = (page - 1) * PAGE_SIZE
    return {"items": rows[start:start + PAGE_SIZE], "total": len(rows), "page": page, "pages": pages}


def api_parts(path):
    parts = [unquote(part) for part in path.strip("/").split("/")]
    if any(
        not part or part.startswith(".") or "/" in part or "\\" in part or "\0" in part
        for part in parts
    ):
        return []
    return parts


def make_handler(jobs):
    class Handler(BaseHTTPRequestHandler):
        def send_content(self, body, mime):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlsplit(self.path)
            if url.path.startswith("/api/"):
                self.serve_api(url)
                return
            assets = {
                "/": ("index.html", "text/html; charset=utf-8"),
                "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                "/style.css": ("style.css", "text/css; charset=utf-8"),
                "/favicon.svg": ("favicon.svg", "image/svg+xml"),
            }
            if url.path in {"/tasks", "/tasks/", "/leaderboard", "/leaderboard/"}:
                assets[url.path] = assets["/"]
            if url.path not in assets:
                self.send_error(404)
                return
            file, mime = assets[url.path]
            self.send_content((STATIC / file).read_bytes(), mime)

        def json(self, value):
            self.send_content(json.dumps(value, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def serve_api(self, url):
            parts = api_parts(url.path)
            if not parts or parts[0] != "api":
                self.send_error(404)
                return
            query = parse_qs(url.query)
            search = query.get("q", [""])[0].casefold()
            if parts == ["api", "tasks"]:
                self.json(task_catalog())
                return
            if len(parts) == 3 and parts[:2] == ["api", "tasks"]:
                task = next((task for task in task_catalog() if task["id"] == parts[2]), None)
                if task:
                    folder = TASKS / task["id"]
                    self.json({**task, "instruction": read_text(folder, "instruction.md") or ""})
                else:
                    self.send_error(404)
                return
            if parts in (["api", "runs"], ["api", "leaderboard"]):
                tasks = task_catalog()
                rows = run_catalog(jobs, tasks)
                if parts[1] == "leaderboard":
                    self.json(leaderboard(rows, tasks, query.get("task", [""])[0]))
                    return
                status = query.get("status", [""])[0]
                agent = query.get("agent", [""])[0]
                task = query.get("task", [""])[0]
                page = paginate([
                    row for row in rows
                    if (not status or row["status"] == status)
                    and (not agent or row["agent"] == agent)
                    and (not task or row["task"] == task)
                    and matches(row, search, ("id", "job", "task", "agent", "model"))
                ], query)
                self.json({**page, "agents": sorted({row["agent"] for row in rows if row["agent"]})})
                return
            if parts[:2] != ["api", "jobs"]:
                self.send_error(404)
                return
            if len(parts) == 2:
                summaries = [
                    job for folder in directories(jobs)
                    if (job := job_summary(folder)) and matches(job, search, ("id", "status"))
                ]
                summaries.sort(key=lambda row: (row.get("started_at", ""), row["id"]), reverse=True)
                self.json(paginate(summaries, query))
                return
            folder = safe_path(jobs, parts[2])
            job = job_summary(folder) if folder and folder.is_dir() else None
            if job and len(parts) == 3:
                status = query.get("status", [""])[0]
                trials = [
                    trial for child in directories(folder)
                    if (trial := trial_summary(child))
                    and (not status or trial["status"] == status)
                    and matches(trial, search, ("id", "task", "agent", "model"))
                ]
                trials.sort(key=lambda row: (row.get("started_at", ""), row["id"]), reverse=True)
                self.json({**job, "trials": paginate(trials, query), "has_log": (folder / "job.log").is_file()})
                return
            if job and parts[3:] == ["log"]:
                self.serve_log(folder, "job.log")
                return
            if job and len(parts) >= 5 and parts[3] == "trials":
                trial = safe_path(folder, parts[4])
                if trial and trial.is_dir():
                    if len(parts) == 5 and (detail := trial_detail(trial)):
                        self.json(detail)
                        return
                    if parts[5:] == ["trajectory"] and trial_summary(trial):
                        self.json(trajectory_page(trial, query))
                        return
                    if parts[5:] == ["diff"] and (summary := trial_summary(trial)):
                        task = next((task for task in task_catalog() if summary["task"] in (task["id"], task["name"])), None)
                        self.json(submission_diff(trial, task))
                        return
                    if len(parts) == 7 and parts[5] == "log" and parts[6] in TRIAL_LOGS:
                        self.serve_log(trial, TRIAL_LOGS[parts[6]])
                        return
            self.send_error(404)

        def do_DELETE(self):
            # Browser mutations require an opt-in request header and same-origin access.
            origin = self.headers.get("Origin")
            host = self.headers.get("Host")
            if self.headers.get("X-EmbeddedGym-Action") != "delete-trial" or (
                origin and origin not in {f"http://{host}", f"https://{host}"}
            ):
                self.send_error(403)
                return
            parts = api_parts(urlsplit(self.path).path)
            if len(parts) != 5 or parts[:2] != ["api", "jobs"] or parts[3] != "trials":
                self.send_error(404)
                return
            folder = safe_path(jobs, parts[2])
            trial = safe_path(folder, parts[4]) if folder and folder.is_dir() else None
            if not trial or not trial.is_dir() or not job_summary(folder) or not trial_summary(trial):
                self.send_error(404)
                return
            if not read_json(trial, "result.json").get("finished_at"):
                self.send_error(409, "Trial is still running")
                return

            trash = safe_path(jobs, ".trash")
            if trash is None:
                self.send_error(500, "Unsafe trash directory")
                return
            entry = None
            target_parent = None
            try:
                trash.mkdir(exist_ok=True)
                entry = Path(tempfile.mkdtemp(prefix="trial-", dir=trash))
                target_parent = entry / folder.name
                target_parent.mkdir()
                target = target_parent / trial.name
                trial.rename(target)
            except OSError:
                for path in (target_parent, entry):
                    if path:
                        try:
                            path.rmdir()
                        except OSError:
                            pass
                self.send_error(404 if not trial.exists() else 500, "Could not move trial to trash")
                return
            self.json({"trash": target.relative_to(jobs).as_posix()})

        def serve_log(self, folder, relative):
            content = read_log(folder, relative)
            if content is None:
                self.send_error(404)
            else:
                self.send_content(content.encode(), "text/plain; charset=utf-8")

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs-dir", type=Path, default=ROOT / "jobs")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), make_handler(args.jobs_dir.resolve())) as server:
        print(f"EmbeddedGym · http://{args.host}:{server.server_port} · {args.jobs_dir.resolve()}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
