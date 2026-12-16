"""Deterministic holdout calldata derived from an evaluation seed."""

from __future__ import annotations

import hashlib

UINT256_MAX = (1 << 256) - 1
EDGE_VALUES = (0, 1, 2, 1 << 255, UINT256_MAX)


def derive_eval_seed(task_id: str, block_hash: str) -> str:
    """Bind an evaluation to a future chain block, preventing corpus overfitting."""
    payload = f"{task_id}:{block_hash}".encode("utf-8")
    return "0x" + hashlib.sha256(payload).hexdigest()


def derive_calldata(eval_seed: str, count: int) -> list[str]:
    """Return `count` deterministic 32-byte calldata words.

    The first values are fixed edge cases (0, 1, 2, 2**255, 2**256-1); the
    remainder are SHA-256 outputs keyed by the evaluation seed.
    """
    out: list[str] = []
    for i in range(count):
        if i < len(EDGE_VALUES):
            value = EDGE_VALUES[i]
        else:
            digest = hashlib.sha256(f"{eval_seed}:{i}".encode("utf-8")).digest()
            value = int.from_bytes(digest, "big")
        out.append("0x" + value.to_bytes(32, "big").hex())
    return out