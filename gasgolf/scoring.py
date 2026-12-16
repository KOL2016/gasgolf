"""Score aggregation, validator weight construction and bounty accounting."""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable, Mapping


def effective_submission_scores(submissions: Iterable[Mapping[str, object]]) -> dict[str, float]:
    """Collapse identical candidate submissions before weight normalization.

    A Sybil can register several hotkeys and submit the same candidate bytecode
    for the same task. Without this step each hotkey would earn the full score
    and the per-miner cap could be bypassed by a coalition. Here all hotkeys
    that submit the same ``candidate_hash`` on the same task share one score
    unit equally; a single hotkey therefore earns the same weight as before,
    while N identical copies earn ``1/N`` each and the same total.
    """
    groups: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for item in submissions:
        hotkey = str(item.get("hotkey", ""))
        task_id = str(item.get("task_id", ""))
        candidate_hash = str(item.get("candidate_hash", ""))
        score = max(0.0, float(item.get("score_bps", 0.0)))
        if not hotkey or not task_id or not candidate_hash or score <= 0:
            continue
        key = (task_id, candidate_hash)
        groups[key][hotkey] = max(groups[key].get(hotkey, 0.0), score)

    effective: dict[str, float] = defaultdict(float)
    for submitters in groups.values():
        share = 1.0 / len(submitters)
        for hotkey, score in submitters.items():
            effective[hotkey] += score * share
    return dict(effective)


def normalized_weights(
    scores: Mapping[str, float],
    *,
    gamma: float = 1.5,
    max_share: float = 0.35,
) -> dict[str, float]:
    """Turn non-negative miner scores into Bittensor validator weights.

    ``gamma`` concentrates weight on top performers without making the subnet
    winner-take-all. ``max_share`` caps any single miner (unless only one miner
    is eligible) so independent high-quality miners remain economically live.
    """
    positive = {hotkey: max(0.0, float(score)) for hotkey, score in scores.items()}
    positive = {hotkey: score for hotkey, score in positive.items() if score > 0}
    if not positive:
        return {}
    if len(positive) == 1:
        return {next(iter(positive)): 1.0}

    powered = {hotkey: score**gamma for hotkey, score in positive.items()}
    active = set(powered)
    weights: dict[str, float] = {}
    remaining = 1.0
    while active:
        total = sum(powered[hotkey] for hotkey in active)
        if total <= 0:
            break
        shares = {hotkey: remaining * powered[hotkey] / total for hotkey in active}
        over = [hotkey for hotkey, share in shares.items() if share > max_share + 1e-12]
        if not over:
            weights.update(shares)
            break
        for hotkey in over:
            weights[hotkey] = max_share
            remaining -= max_share
            active.remove(hotkey)
        if remaining <= 1e-12:
            break
    total_weight = sum(weights.values())
    if total_weight <= 0:
        return {}
    return {hotkey: value / total_weight for hotkey, value in weights.items()}


def bounty_split(
    scores: Mapping[str, float],
    miner_pool: float,
    *,
    top_n: int = 3,
    shares: tuple[float, ...] = (0.60, 0.25, 0.15),
) -> dict[str, float]:
    """Allocate a miner reward pool across the top valid submissions."""
    ranked = sorted(
        ((hotkey, float(score)) for hotkey, score in scores.items() if score > 0),
        key=lambda item: (-item[1], item[0]),
    )[:top_n]
    if not ranked:
        return {}
    available = shares[: len(ranked)]
    total_share = sum(available)
    return {
        hotkey: miner_pool * share / total_share
        for (hotkey, _), share in zip(ranked, available)
    }