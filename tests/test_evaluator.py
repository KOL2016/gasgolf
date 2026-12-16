from pathlib import Path

import pytest

from gasgolf.evaluator import evaluate_submission
from gasgolf.fuzz import derive_eval_seed
from gasgolf.optimizer import optimize_bytecode
from gasgolf.tasks import load_task

ROOT = Path(__file__).resolve().parents[1]
HAS_NODE_MODULES = (ROOT / "node_modules" / "@ethereumjs" / "evm").exists()
pytestmark = pytest.mark.skipif(not HAS_NODE_MODULES, reason="run npm install first")


@pytest.mark.parametrize(
    "task_name",
    [
        "add_zero",
        "double",
        "square",
        "dup_pop",
        "erc20_balanceof",
        "erc20_transfer",
        "proxy_delegatecall",
        "vault_preview_deposit",
        "router_get_amount_out",
        "fee_splitter",
    ],
)
def test_reference_optimizer_is_valid_and_saves_gas(task_name):
    task = load_task(ROOT / "tasks" / f"{task_name}.json")
    seed = derive_eval_seed(task["task_id"], "0x" + "ab" * 32)
    candidate = optimize_bytecode(task["baseline_bytecode"])
    result = evaluate_submission(task, candidate, seed)
    assert result["semantic_match"] is True
    assert result["valid"] is True
    assert result["score_bps"] > 0
    assert result["candidate_gas"] < result["baseline_gas"]
    assert result["attestation"].startswith("0x")


def test_semantic_mismatch_scores_zero():
    task = load_task(ROOT / "tasks" / "double.json")
    bad = "0x600160005260206000f3"  # constant 1, not 2*x
    result = evaluate_submission(task, bad, "0x" + "00" * 32)
    assert result["semantic_match"] is False
    assert result["valid"] is False
    assert result["score_bps"] == 0
    assert result["reason"].startswith("semantic mismatch")


def test_evaluation_is_deterministic_for_same_seed():
    task = load_task(ROOT / "tasks" / "square.json")
    seed = derive_eval_seed("square", "0x" + "cd" * 32)
    candidate = optimize_bytecode(task["baseline_bytecode"])
    a = evaluate_submission(task, candidate, seed)
    b = evaluate_submission(task, candidate, seed)
    assert a["attestation"] == b["attestation"]
    assert a["candidate_gas"] == b["candidate_gas"]