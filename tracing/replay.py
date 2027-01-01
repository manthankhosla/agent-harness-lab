"""Offline step-by-step trajectory replayer (requires zero API keys)."""

import argparse
import json
from pathlib import Path


def format_trace(trace_path: Path, max_output_chars: int = 300) -> str:
    """Format a JSONL trace file into a human-readable step-by-step walkthrough."""
    lines = [
        json.loads(line)
        for line in trace_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    out: list[str] = [f"=== Trajectory Replay: {trace_path.name} ({len(lines)} events) ==="]
    for ev in lines:
        if ev.get("event_type") != "step":
            out.append(f"\n[END] {json.dumps(ev, ensure_ascii=False)}")
            continue
        act = ev.get("parsed_action") or {}
        res = ev.get("tool_result") or {}
        out_text = str(res.get("output", ""))
        if len(out_text) > max_output_chars:
            out_text = out_text[:max_output_chars] + "..."
        out.append(
            f"\n--- Step {ev['step_index']} [{ev['agent_role']}] "
            f"model={ev['model_id']} tokens={ev['tokens_in']}+{ev['tokens_out']} "
            f"latency={ev['latency_s']}s cached={ev['cached']} ---"
        )
        if act:
            out.append(f"Thought: {act.get('thought', '')}")
            out.append(f"Action : {act.get('action')} {json.dumps(act.get('args', {}), ensure_ascii=False)}")
        else:
            out.append(f"Raw    : {str(ev.get('raw_response', ''))[:200]}")
        if res:
            out.append(f"Result : ok={res.get('ok')} err={res.get('error_type')} | {out_text}")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay a saved trajectory JSONL without API keys.")
    parser.add_argument("trace_path", type=Path, help="Path to a .jsonl trace file.")
    args = parser.parse_args()
    print(format_trace(args.trace_path))


if __name__ == "__main__":
    main()
