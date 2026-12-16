#!/usr/bin/env python3
"""Run the full local proof-of-concept evaluation and write demo evidence."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gasgolf.evaluator import evaluate_submission
from gasgolf.fuzz import derive_eval_seed
from gasgolf.optimizer import optimize_bytecode
from gasgolf.tasks import load_tasks


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="tasks")
    parser.add_argument("--out", default="docs/demo_evaluation.json")
    parser.add_argument("--block-hash", default="0x" + "ab" * 32)
    args = parser.parse_args()

    tasks = load_tasks(args.tasks)
    report = {"schema": "gasgolf-demo-v1", "block_hash": args.block_hash, "results": []}
    print(f"{'task':<18}{'base gas':>10}{'cand gas':>10}{'saved':>9}{'score':>8}  status")
    for task in tasks:
        seed = derive_eval_seed(task["task_id"], args.block_hash)
        candidate = optimize_bytecode(task["baseline_bytecode"])
        result = evaluate_submission(task, candidate, seed)
        report["results"].append(result)
        saved_pct = result["gas_saved_bps"] / 100.0
        print(
            f"{task['task_id']:<18}{result['baseline_gas']:>10}{result['candidate_gas']:>10}"
            f"{saved_pct:>8.2f}%{result['score_bps']:>8}  {result['reason']}"
        )

    # Negative control: a semantically different candidate must score zero.
    control_task = tasks[0]
    wrong = optimize_bytecode(control_task["baseline_bytecode"])
    wrong = "0x600160005260206000f3"  # returns 1, not calldata[0:32]
    control = evaluate_submission(
        control_task, wrong, derive_eval_seed(control_task["task_id"], args.block_hash)
    )
    report["negative_control"] = control
    print(
        f"{'negative-control':<18}{control['baseline_gas']:>10}{control['candidate_gas']:>10}"
        f"{0:>8.2f}%{control['score_bps']:>8}  {control['reason']}"
    )

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())