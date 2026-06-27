#!/usr/bin/env python3
"""
ReplayLog — agent session recorder & deterministic replayer.

Record every tool call and response during an agent session. Replay the
session deterministically for debugging, testing, or training data.

Two modes:
  1. RECORD — append each tool interaction as it happens (JSONL)
  2. REPLAY — feed recorded responses back in order, simulating the agent

Pair with AgentLedger for the full provenance → replay pipeline.

Pure Python standard library. Zero dependencies.

Domains: agent debugging · testing · training-data generation · reliability.
"""
import argparse
import json
import sys
import time


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]
    except FileNotFoundError:
        return []


def _append(path, obj):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, sort_keys=True) + "\n")


def cmd_record(args):
    """Record a tool call + response pair."""
    entry = {
        "seq": len(_read(args.log)) + 1,
        "timestamp": time.time(),
        "tool": args.tool,
        "arguments": json.loads(args.args) if args.args else {},
        "response": json.loads(args.response) if args.response else {},
        "duration_ms": args.duration or 0,
        "success": args.success if args.success is not None else True,
    }
    _append(args.log, entry)
    print(f"recorded #{entry['seq']}: {args.tool}")
    return 0


def cmd_replay(args):
    """Replay recorded session — output tool calls in order."""
    entries = _read(args.log)
    if not entries:
        print("no recorded session", file=sys.stderr)
        return 1

    if args.step is not None:
        idx = args.step - 1
        if 0 <= idx < len(entries):
            e = entries[idx]
            print(json.dumps(e["response"], indent=2))
        else:
            print(f"step {args.step} out of range (1-{len(entries)})", file=sys.stderr)
            return 2
        return 0

    for e in entries:
        print(json.dumps({
            "seq": e["seq"], "tool": e["tool"],
            "arguments": e.get("arguments", {}),
        }) if args.format == "json" else
              f"#{e['seq']} {e['tool']}({json.dumps(e.get('arguments',{}))}) "
              f"→ {json.dumps(e.get('response',{}))[:80]}")
    return 0


def cmd_stats(args):
    """Session statistics — tools used, durations, success rate."""
    entries = _read(args.log)
    if not entries:
        print("no recorded session"); return 1

    tools = {}
    for e in entries:
        t = e["tool"]
        tools.setdefault(t, {"calls": 0, "total_ms": 0, "successes": 0})
        tools[t]["calls"] += 1
        tools[t]["total_ms"] += e.get("duration_ms", 0)
        if e.get("success", True):
            tools[t]["successes"] += 1

    print(f"Session: {len(entries)} tool calls")
    print(f"{'Tool':<24}{'Calls':>7}{'Avg ms':>9}{'Success':>9}")
    print("-" * 52)
    for t, s in sorted(tools.items()):
        avg = s["total_ms"] / s["calls"] if s["calls"] else 0
        rate = f"{s['successes']}/{s['calls']}"
        print(f"{t:<24}{s['calls']:>7}{avg:>9.0f}{rate:>9}")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="replaylog", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--log", default="session.jsonl", help="session log file")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("record", parents=[common], help="record a tool call + response")
    s.add_argument("--tool", required=True)
    s.add_argument("--args", default="{}")
    s.add_argument("--response", required=True)
    s.add_argument("--duration", type=float)
    s.add_argument("--success", type=lambda x: x.lower() == "true", default=None)
    s.set_defaults(func=cmd_record)

    r = sub.add_parser("replay", parents=[common], help="replay recorded session")
    r.add_argument("--step", type=int, help="replay specific step (1-indexed)")
    r.set_defaults(func=cmd_replay)

    s = sub.add_parser("stats", parents=[common], help="session statistics")
    s.set_defaults(func=cmd_stats)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
