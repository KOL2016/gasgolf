# Track 1 Judging Map

Scoring weights are from the 2026 Bittensor Global Hackathon Track 1 rules.

| Criterion | Weight | Evidence in this repository | Demo proof |
| --- | ---: | --- | --- |
| Market relevance & commercial potential | 15% | EVM gas optimization is a recurring rollup/dApp cost; GTM targets audit firms, L2s, and DeFi protocols; free audit funnel and paid bounty pools | `docs/gtm.md`, `README.md` |
| Incentive mechanism design | 30% | Gas-savings score in basis points; strict semantic gate; power-law weight curve; 35% cap; 60/25/15 bounty split; attack table | `docs/economics.md`, `gasgolf/scoring.py`, `tests/test_scoring.py` |
| Bittensor fit | 10% | Native validator/miner roles; Dendrite/Axon/Synapse protocol; metagraph discovery; `set_weights`; testnet NetUID 720 | `gasgolf/protocol.py`, `gasgolf/neurons/`, `docs/testnet.md` |
| Technical execution | 25% | Working evaluator on EthereumJS EVM; seed-derived fuzzing; deterministic attestations; CLI; passing test suite; local demo artifact | `docs/demo_evaluation.json`, `tests/`, `benchmark/evm_harness.mjs` |
| Scalability & economic sustainability | 10% | Batch EVM harness; normalized scoring; treasury fee and enterprise subscription design; emission-independent demand layer | `docs/architecture.md`, `docs/economics.md` |
| GTM strategy | 10% | Concrete beachhead, 90-day milestone table, pricing, distribution channels, moats | `docs/gtm.md` |

## Verification checklist

- Public GitHub repository with README, install steps, runnable PoC, and demo instructions.
- Local demo reproducible with `python scripts/run_local_demo.py`.
- Tests reproducible with `python -m pytest -q`.
- Testnet NetUID 720 documented with chain query evidence.
- Prior work disclosed in `DISCLOSURE.md`.
- Demo video/script described in `docs/demo_script.md`.

## Known gaps

- Public validator/miner endpoints are not yet provisioned; testnet registration is complete and neuron code is ready to run on registered hosts.
- On-chain subnet identity still contains the historical repository URL and requires owner wallet access to update.
- Reference optimizer is intentionally small; stronger miners can plug into the same protocol.