#!/usr/bin/env python3
"""agent-sizes: how big each sub-agent of a session got, for the handoff (docs/agent-workflow.md).

Usage: agent-sizes.py [session id]     the newest session of this project by default
Reads Claude Code's own transcripts on this computer. Guidance only: nothing is stopped.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOME = pathlib.Path.home() / ".claude" / "projects" / str(ROOT).replace("/", "-")
FIELDS = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")


def peak(path):
    """The largest context, in tokens, of one transcript."""
    best = 0
    for line in path.read_text(errors="replace").splitlines():
        try:
            usage = (json.loads(line).get("message") or {}).get("usage") or {}
        except (ValueError, AttributeError):
            continue
        best = max(best, sum(usage.get(f) or 0 for f in FIELDS))
    return best


def main():
    if len(sys.argv) > 1:
        session = HOME / sys.argv[1]
    else:
        newest = max(HOME.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, default=None)
        session = newest and newest.with_suffix("")
    files = sorted(session.rglob("agent-*.jsonl")) if session else []
    if not files:
        sys.exit("no sub-agent transcripts found")
    rows = []
    for f in files:
        meta = f.with_suffix(".meta.json")
        name = json.loads(meta.read_text()).get("description", "") if meta.exists() else ""
        rows.append((peak(f), name or f.stem))
    rows.sort(reverse=True)
    for size, name in rows:
        print(f"{size // 1000:4}k  {name}")
    over = sum(size >= 150_000 for size, _ in rows)
    print(f"Agent sizes: {len(rows)} agents, median {rows[len(rows) // 2][0] // 1000}k, "
          f"largest {rows[0][0] // 1000}k, {over} at 150k or more (guide: about 100k, up to 130k is fine, 150k means split it).")


if __name__ == "__main__":
    main()
