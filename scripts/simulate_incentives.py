#!/usr/bin/env python3
"""Reproducible incentive simulations for GasGolf's Track 1 economics.

Outputs docs/incentive_simulation.json with:
- 10-miner score distribution before/after the 35% single-miner cap
- 60/25/15 bounty split and fewer-than-three-winner fallback
- Sybil duplicate-candidate attack before/after effective_submission_scores
- distinct-candidate collusion scenario and residual risk
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gasgolf.scoring import (
    bounty_split,
    effective_submission_scores,
    normalized_weights,
)

ROOT = Path(__file__).resolve().parents[1]


def uncapped_shares(scores: dict[str, float], gamma: float = 1.5) -> dict[str, float]:
    powered = {k: float(v) ** gamma for k, v in scores.items() if float(v) > 0}
    total = sum(powered.values())
    if total <= 0:
        return {}
    return {k: v / total for k, v in powered.items()}


def main() -> int:
    ten_scores = {
        "miner01": 1000,
        "miner02": 500,
        "miner03": 400,
        "miner04": 300,
        "miner05": 250,
        "miner06": 200,
        "miner07": 150,
        "miner08": 100,
        "miner09": 50,
        "miner10": 0,
    }
    ten_capped = normalized_weights(ten_scores, gamma=1.5, max_share=0.35)
    ten_uncapped = uncapped_shares(ten_scores)

    split = bounty_split(
        {"alice": 420, "bob": 390, "carol": 370, "dave": 200},
        miner_pool=1000.0,
    )
    split_two = bounty_split({"alice": 420, "bob": 390}, miner_pool=1000.0)
    split_one = bounty_split({"alice": 420}, miner_pool=1000.0)

    # Sybil: one optimizer scoring 900 bps is copied by five hotkeys; four
    # honest miners submit distinct candidates.
    honest = {"honest1": 500, "honest2": 350, "honest3": 200, "honest4": 100}
    sybil_hotkeys = [f"sybil{i}" for i in range(1, 6)]
    naive_scores = {**honest, **{hk: 900 for hk in sybil_hotkeys}}
    naive_weights = normalized_weights(naive_scores, gamma=1.5, max_share=0.35)

    submissions = [
        {"hotkey": hk, "task_id": "erc20-transfer-v1", "candidate_hash": "0xattacker", "score_bps": 900}
        for hk in sybil_hotkeys
    ] + [
        {"hotkey": hk, "task_id": "erc20-transfer-v1", "candidate_hash": f"0x{hk}", "score_bps": score}
        for hk, score in honest.items()
    ]
    effective = effective_submission_scores(submissions)
    dedup_weights = normalized_weights(effective, gamma=1.5, max_share=0.35)

    # Collusion: three distinct high-scoring candidates plus three honest ones.
    colluders = {"colluder1": 600, "colluder2": 500, "colluder3": 400}
    collusion_honest = {"honest1": 300, "honest2": 200, "honest3": 100}
    collusion_weights = normalized_weights(
        {**colluders, **collusion_honest}, gamma=1.5, max_share=0.35
    )
    collusion_coalition_share = sum(collusion_weights[k] for k in colluders)

    payload = {
        "schema": "gasgolf-incentive-simulation-v1",
        "parameters": {"gamma": 1.5, "max_share": 0.35, "bounty_shares": [0.60, 0.25, 0.15]},
        "ten_miner_distribution": {
            "scores": ten_scores,
            "uncapped_shares": {k: round(v, 6) for k, v in ten_uncapped.items()},
            "capped_weights": {k: round(v, 6) for k, v in ten_capped.items()},
            "max_weight": round(max(ten_capped.values()), 6),
            "sum_weights": round(sum(ten_capped.values()), 9),
            "cap_binding": ten_uncapped["miner01"] > 0.35,
        },
        "bounty_split_60_25_15": {
            "pool": 1000.0,
            "three_winners": split,
            "two_winners": split_two,
            "one_winner": split_one,
        },
        "sybil_duplicate_candidate": {
            "naive_weights": {k: round(v, 6) for k, v in naive_weights.items()},
            "naive_sybil_coalition_share": round(
                sum(naive_weights[k] for k in sybil_hotkeys), 6
            ),
            "effective_scores_after_dedup": {k: round(v, 6) for k, v in effective.items()},
            "dedup_weights": {k: round(v, 6) for k, v in dedup_weights.items()},
            "dedup_sybil_coalition_share": round(
                sum(dedup_weights.get(k, 0.0) for k in sybil_hotkeys), 6
            ),
        },
        "collusion_distinct_candidates": {
            "scores": {**colluders, **collusion_honest},
            "weights": {k: round(v, 6) for k, v in collusion_weights.items()},
            "colluder_coalition_share": round(collusion_coalition_share, 6),
            "residual_risk": (
                "Per-hotkey 35% cap limits each identity, not a coalition with "
                "distinct candidates; stake bonds, slashing, or identity/reputation "
                "layers are required to bound coalition share."
            ),
        },
    }
    out = ROOT / "docs" / "incentive_simulation.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())