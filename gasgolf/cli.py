"""Command line entry points for local evaluation and optimization."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .evaluator import evaluate_task_file, write_result
from .optimizer import optimize_bytecode
from .tasks import load_task


def _candidate_from_args(args: argparse.Namespace) -> str:
    if args.optimize:
        task = load_task(args.task)
        return optimize_bytecode(task["baseline_bytecode"])
    if args.candidate_file:
        return Path(args.candidate_file).read_text(encoding="utf-8").strip()
    return args.candidate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gasgolf-eval", description="GasGolf local evaluator")
    sub = parser.add_subparsers(dest="command", required=True)

    evaluate = sub.add_parser("evaluate", help="evaluate one candidate against a task")
    evaluate.add_argument("--task", required=True)
    evaluate.add_argument("--candidate")
    evaluate.add_argument("--candidate-file")
    evaluate.add_argument("--optimize", action="store_true", help="optimize baseline with reference miner")
    evaluate.add_argument("--seed", default="0x" + "00" * 32)
    evaluate.add_argument("--output")

    optimize = sub.add_parser("optimize", help="print the reference optimized bytecode for a task")
    optimize.add_argument("--task", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "optimize":
        task = load_task(args.task)
        print(optimize_bytecode(task["baseline_bytecode"]))
        return 0

    candidate = _candidate_from_args(args)
    if not candidate:
        parser.error("provide --candidate, --candidate-file or --optimize")
    result = evaluate_task_file(args.task, candidate, args.seed)
    if args.output:
        write_result(result, args.output)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("valid") else 1


if __name__ == "__main__":
    sys.exit(main())