# Prior Work Disclosure

This file discloses prior work as required by the 2026 Bittensor Global Hackathon rules for existing projects.

## Existing project

- **Project:** GasGolf — verifiable EVM gas-optimization bounty subnet.
- **Prior submission record:** HackQuest project page `https://www.hackquest.io/zh-cn/projects/GasGolf-qYx0xw`.
- **Prior repository URL listed on HackQuest and in the Bittensor testnet subnet identity:** `https://github.com/AceVikings/gasgolf`. That URL returned HTTP 404 during public verification on 2026-12-15/16.
- **Prior HackQuest form values:** Testnet NetUID `720`; wallet identifier `0xd269F605F38784B76B747d0905033ad18b4C6DE5` (EVM-format address recorded in the submission form).

## On-chain deployment already completed

- GasGolf is registered on the Bittensor testnet (`wss://test.finney.opentensor.ai:443`) at **NetUID 720**.
- A read-only RPC query on 2026-12-16 returned the subnet identity string: `GasGolf`, `https://github.com/AceVikings/gasgolf`, `Verifiable EVM gas-optimization bounty subnet`, and `Bittensor Global Hackathon 2026 testnet entry`.
- Updating that on-chain URL requires the controlling coldkey/wallet, which was not available in the build environment.

## Work created for this repository

The repository at `https://github.com/KOL2016/gasgolf` is the canonical public source for the hackathon submission. The reference implementation in this repository was assembled and verified locally on 2026-12-16:

- Python task loader, deterministic holdout fuzzing, EthereumJS EVM harness (including persistent storage support for real Solidity bytecode), differential evaluator, jump-target-aware bytecode optimizer, scoring/bounty engine with duplicate-candidate Sybil deduplication, and Bittensor 10.5 protocol/neuron modules.
- Ten benchmark tasks: four hand-assembled microbenchmarks plus six tasks compiled from five Solidity source contracts (`contracts/MiniERC20.sol`, `UpgradeProxy.sol`, `MiniVault.sol`, `MiniRouter.sol`, `FeeSplitter.sol`).
- Local end-to-end demo producing `docs/demo_evaluation.json`, and incentive simulations producing `docs/incentive_simulation.json` (10-miner weights, 35% cap, 60/25/15 split, copy-Sybil and collusion scenarios).
- 26 passing tests covering optimizer behavior and jump relocation, fuzzing, evaluator validity and negative controls, scoring caps, duplicate-candidate deduplication, and bounty splits.

No claim is made that live public validator/miner endpoints were running during local verification, or that the NetUID 720 `--once` miner→validator→set_weights cycle was executed: the environment had no Bittensor coldkey/hotkey wallet, and all six registered testnet hotkeys currently report no Axon endpoint. The testnet subnet registration pre-dates this repository migration; the evaluator and neuron implementation are new reference code for this submission.

## Canonical repository after migration

`https://github.com/KOL2016/gasgolf`

The HackQuest project page and on-chain identity should point to this URL before final judging.