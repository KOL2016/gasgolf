from gasgolf.scoring import (
    bounty_split,
    effective_submission_scores,
    normalized_weights,
)


def test_normalized_weights_sum_to_one():
    weights = normalized_weights({"a": 10.0, "b": 9.0, "c": 8.0, "d": 7.0, "e": 6.0})
    assert abs(sum(weights.values()) - 1.0) < 1e-9
    assert weights["a"] > weights["b"] > weights["c"] > weights["d"] > weights["e"]


def test_normalized_weights_respect_max_share():
    weights = normalized_weights({"a": 1000.0, "b": 10.0, "c": 10.0, "d": 10.0}, max_share=0.35)
    assert abs(sum(weights.values()) - 1.0) < 1e-9
    assert max(weights.values()) <= 0.35 + 1e-9


def test_normalized_weights_single_and_empty():
    assert normalized_weights({"only": 3.0}) == {"only": 1.0}
    assert normalized_weights({"a": 0.0}) == {}
    assert normalized_weights({}) == {}


def test_bounty_split_orders_top_three_and_conserves_pool():
    split = bounty_split({"a": 10, "b": 20, "c": 5, "d": 30}, 1000.0)
    assert split == {"d": 600.0, "b": 250.0, "a": 150.0}
    assert abs(sum(split.values()) - 1000.0) < 1e-9


def test_effective_submission_scores_dedupes_identical_candidates():
    submissions = [
        {"hotkey": "a", "task_id": "t1", "candidate_hash": "0xsame", "score_bps": 900},
        {"hotkey": "b", "task_id": "t1", "candidate_hash": "0xsame", "score_bps": 900},
        {"hotkey": "c", "task_id": "t1", "candidate_hash": "0xother", "score_bps": 300},
    ]
    scores = effective_submission_scores(submissions)
    assert scores["a"] == 450.0
    assert scores["b"] == 450.0
    assert scores["c"] == 300.0
    # Two identical copies still count as one 900-bps unit in total.
    assert scores["a"] + scores["b"] == 900.0


def test_effective_submission_scores_ignores_zero_scores_and_keeps_distinct_tasks():
    submissions = [
        {"hotkey": "a", "task_id": "t1", "candidate_hash": "0x1", "score_bps": 0},
        {"hotkey": "a", "task_id": "t2", "candidate_hash": "0x1", "score_bps": 200},
        {"hotkey": "b", "task_id": "t2", "candidate_hash": "0x2", "score_bps": 150},
    ]
    scores = effective_submission_scores(submissions)
    assert scores == {"a": 200.0, "b": 150.0}