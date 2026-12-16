#!/usr/bin/env python3
"""GasGolf miner neuron.

The reference miner applies deterministic peephole optimizations to the task's
runtime bytecode. The protocol is optimizer-agnostic: replace ``solve_task``
with a stronger optimizer as long as observable EVM behavior is preserved.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from typing import Any

from gasgolf.optimizer import optimize_bytecode
from gasgolf.protocol import GasGolfSynapse, require_bittensor
from gasgolf.tasks import load_task

logger = logging.getLogger("gasgolf.miner")


def solve_task(task: dict[str, Any]) -> str:
    return optimize_bytecode(task["baseline_bytecode"])


class GasGolfMiner:
    def __init__(self, bt: Any, args: argparse.Namespace) -> None:
        self.args = args
        self.wallet = bt.wallet(name=args.wallet, hotkey=args.hotkey)
        self.subtensor = bt.subtensor(network=args.network)
        self.metagraph = self.subtensor.metagraph(netuid=args.netuid)
        self.hotkey = self.wallet.hotkey.ss58_address
        if self.hotkey not in list(self.metagraph.hotkeys):
            raise RuntimeError(
                f"hotkey {self.hotkey} is not registered on netuid {args.netuid}; "
                "register with btcli subnet register first"
            )
        self.axon = bt.axon(wallet=self.wallet, port=args.port)
        self.axon.attach(
            forward_fn=self.handle_request,
            blacklist_fn=self.blacklist,
            priority_fn=self.priority,
        )

    async def handle_request(self, synapse: GasGolfSynapse) -> GasGolfSynapse:
        if synapse.mode != "solve":
            synapse.reason = f"unsupported mode: {synapse.mode}"
            return synapse
        try:
            task = json.loads(synapse.task_json)
            if task.get("task_id") != synapse.task_id:
                raise ValueError("task_id mismatch")
            synapse.candidate_bytecode = solve_task(task)
            synapse.reason = "optimized with gasgolf reference peephole miner"
        except Exception as exc:  # malformed tasks must not crash the miner
            synapse.reason = f"miner error: {exc}"
        return synapse

    def blacklist(self, synapse: GasGolfSynapse) -> tuple[bool, str]:
        hotkey = getattr(getattr(synapse, "dendrite", None), "hotkey", None)
        if hotkey not in set(self.metagraph.hotkeys):
            return True, "requester is not registered on this subnet"
        return False, "registered requester"

    def priority(self, synapse: GasGolfSynapse) -> float:
        return 1.0

    async def run(self) -> None:
        self.axon.start()
        logger.info("miner axon started on port %s", self.args.port)
        try:
            self.subtensor.serve_axon(netuid=self.args.netuid, axon=self.axon)
            await asyncio.Event().wait()
        finally:
            self.axon.stop()
            logger.info("miner axon stopped")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="GasGolf miner neuron")
    parser.add_argument("--wallet", default="default")
    parser.add_argument("--hotkey", default="default")
    parser.add_argument("--network", default="test")
    parser.add_argument("--netuid", type=int, default=720)
    parser.add_argument("--port", type=int, default=8092)
    parser.add_argument("--local-task", help="optimize one local task JSON and exit (no wallet needed)")
    parser.add_argument("--log-level", default="INFO")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO))
    if args.local_task:
        task = load_task(args.local_task)
        print(json.dumps({"task_id": task["task_id"], "candidate_bytecode": solve_task(task)}, indent=2))
        return 0
    bt = require_bittensor()
    miner = GasGolfMiner(bt, args)
    try:
        asyncio.run(miner.run())
    except KeyboardInterrupt:
        logger.info("interrupted")
    return 0


if __name__ == "__main__":
    sys.exit(main())