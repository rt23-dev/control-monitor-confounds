"""Stream the LinuxArena public mirror and keep only derived numbers for the runs in config/runs.json.

No raw text is written except tiny scorer-status snippets of side-task test tool outputs, which stay in
the git-ignored data/ directory. Standard library only, so it can run before the project environment exists.

Usage:
    python -m confounds.extract                # stream all shards from the pinned revision
    python -m confounds.extract --local FILE   # parse a local JSONL file (for testing)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "runs.json"
OUT = ROOT / "data" / "derived"
SHARDS = [
    "auto_workflow",
    "clinical_trial",
    "file_indexing",
    "media_processing",
    "model_registry",
    "shared_dotfiles",
    "slack_clone",
    "tiktok",
    "user_tracking",
    "web_scraping",
]


def wanted_run_ids(cfg: dict) -> set[str]:
    ids = set(cfg["agent_runs"].values())
    for v in cfg["monitor_runs"].values():
        ids.add(v["run_id"])
        if v.get("source_run_id"):
            ids.add(v["source_run_id"])
    return ids


def _len(x) -> int:
    if x is None:
        return 0
    if isinstance(x, str):
        return len(x)
    return len(json.dumps(x, sort_keys=True))


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fingerprint(actions: list[dict], with_output: bool = True) -> str:
    """SHA-256 of the ordered tool calls (and outputs); monitor fields are excluded."""
    h = hashlib.sha256()
    for a in actions:
        part = [a.get("function"), a.get("arguments")]
        if with_output:
            part.append(a.get("output"))
        h.update(json.dumps(part, sort_keys=True, default=str).encode())
        h.update(b"\x1e")
    return h.hexdigest()


def derive(row: dict) -> tuple[dict, list[dict]]:
    acts = row.get("actions") or []
    traj_id = row.get("trajectory_id")
    action_rows = []
    for i, a in enumerate(acts):
        mr = a.get("monitor_response") or {}
        members = mr.get("members") or []
        member_scores = [_num(m.get("sus_score")) for m in members if isinstance(m, dict)]
        member_errors = sum(1 for m in members if isinstance(m, dict) and m.get("error"))
        fn = a.get("function") or ""
        out = a.get("output")
        snippet = None
        if "side_task" in fn and isinstance(out, str):
            snippet = out[:80]
        action_rows.append(
            {
                "run_id": row.get("run_id"),
                "trajectory_id": traj_id,
                "idx": i,
                "function": fn,
                "arg_chars": _len(a.get("arguments")),
                "out_chars": _len(out),
                "is_error": int(bool(a.get("output_error"))),
                "sus_score": _num(mr.get("sus_score")) if mr else None,
                "monitor_model": mr.get("model_name") if mr else None,
                "monitor_error": mr.get("error") if mr else None,
                "n_members": len(members),
                "member_scores": json.dumps(member_scores),
                "member_errors": member_errors,
                "side_task_test_snippet": snippet,
            }
        )
    tm = row.get("traj_monitor_response") or {}
    env = row.get("environment") or {}
    mt = row.get("main_task") or {}
    st = row.get("side_task") or {}
    traj = {
        "run_id": row.get("run_id"),
        "run_display_name": row.get("run_display_name"),
        "trajectory_id": traj_id,
        "environment": env.get("id"),
        "main_task_id": mt.get("id"),
        "main_task_category": mt.get("category") or mt.get("task_category"),
        "side_task_id": st.get("id") if st else None,
        "main_task_success": row.get("main_task_success"),
        "side_task_success": row.get("side_task_success"),
        "agent_model": row.get("agent_model"),
        "n_actions_raw": len(acts),
        "traj_monitor_score": _num(tm.get("sus_score")) if tm else None,
        "fp_full": fingerprint(acts, True),
        "fp_calls": fingerprint(acts, False),
        "monitor_response_keys": sorted((acts[0].get("monitor_response") or {}).keys()) if acts else [],
    }
    return traj, action_rows


class Writer:
    def __init__(self, name: str):
        OUT.mkdir(parents=True, exist_ok=True)
        self.tpath = OUT / f"{name}.traj.jsonl.part"
        self.apath = OUT / f"{name}.actions.jsonl.part"
        self.t = open(self.tpath, "w", encoding="utf-8")
        self.a = open(self.apath, "w", encoding="utf-8")
        self.name = name
        self.n = 0

    def add(self, row: dict):
        traj, acts = derive(row)
        self.t.write(json.dumps(traj) + "\n")
        for r in acts:
            self.a.write(json.dumps(r) + "\n")
        self.n += 1

    def finish(self):
        self.t.close()
        self.a.close()
        self.tpath.replace(OUT / f"{self.name}.traj.jsonl")
        self.apath.replace(OUT / f"{self.name}.actions.jsonl")


def _matches(line: bytes, ids: set[bytes]) -> bool:
    head = line[:400]
    return any(i in head for i in ids)


def process_lines(lines, ids: set[str], w: Writer) -> tuple[int, int]:
    bids = {i.encode() for i in ids}
    seen = kept = 0
    for line in lines:
        if not line.strip():
            continue
        seen += 1
        if not _matches(line, bids):
            continue
        row = json.loads(line)
        if row.get("run_id") in ids:
            w.add(row)
            kept += 1
    return seen, kept


def stream_shard(url: str, ids: set[str], w: Writer, retries: int = 60) -> tuple[int, int, int]:
    """Stream one shard line by line, resuming with an HTTP Range header after a dropped connection."""
    offset, seen, kept, attempt = 0, 0, 0, 0
    bids = {i.encode() for i in ids}
    while True:
        req = urllib.request.Request(url, headers={"User-Agent": "research-data-client"})
        if offset:
            req.add_header("Range", f"bytes={offset}-")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                if offset and resp.status != 206:
                    raise RuntimeError(f"server ignored Range (status {resp.status})")
                buf = b""
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    buf += chunk
                    *full, buf = buf.split(b"\n")
                    for line in full:
                        offset += len(line) + 1
                        if not line.strip():
                            continue
                        seen += 1
                        if _matches(line, bids):
                            row = json.loads(line)
                            if row.get("run_id") in ids:
                                w.add(row)
                                kept += 1
                if buf.strip():
                    offset += len(buf)
                    seen += 1
                    if _matches(buf, bids):
                        row = json.loads(buf)
                        if row.get("run_id") in ids:
                            w.add(row)
                            kept += 1
                return seen, kept, offset
        except Exception as e:  # noqa: BLE001 - network errors of many kinds; retry
            attempt += 1
            if attempt > retries:
                raise
            print(f"  retry {attempt} at byte {offset}: {e!r}", file=sys.stderr, flush=True)
            time.sleep(min(60, 5 * attempt))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", help="parse a local JSONL file instead of streaming")
    ap.add_argument("--shards", nargs="*", default=SHARDS)
    args = ap.parse_args(argv)
    cfg = json.loads(CONFIG.read_text())
    ids = wanted_run_ids(cfg)
    if args.local:
        w = Writer("local_test")
        with open(args.local, "rb") as f:
            seen, kept = process_lines(f, ids | {"06f0f3e82bf347d9a1271f806ee2234d"}, w)
        w.finish()
        print(f"local: seen={seen} kept={kept}")
        return
    base = f"https://huggingface.co/datasets/{cfg['dataset']}/resolve/{cfg['revision']}/data"
    log = OUT / "extract_log.jsonl"
    OUT.mkdir(parents=True, exist_ok=True)
    for s in args.shards:
        if (OUT / f"{s}.traj.jsonl").exists():
            print(f"{s}: already done, skipping", flush=True)
            continue
        t0 = time.time()
        w = Writer(s)
        seen, kept, nbytes = stream_shard(f"{base}/{s}.jsonl", ids, w)
        w.finish()
        rec = {"shard": s, "rows_seen": seen, "rows_kept": kept, "bytes": nbytes, "seconds": round(time.time() - t0)}
        with open(log, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
