from gasgolf.scoring import bounty_split, normalized_weights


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