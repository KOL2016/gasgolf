# GasGolf

**Verifiable EVM gas-optimization bounty subnet for Bittensor.**

GasGolf turns EIP-170 runtime bytecode optimization into a competitive, falsifiable market. Validators publish real optimization tasks, miners submit smaller/faster equivalent bytecode, and an EVM-backed evaluator reproduces every claim on public inputs plus unpredictable holdout calldata.

- **Track:** 2026 Bittensor Global Hackathon — Track 1 (Build a Subnet)
- **Testnet NetUID:** `720` on Bittensor testnet (`test.finney.opentensor.ai`)
- **Canonical repository:** https://github.com/KOL2016/gasgolf
- **HackQuest project:** https://www.hackquest.io/zh-cn/projects/GasGolf-qYx0xw
- **Demo video (60s):** [docs/demo_video.mp4](docs/demo_video.mp4)
- **Reference code:** Python 3.11+ orchestrator and Bittensor 10.5 neurons; Node.js + `@ethereumjs/evm` execution harness.

> **Disclosure:** GasGolf is an existing hackathon entry migrated from the previous repository path. See [DISCLOSURE.md](DISCLOSURE.md) for prior work, testnet registration, and what was rebuilt for this repository.

## Why GasGolf

EVM gas is a recurring tax on every Ethereum rollup, L2, and dApp. Manual reviews and one-off optimizer tools produce unverifiable claims: a candidate may look shorter while changing arithmetic, revert behavior, logs, or edge-case semantics.

GasGolf makes the work measurable:

1. A validator defines a task: baseline runtime bytecode, interface contract, public calldata, fuzz-vector count, hardfork, and minimum gain.
2. Miners return candidate runtime bytecode.
3. The validator executes baseline and candidate in the same EVM on public and block-derived holdout calldata.
4. A submission earns non-zero score only if its return data, revert status, and logs match the baseline on every case and aggregate gas strictly improves.
5. The final result is committed as a deterministic attestation.

## Architecture

```
task JSON ──► validator axon ──► miner dendrite (solve)
                    │                    │
                    │◄── candidate bytecode
                    ▼
          EVM differential evaluator
      public calldata + seed-derived fuzz
                    │
                    ▼
     semantic gate ──► gas score (bps) ──► normalized weights ──► subtensor.set_weights
```

| Component | Path | Responsibility |
| --- | --- | --- |
| Task registry | `tasks/*.json` | Baseline contracts, public cases, limits |
| Holdout fuzzing | `gasgolf/fuzz.py` | Seed derivation from block hash and deterministic edge-first calldata |
| EVM harness | `benchmark/evm_harness.mjs` | Executes batches on EthereumJS EVM (Shanghai/Cancun/Prague) |
| Evaluator | `gasgolf/evaluator.py` | Differential semantic check, gas scoring, EIP-170 check, attestation |
| Reference miner | `gasgolf/optimizer.py` | Auditable peephole optimizer |
| Weight engine | `gasgolf/scoring.py` | Power-law normalization, 35% single-miner cap, 60/25/15 bounty split |
| Protocol | `gasgolf/protocol.py` | `GasGolfSynapse` request/response schema |
| Validator neuron | `gasgolf/neurons/validator.py` | Axon server, miner query loop, weight submission |
| Miner neuron | `gasgolf/neurons/miner.py` | Axon server implementing the solve protocol |

More detail: [docs/architecture.md](docs/architecture.md).

## Local verification

Prerequisites: Python 3.11+, Node.js 20+.

```bash
python -m pip install -r requirements.txt
npm install
python scripts/run_local_demo.py
python -m pytest -q
```

`scripts/run_local_demo.py` executes the full evaluate → score → attestation path without a wallet or network connection. Verified output on 2026-12-16 (seed `0xab...ab`):

| Task | Baseline gas | Candidate gas | Saved | Score (bps) | Status |
| --- | ---: | ---: | ---: | ---: | --- |
| `add-zero-v1` | 432 | 288 | 33.33% | 3333 | ok |
| `double-v1` | 464 | 384 | 17.24% | 1724 | ok |
| `dup-pop-v1` | 416 | 288 | 30.76% | 3076 | ok |
| `square-v1` | 1344 | 416 | 69.04% | 6904 | ok |
| negative control | 432 | 288 | — | 0 | semantic mismatch |

The negative control returns a constant instead of the input value. It uses less gas but receives **zero**, demonstrating that semantic equivalence gates the reward. Full machine-readable evidence is in [docs/demo_evaluation.json](docs/demo_evaluation.json).

Single-task CLI:

```bash
python -m gasgolf.cli evaluate --task tasks/square.json --optimize --seed 0xabababababababababababababababababababababababababababababababab
python -m gasgolf.neurons.miner --local-task tasks/add_zero.json
```

## Bittensor testnet

GasGolf is registered on the Bittensor testnet at **NetUID 720**. A read-only chain query on 2026-12-16 returned the subnet identity containing `GasGolf`, `https://github.com/AceVikings/gasgolf`, and `Bittensor Global Hackathon 2026 testnet entry`. The canonical source moved to this repository; on-chain identity refresh requires the owner wallet. Evidence and reproduction commands: [docs/testnet.md](docs/testnet.md).

Neuron startup on a registered host:

```bash
# miner (hotkey must already be registered on netuid 720)
gasgolf-miner --network test --netuid 720 --wallet <wallet> --hotkey <hotkey> --port 8092

# validator
gasgolf-validator --network test --netuid 720 --wallet <wallet> --hotkey <hotkey> --port 8091 --once
```

`--once` runs a single query/evaluate/weight round; omit it for hourly rounds. See [docs/deployment.md](docs/deployment.md).

## Economics and incentive design

- **Miner weights:** score is gas saved in basis points; weights follow `score^1.5` with a 35% per-miner cap so the subnet does not collapse into winner-take-all.
- **Bounty split:** top three valid submissions split a task pool 60% / 25% / 15% (`bounty_split`).
- **Validator role:** validators are paid by Bittensor staking/emission mechanics for honest evaluation and weight setting; attestations make evaluation replayable.
- **Demand side:** rollups, bridges, and dApps post bytecode optimization bounties; GasGolf routes paid work to miners and anchors scoring on-chain.

Full design, attack analysis, and sustainability model: [docs/economics.md](docs/economics.md).

## Go-to-market

The first market is teams already paying for audit and performance work on EVM bytecode: L2 sequencers, rollup teams, high-gas dApps, and MEV infrastructure. The wedge is a free verifiable audit report followed by paid bounty pools. Details: [docs/gtm.md](docs/gtm.md).

## Judging map

Track 1 weights: Market relevance & commercial potential 15%; Incentive mechanism 30%; Bittensor fit 10%; Technical execution 25%; Scalability & economic sustainability 10%; GTM 10%. The point-by-point evidence map is in [docs/judge-rubric.md](docs/judge-rubric.md).

## Repository layout

```
gasgolf/
├── README.md
├── DISCLOSURE.md
├── LICENSE
├── pyproject.toml / requirements*.txt / package.json
├── gasgolf/
│   ├── tasks.py / fuzz.py / evm_harness.py
│   ├── evaluator.py / optimizer.py / scoring.py / protocol.py / cli.py
│   └── neurons/validator.py, miner.py
├── benchmark/evm_harness.mjs, smoke_input.json
├── tasks/*.json
├── scripts/run_local_demo.py, query_testnet.py
├── tests/
├── docs/
└── .github/workflows/ci.yml
```

## Status and limitations

- Reference evaluator, optimizer, scoring, protocol, and CLI are implemented and covered by 18 passing tests.
- Testnet NetUID 720 is registered; public validator/miner endpoints and on-chain metadata update depend on wallet and host provisioning.
- The reference miner is intentionally a small peephole optimizer. The protocol accepts stronger search/SMT/LLM miners as long as the candidate passes differential execution.
- Gas measurements are deterministic EVM execution costs for the stated hardfork and calldata, not live mainnet transaction traces.

## License

MIT — see [LICENSE](LICENSE).
