"""Task loading and deterministic task hashing."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = (
    "task_id",
    "title",
    "baseline_bytecode",
    "public_calldata",
    "hardfork",
    "fuzz_vectors",
)


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def normalize_hex(value: str) -> str:
    text = value.strip().lower()
    if text.startswith("0x"):
        text = text[2:]
    if not text or len(text) % 2:
        raise ValueError("hex value must contain an even, non-zero number of nibbles")
    bytes.fromhex(text)
    return "0x" + text


def task_hash(task: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(task).encode("utf-8")).hexdigest()


def load_task(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    task = json.loads(p.read_text(encoding="utf-8"))
    missing = [key for key in REQUIRED_FIELDS if key not in task]
    if missing:
        raise ValueError(f"task is missing fields: {', '.join(missing)}")
    task["baseline_bytecode"] = normalize_hex(task["baseline_bytecode"])
    if not isinstance(task["public_calldata"], list) or not task["public_calldata"]:
        raise ValueError("public_calldata must be a non-empty list")
    task["public_calldata"] = [normalize_hex(item) for item in task["public_calldata"]]
    if task["hardfork"].lower() not in {"shanghai", "cancun", "prague"}:
        raise ValueError("hardfork must be one of shanghai, cancun, prague")
    task["hardfork"] = task["hardfork"].lower()
    task["fuzz_vectors"] = int(task["fuzz_vectors"])
    if task["fuzz_vectors"] < 0:
        raise ValueError("fuzz_vectors cannot be negative")
    task.setdefault("gas_limit", 3_000_000)
    task.setdefault("max_bytecode_bytes", 24_576)  # EIP-170
    task.setdefault("min_gain_bps", 10)  # 0.10%
    return task


def load_tasks(directory: str | Path) -> list[dict[str, Any]]:
    paths = sorted(Path(directory).glob("*.json"))
    if not paths:
        raise FileNotFoundError(f"no task JSON files found in {directory}")
    return [load_task(path) for path in paths]