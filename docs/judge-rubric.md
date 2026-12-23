# GasGolf — Track 1 Judge One-Pager

**One-line pitch.** GasGolf is a Bittensor subnet that turns EVM runtime-bytecode gas optimization into a verifiable market: validators publish real tasks, miners submit equivalent lower-gas bytecode, and an EVM differential evaluator scores each submission with deterministic attestations.

**Links.** Canonical repository: https://github.com/KOL2016/gasgolf · HackQuest project: https://www.hackquest.io/zh-cn/projects/GasGolf-qYx0xw · Testnet NetUID: **758** (`wss://test.finney.opentensor.ai:443`).

## Track 1 scoring map

| Criterion | Weight | Evidence and proof |
| --- | ---: | --- |
| Market relevance & commercial potential | 15% | Gas is a recurring cost for L2s, DeFi, MEV, and audit firms. Wedge: free reproducible audit report → paid bounty pool → private task room / CI. See `docs/gtm.md`. |
| Incentive mechanism design | 30% | Basis-point gas score; strict semantic gate; `score^1.5` weight curve; 35% single-miner cap; 60/25/15 bounty split; duplicate-candidate Sybil dedupe. Simulation: 10-miner cap binds at 35%; five-hotkey copy-Sybil drops from 86.23% to 35.90%. Code: `gasgolf/scoring.py`, `scripts/simulate_incentives.py`, `docs/economics.md`, `docs/incentive_simulation.json`. |
| Suitability for Bittensor | 10% | Native validator/miner roles, Synapse protocol, metagraph discovery, axon serving, `set_weights`; testnet NetUID 758 live with 3 registered neurons (UID 0 validator; UID 1-2 miners), public Axons, and a completed commit-reveal v3 loop that revealed differentiated weights (`Weights[758][0]=[(1,65535),(2,43690)]`, `60:40`). See `gasgolf/protocol.py`, `gasgolf/neurons/`, `docs/testnet.md`. |
| Technical execution | 25% | 26 passing tests. EVM differential evaluator on EthereumJS Cancun with storage support, block-hash-derived holdout fuzzing, EIP-170 size guard, deterministic attestations, CLI. 10 benchmark tasks: 4 microbenchmarks plus 6 compiled Solidity contracts (ERC-20, proxy, vault, router, fee splitter). Demo: `docs/demo_evaluation.json`, `docs/benchmark-suite.md`. |
| Scalability & economic sustainability | 10% | Batch Node harness, normalized scoring, treasury fee (initial 2%), paid task pools, enterprise subscriptions. See `docs/architecture.md`, `docs/economics.md`. |
| Go-to-market strategy | 10% | Concrete beachhead, funnel, channels, 90-day milestones, pricing, and moats. See `docs/gtm.md`. |

## Verified numbers (2026-12-16 / testnet re-checked 2026-12-23)

- `python -m pytest -q`: **26 passed**.
- 10 tasks evaluated; negative control scores **0** for semantic mismatch.
- Real Solidity tasks and reference-miner savings:

| Task | Baseline gas | Candidate gas | Saved | Score |
| --- | ---: | ---: | ---: | ---: |
| `erc20-balanceof-v1` | 14,630 | 14,552 | 0.53% | 53 bps |
| `erc20-transfer-v1` | 55,748 | 55,593 | 0.27% | 27 bps |
| `proxy-delegatecall-v1` | 42,927 | 42,819 | 0.25% | 25 bps |
| `vault-preview-deposit-v1` | 82,398 | 82,300 | 0.11% | 11 bps |
| `router-get-amount-out-v1` | 12,846 | 12,642 | 1.58% | 158 bps |
| `fee-splitter-v1` | 11,776 | 11,594 | 1.54% | 154 bps |

- 10-miner simulation: top miner uncapped share 47.93% → capped 35.00%; weights sum to 1.0.
- Sybil simulation: five hotkeys copying one 900-bps candidate: 86.23% naive coalition weight → 35.90% after deduplication.
- Collusion simulation (three distinct candidates 600/500/400 vs 300/200/100): colluder coalition 78.96%; documented residual risk requiring stake/slashing or reputation layers.
- Testnet (NetUID 758, queried 2026-12-23 at block 8718131): `SubnetworkN=3`, `Tempo=360`, `Weights[758][0]=[(1,65535),(2,43690)]` (`60:40` UID 1:UID 2), `LastUpdate[758]=[8718018,8717436,8717439]`, owner `5GQnJnfXDWuQ9HWTLBg1Qz96oFtWUXNKFHZbqCTzs8Jhve8E`, coldkey free balance `2.094253454 TAO`. Final commit landed at block `8718017` with drand `reveal_round=35052753`; `TimelockedWeightsRevealed(758, UID 0)` and `WeightsSet(758, 0)` were emitted at block `8718119`.

## Honest gaps and limitations

- **Live-loop scope:** the NetUID 758 validator loop uses a 3-question Solidity keyword synapse (`calldata`, `unchecked`, `immutable`) to prove miner discovery, Axon transport, score aggregation, and commit-reveal weight setting end to end. It does not yet run the full EVM bytecode differential evaluation on-chain; the 10-task EVM evaluator is implemented and tested offline in `gasgolf/evaluator.py`, `tasks/`, and `tests/`.
- **Weight differentiation:** resolved on NetUID 758 — the final live round scored UID 1 at `1.0` and UID 2 at `0.667`, and the revealed on-chain weights are `60:40` (`[(1,65535),(2,43690)]`).
- **On-chain identity:** NetUID 758 identity points to `KOL2016` and `https://github.com/KOL2016/gasgolf`. The older NetUID 720 identity is historical and is not used for this submission.
- **Optimizer scope:** reference miner is a small peephole optimizer (PUSH0 + jump-target relocation); stronger miners can replace it through the same protocol.
- **Incentive residual risk:** per-hotkey cap does not bound a coalition of distinct submissions; duplicate-candidate dedupe only handles exact copies.
- Gas numbers are deterministic EVM execution costs for the listed hardfork and calldata, not live mainnet transaction traces.

## Reproduce

```bash
python -m pip install -r requirements.txt
npm install
node scripts/build_real_tasks.mjs
python scripts/run_local_demo.py --out docs/demo_evaluation.json
python scripts/simulate_incentives.py
python -m pytest -q
```

Prior-work disclosure: `DISCLOSURE.md`. Workflow evidence: `docs/demo_script.md`, `docs/demo_video.mp4`.
