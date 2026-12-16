"""Optional Bittensor Synapse protocol definition.

Importing this module works without bittensor installed; validator/miner CLIs
require bittensor and will raise a clear error when it is missing.
"""

from __future__ import annotations

try:  # pragma: no cover - exercised only when bittensor is installed
    import bittensor as bt

    _SYNAPSE_BASE = bt.Synapse
    BT_AVAILABLE = True
except Exception:  # pragma: no cover
    bt = None
    BT_AVAILABLE = False

    class _SYNAPSE_BASE:  # type: ignore[no-redef]
        pass


class GasGolfSynapse(_SYNAPSE_BASE):  # type: ignore[misc,valid-type]
    """Miner <-> validator request for task discovery and evaluation."""

    task_id: str = ""
    mode: str = "challenge"  # challenge | submit | evaluate
    task_json: str = ""
    candidate_bytecode: str = ""
    eval_seed: str = ""
    block_hash: str = ""

    # Validator -> miner / validator response fields.
    valid: bool = False
    semantic_match: bool = False
    score_bps: int = 0
    gas_saved_bps: int = 0
    baseline_gas: int = 0
    candidate_gas: int = 0
    cases: int = 0
    attestation: str = ""
    reason: str = ""

    required_hash_fields: list[str] = ["task_id", "mode", "candidate_bytecode", "eval_seed"]


def require_bittensor() -> "bt":
    if not BT_AVAILABLE:
        raise RuntimeError(
            "bittensor==10.5.0 is required for validator/miner commands; "
            "run: pip install -r requirements.txt"
        )
    return bt  # type: ignore[return-value]