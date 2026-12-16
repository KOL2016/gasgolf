"""Deterministic, replayable submission evaluator."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .evm_harness import run_cases
from .fuzz import derive_calldata
from .tasks import canonical_json, normalize_hex, task_hash

EVALUATOR_ID = "gasgolf-evm-v1"


def normalize_bytecode(value: str) -> str:
    try:
        return normalize_hex(value)
    except ValueError as exc:
        raise ValueError(f"invalid candidate bytecode: {exc}") from exc


def bytecode_size(bytecode: str) -> int:
    return len(bytes.fromhex(bytecode[2:]))


def semantic_signature(record: dict[str, Any]) -> str:
    return canonical_json(
        {
            "return_value": record.get("return_value", "0x"),
            "exception": record.get("exception"),
            "logs": record.get("logs", []),
        }
    )


def evaluate_submission(
    task: dict[str, Any],
    candidate_bytecode: str,
    eval_seed: str,
    *,
    real_eval: bool = True,
) -> dict[str, Any]:
    """Evaluate a candidate against public + seed-derived holdout calldata.

    A submission receives a non-zero score only when:
      1. bytecode is valid hex and within the EIP-170 size limit;
      2. every public and holdout case matches the baseline's return data,
         revert/exception status and logs exactly;
      3. aggregate gas usage strictly improves by at least ``min_gain_bps``.
    """
    try:
        candidate = normalize_bytecode(candidate_bytecode)
    except ValueError as exc:
        return {
            "task_id": task.get("task_id", "unknown"),
            "valid": False,
            "semantic_match": False,
            "score_bps": 0,
            "gas_saved_bps": 0,
            "baseline_gas": 0,
            "candidate_gas": 0,
            "cases": 0,
            "reason": str(exc),
        }

    size = bytecode_size(candidate)
    max_size = int(task.get("max_bytecode_bytes", 24_576))
    if size > max_size:
        return {
            "task_id": task["task_id"],
            "valid": False,
            "semantic_match": False,
            "score_bps": 0,
            "gas_saved_bps": 0,
            "baseline_gas": 0,
            "candidate_gas": 0,
            "cases": 0,
            "candidate_size": size,
            "reason": "candidate exceeds max_bytecode_bytes",
        }

    public_cases = list(task["public_calldata"])
    fuzz_cases = derive_calldata(eval_seed, int(task.get("fuzz_vectors", 0)))
    calldata = public_cases + fuzz_cases
    hardfork = task.get("hardfork", "cancun")
    gas_limit = str(int(task.get("gas_limit", 3_000_000)))
    baseline = task["baseline_bytecode"]

    calls: list[dict[str, Any]] = []
    for data in calldata:
        calls.append(
            {"code": baseline, "data": data, "hardfork": hardfork, "gas_limit": gas_limit}
        )
        calls.append(
            {"code": candidate, "data": data, "hardfork": hardfork, "gas_limit": gas_limit}
        )

    results = run_cases(calls)
    base_results = results[0::2]
    cand_results = results[1::2]

    mismatches: list[int] = []
    for index, (base_record, cand_record) in enumerate(zip(base_results, cand_results)):
        if semantic_signature(base_record) != semantic_signature(cand_record):
            mismatches.append(index)
            break

    baseline_gas = sum(int(record["gas"]) for record in base_results)
    candidate_gas = sum(int(record["gas"]) for record in cand_results)
    saved = max(0, baseline_gas - candidate_gas)
    saved_bps = (saved * 10_000) // baseline_gas if baseline_gas else 0
    min_gain_bps = int(task.get("min_gain_bps", 10))
    semantic_match = not mismatches
    valid = semantic_match
    reason = "ok"
    if not semantic_match:
        reason = f"semantic mismatch on case {mismatches[0]}"
    elif saved_bps < min_gain_bps:
        reason = f"gas improvement below {min_gain_bps} bps"

    score_bps = saved_bps if valid and reason == "ok" else 0
    candidate_hash = "0x" + hashlib.sha256(bytes.fromhex(candidate[2:])).hexdigest()
    t_hash = task_hash(task)
    payload = {
        "evaluator": EVALUATOR_ID,
        "task_id": task["task_id"],
        "task_hash": t_hash,
        "candidate_hash": candidate_hash,
        "eval_seed": eval_seed,
        "hardfork": hardfork,
        "public_cases": len(public_cases),
        "fuzz_cases": len(fuzz_cases),
        "cases": len(calldata),
        "semantic_match": semantic_match,
        "baseline_gas": baseline_gas,
        "candidate_gas": candidate_gas,
        "gas_saved_bps": saved_bps,
        "score_bps": score_bps,
        "candidate_size": size,
        "reason": reason,
    }
    attestation = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()
    return {
        **payload,
        "valid": valid,
        "attestation": "0x" + attestation,
        "candidate_bytecode": candidate,
    }


def evaluate_task_file(task_path: str | Path, candidate_bytecode: str, eval_seed: str) -> dict[str, Any]:
    from .tasks import load_task

    return evaluate_submission(load_task(task_path), candidate_bytecode, eval_seed)


def write_result(result: dict[str, Any], output_path: str | Path) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")