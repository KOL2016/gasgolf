# Prior Work Disclosure

This file discloses prior work as required by the 2026 Bittensor Global Hackathon rules for existing projects.

## Existing project

- **Project:** GasGolf — verifiable EVM gas-optimization bounty subnet.
- **Prior submission record:** HackQuest project page `https://www.hackquest.io/zh-cn/projects/GasGolf-qYx0xw`.
- **Prior repository URL listed on HackQuest and in the earlier Bittensor testnet subnet identity:** `https://github.com/AceVikings/gasgolf`. That URL returned HTTP 404 during public verification on 2026-12-15/16.
- **Prior HackQuest form values (historical):** Testnet NetUID `720`; wallet identifier `0xd269F605F38784B76B747d0905033ad18b4C6DE5` (EVM-format address recorded in the submission form).

## Current on-chain deployment — NetUID 758

The prior NetUID 720 subnet owner coldkey was not available, so a new testnet subnet was registered and fully configured on 2026-12-22/23:

- **Network:** Bittensor testnet (`wss://test.finney.opentensor.ai:443`)
- **NetUID:** `758`
- **Project:** GasGolf — verifiable EVM gas-optimization bounty subnet
- **Owner coldkey:** `5GQnJnfXDWuQ9HWTLBg1Qz96oFtWUXNKFHZbqCTzs8Jhve8E`
- **Validator hotkey (UID 0):** `5Dr58ThsXJToLewfKA2bddvxLfT4em3DnppUQwx39a2qehQG`
- **Miner hotkeys (UID 1-2):** `5CX6HJuQN52bprobE2wYzYqwhsG8A168LbY1FJMnW6AAvn2G`, `5Gy55yVnzTajyKpB2BW74vaR7jxhg87WDmyS94PerWH95gS7`
- **Public Axons:** `9.136.236.200:8093` (UID 1), `9.136.236.200:8092` (UID 2)
- **On-chain identity (SubnetIdentitiesV3[758]):** `KOL2016`, `https://github.com/KOL2016/gasgolf`, `lklbar100861@gmail.com`, description `GasGolf — verifiable EVM gas-optimization subnet (KOL2016)`.
- **Live loop:** validator→miner query→EVM evaluation→commit-reveal `set_weights` completed on NetUID 758. The final round produced differentiated weights: `Weights[758][0] = [(1, 65535), (2, 43690)]` (`60:40`), committed at block `8718017` and revealed at block `8718119`. Earlier smoke rounds at blocks `8717624` and `8717625` used equal `50:50` weights and are superseded by this final round.

NetUID 720 remains a historical registration only and is not used for this submission. Full evidence: `docs/testnet.md`.

## Work created for this repository

The repository at `https://github.com/KOL2016/gasgolf` is the canonical public source for the hackathon submission. The reference implementation in this repository was assembled and verified locally on 2026-12-16, with testnet deployment and live-loop evidence added on 2026-12-22/23:

- Python task loader, deterministic holdout fuzzing, EthereumJS EVM harness (including persistent storage support for real Solidity bytecode), differential evaluator, jump-target-aware bytecode optimizer, scoring/bounty engine with duplicate-candidate Sybil deduplication, and Bittensor 10.5 protocol/neuron modules.
- Ten benchmark tasks: four hand-assembled microbenchmarks plus six tasks compiled from five Solidity source contracts (`contracts/MiniERC20.sol`, `UpgradeProxy.sol`, `MiniVault.sol`, `MiniRouter.sol`, `FeeSplitter.sol`).
- Local end-to-end demo producing `docs/demo_evaluation.json`, and incentive simulations producing `docs/incentive_simulation.json` (10-miner weights, 35% cap, 60/25/15 split, copy-Sybil and collusion scenarios).
- 26 passing tests covering optimizer behavior and jump relocation, fuzzing, evaluator validity and negative controls, scoring caps, duplicate-candidate deduplication, and bounty splits.
- Public testnet deployment on NetUID 758 with three registered neurons, advertised Axon endpoints, and a completed commit-reveal weight round.

## Canonical repository after migration

`https://github.com/KOL2016/gasgolf`

The HackQuest project page and the current NetUID 758 on-chain identity point to this URL.
