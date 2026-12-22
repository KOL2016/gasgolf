#!/usr/bin/env python3
"""Read-only Bittensor testnet subnet snapshot for GasGolf (NetUID 758)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--network", default="test")
    parser.add_argument("--netuid", type=int, default=758)
    args = parser.parse_args()

    import bittensor as bt

    subtensor = bt.subtensor(network=args.network)
    if not subtensor.subnet_exists(args.netuid):
        print(json.dumps({"network": args.network, "netuid": args.netuid, "exists": False}))
        return 1
    mg = subtensor.metagraph(args.netuid)
    block = subtensor.get_current_block()
    snapshot = {
        "network": args.network,
        "netuid": args.netuid,
        "exists": True,
        "block": block,
        "n": int(mg.n.item()) if hasattr(mg.n, "item") else int(mg.n),
        "uids": [int(uid) for uid in mg.uids],
        "hotkeys": list(mg.hotkeys),
        "axons": [
            {"hotkey": hotkey, "ip": str(ip), "port": int(port)}
            for hotkey, ip, port in zip(mg.hotkeys, mg.axons, mg.ports)
        ],
    }
    print(json.dumps(snapshot, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())