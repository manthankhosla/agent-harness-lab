# Harness Lab

> **Status:** In active development (Stage 0 — repository skeleton). Keep repository private until `v1.0-results` is tagged and `RESULTS.md` is generated from committed logs.

A from-scratch AI coding agent harness and controlled evaluation comparing agent orchestration patterns under **equal token budgets** on a verifiable Python bug-fixing benchmark.

## Results (Coming in `v1.0-results`)

*All metrics, tables, and charts will be generated automatically by `make_results.py` from raw append-only logs in `runs/`. No numbers are typed by hand.*

## Core Design Principles

- **No agent frameworks:** Single ReAct, Planner + Executor, and Planner + Executor + Reviewer loops are implemented directly from scratch.
- **Anti-gaming isolation:** Each attempt runs in an isolated sandbox (`DockerSandbox` primary with `--network=none` and resource caps; `SubprocessSandbox` fallback). Hidden tests never enter the agent sandbox, and visible tests are SHA-256 verified against tampering.
- **Unified tool protocol:** Plain-text JSON action schema with Pydantic validation and exact `old_str` / `new_str` edits across all models.
- **Fair evaluation & statistics:** 47 synthetic mini-repos (`10 dev`, `10 memory_seed`, `25 held_out`, `2 sanity`), 3 seeds per held-out task, matched token budgets, task-level cluster bootstrap confidence intervals, and paired comparisons against the single-agent baseline.
- **Honest logging:** Append-only `runs/*.jsonl` separating `completed` attempts from `infra_error` (e.g., 429 rate limits).

## Repository Layout (Planned)

```text
tasks/        # Synthetic Python mini-repos (visible + hidden tests) and manifest
harness/      # Sandbox, validated tools, controls, cached LLM client, runner
agents/       # ReAct, Planner-Executor, Planner-Executor-Reviewer, cross-task memory
tracing/      # Step-by-step JSONL tracer and offline trajectory replay
tests/        # Unit tests for harness components (mocked LLMs labeled here only)
runs/         # Committed raw per-attempt logs and saved trajectories
eval.py       # Cost/token-matched evaluation runner with --resume
make_results.py  # Generates RESULTS.md, tables, and charts from runs/*.jsonl
```

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Limitations

*(To be documented honestly alongside final results—including synthetic benchmark scope, statistical power on 25 held-out tasks, and model-tier constraints.)*
