#!/usr/bin/env python3
"""GasGolf validator neuron.

Serves task manifests and evaluation requests over a Bittensor Axon, queries
miners over Dendrite, evaluates submitted bytecode deterministically, and
commits normalized miner weights on the subtensor testnet.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any

from gasgolf.evaluator import evaluate_submission
from gasgolf.fuzz import derive_eval_seed
from gasgolf.protocol import GasGolfSynapse, require_bittensor
from gasgolf.scoring import effective_submission_scores, normalized_weights
from gasgolf.tasks import load_tasks

logger = logging.getLogger("gasgolf.validator")


class GasGolfValidator:
    def __init__(self, bt: Any, args: argparse.Namespace) -> None:
        self.bt = bt
        self.args = args
        self.netuid = args.netuid
        self.tasks = {task["task_id"]: task for task in load_tasks(args.tasks_dir)}
        self.wallet = bt.wallet(name=args.wallet, hotkey=args.hotkey)
        self.subtensor = bt.subtensor(network=args.network)
        self.metagraph = self.subtensor.metagraph(netuid=self.netuid)
        self.hotkey = self.wallet.hotkey.ss58_address
        if self.hotkey not in list(self.metagraph.hotkeys):
            raise RuntimeError(
                f"hotkey {self.hotkey} is not registered on netuid {self.netuid}; "
                "register with btcli subnet register first"
            )
        self.uid = int(list(self.metagraph.hotkeys).index(self.hotkey))
        self.dendrite = bt.dendrite(wallet=self.wallet)
        self.axon = bt.axon(wallet=self.wallet, port=args.port)
        self.axon.attach(
            forward_fn=self.handle_request,
            blacklist_fn=self.blacklist,
            priority_fn=self.priority,
        )

    async def handle_request(self, synapse: GasGolfSynapse) -> GasGolfSynapse:
        """Axon endpoint: task discovery and single-submission audit."""
        if synapse.mode == "challenge":
            task = self.tasks.get(synapse.task_id)
            if task is None:
                synapse.reason = "unknown task_id"
                return synapse
            synapse.task_json = json.dumps(task, sort_keys=True)
            synapse.valid = True
            synapse.reason = "task manifest"
            return synapse

        if synapse.mode == "evaluate":
            task = self.tasks.get(synapse.task_id)
            if task is None:
                synapse.reason = "unknown task_id"
                return synapse
            result = evaluate_submission(
                task, synapse.candidate_bytecode, synapse.eval_seed or "0x" + "00" * 32
            )
            for field in (
                "valid",
                "semantic_match",
                "score_bps",
                "gas_saved_bps",
                "baseline_gas",
                "candidate_gas",
                "cases",
                "attestation",
                "reason",
            ):
                setattr(synapse, field, result.get(field))
            return synapse

        synapse.reason = f"unsupported mode: {synapse.mode}"
        return synapse

    def blacklist(self, synapse: GasGolfSynapse) -> tuple[bool, str]:
        hotkey = getattr(getattr(synapse, "dendrite", None), "hotkey", None)
        if hotkey not in set(self.metagraph.hotkeys):
            return True, "requester is not registered on this subnet"
        return False, "registered requester"

    def priority(self, synapse: GasGolfSynapse) -> float:
        return 1.0

    async def score_round(self) -> dict[str, float]:
        """Query all peer axons for each task and build a score map by hotkey."""
        block = self.subtensor.get_current_block()
        block_hash = self.subtensor.get_block_hash(block)
        self.metagraph = self.subtensor.metagraph(netuid=self.netuid)
        metagraph = self.metagraph
        hotkeys = list(metagraph.hotkeys)
        peer_uids = [int(uid) for uid in metagraph.uids if int(uid) != self.uid]
        if not peer_uids:
            logger.warning("no peer neurons found on netuid %s", self.netuid)
            return {}
        axons = [metagraph.axons[uid] for uid in peer_uids]
        submissions: list[dict[str, Any]] = []
        for task in self.tasks.values():
            seed = derive_eval_seed(task["task_id"], block_hash)
            request = GasGolfSynapse(
                task_id=task["task_id"],
                mode="solve",
                task_json=json.dumps(task, sort_keys=True),
                eval_seed=seed,
            )
            responses = await self.dendrite.forward(axons, request, timeout=self.args.timeout)
            if not isinstance(responses, list):
                responses = [responses]
            for uid, response in zip(peer_uids, responses):
                candidate = getattr(response, "candidate_bytecode", "")
                if not candidate:
                    continue
                result = evaluate_submission(task, candidate, seed)
                if result["valid"]:
                    submissions.append(
                        {
                            "hotkey": hotkeys[uid],
                            "task_id": task["task_id"],
                            "candidate_hash": result["candidate_hash"],
                            "score_bps": result["score_bps"],
                        }
                    )
        effective = effective_submission_scores(submissions)
        return {hotkey: score_bps / 100.0 for hotkey, score_bps in effective.items()}

    async def score_and_set_weights(self) -> None:
        scores = await self.score_round()
        weights = normalized_weights(scores, gamma=self.args.gamma, max_share=self.args.max_share)
        if not weights:
            logger.warning("no valid miner submissions; skipping weight update")
            return
        hotkeys = list(self.metagraph.hotkeys)
        uids = [hotkeys.index(hotkey) for hotkey in weights]
        values = [weights[hotkey] for hotkey in weights]
        logger.info("setting weights: %s", dict(zip(uids, values)))
        response = self.subtensor.set_weights(
            wallet=self.wallet,
            netuid=self.netuid,
            uids=uids,
            weights=values,
            wait_for_inclusion=True,
            wait_for_finalization=True,
        )
        if not getattr(response, "success", False):
            logger.error("set_weights failed: %s", getattr(response, "message", response))

    async def run(self) -> None:
        self.axon.start()
        logger.info("validator axon started on port %s", self.args.port)
        try:
            self.subtensor.serve_axon(netuid=self.netuid, axon=self.axon)
            while True:
                await self.score_and_set_weights()
                if self.args.once:
                    break
                await asyncio.sleep(self.args.interval)
        finally:
            self.axon.stop()
            logger.info("validator axon stopped")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="GasGolf validator neuron")
    parser.add_argument("--wallet", default="default")
    parser.add_argument("--hotkey", default="default")
    parser.add_argument("--network", default="test")
    parser.add_argument("--netuid", type=int, default=758)
    parser.add_argument("--port", type=int, default=8091)
    parser.add_argument("--tasks-dir", default="tasks")
    parser.add_argument("--timeout", type=float, default=12.0)
    parser.add_argument("--gamma", type=float, default=1.5)
    parser.add_argument("--max-share", type=float, default=0.35)
    parser.add_argument("--interval", type=int, default=3600)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--log-level", default="INFO")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO))
    bt = require_bittensor()
    validator = GasGolfValidator(bt, args)
    try:
        asyncio.run(validator.run())
    except KeyboardInterrupt:
        logger.info("interrupted")
    return 0


if __name__ == "__main__":
    sys.exit(main())