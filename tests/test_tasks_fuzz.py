from pathlib import Path

import pytest

from gasgolf.evaluator import evaluate_submission
from gasgolf.fuzz import derive_calldata, derive_eval_seed
from gasgolf.tasks import canonical_json, load_tasks, normalize_hex


def test_tasks_are_well_formed():
    tasks = load_tasks(Path(__file__).resolve().parents[1] / "tasks")
    assert len(tasks) >= 4
    for task in tasks:
        assert task["task_id"]
        assert task["baseline_bytecode"].startswith("0x")
        assert task["public_calldata"]
        assert task["fuzz_vectors"] >= 1


def test_derive_calldata_is_deterministic_and_has_edge_cases():
    a = derive_calldata("0x" + "11" * 32, 8)
    b = derive_calldata("0x" + "11" * 32, 8)
    c = derive_calldata("0x" + "22" * 32, 8)
    assert a == b
    assert a != c
    assert a[0] == "0x" + "00" * 32
    assert a[1] == "0x" + "00" * 31 + "01"
    assert a[2] == "0x" + "00" * 31 + "02"
    assert a[3] == "0x" + "80" + "00" * 31
    assert a[4] == "0x" + "ff" * 32
    assert all(len(item) == 66 for item in a)


def test_normalize_hex_and_canonical_json():
    assert normalize_hex("6000") == "0x6000"
    assert normalize_hex("0x6000") == "0x6000"
    with pytest.raises(ValueError):
        normalize_hex("0xzz")
    assert canonical_json({"b": 1, "a": 2}) == '{"a":2,"b":1}'


def test_derive_eval_seed_binds_task_and_block():
    seed1 = derive_eval_seed("add_zero", "0x" + "aa" * 32)
    seed2 = derive_eval_seed("double", "0x" + "aa" * 32)
    assert seed1 != seed2
    assert seed1.startswith("0x") and len(seed1) == 66