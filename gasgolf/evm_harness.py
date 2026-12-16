"""Python bridge to the EthereumJS Cancun execution harness."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

HARNESS = Path(__file__).resolve().parent.parent / "benchmark" / "evm_harness.mjs"


class HarnessError(RuntimeError):
    pass


def run_cases(cases: list[dict[str, Any]], timeout: int = 120) -> list[dict[str, Any]]:
    """Run a batch of EVM cases in a single Node process.

    Each case is ``{"code": "0x...", "data": "0x...", "hardfork": "cancun",
    "gas_limit": 3000000}``. The returned records contain ``gas``,
    ``return_value``, ``exception``, ``logs`` and ``refund``.
    """
    if not HARNESS.exists():
        raise HarnessError(f"EVM harness not found at {HARNESS}")
    node = shutil.which("node")
    if node is None:
        raise HarnessError("Node.js is required to execute EVM benchmarks")
    proc = subprocess.run(
        [node, str(HARNESS)],
        input=json.dumps({"cases": cases}),
        text=True,
        encoding="utf-8",
        capture_output=True,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        raise HarnessError(
            "EVM harness failed with exit code "
            f"{proc.returncode}: {proc.stderr.strip()[:1500]}"
        )
    try:
        payload = json.loads(proc.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise HarnessError(f"invalid harness output: {proc.stdout[:500]!r}") from exc
    if not payload.get("ok"):
        raise HarnessError(f"EVM harness error: {payload.get('error', 'unknown')}")
    results = payload.get("results")
    if not isinstance(results, list) or len(results) != len(cases):
        raise HarnessError("EVM harness returned an unexpected result count")
    return results