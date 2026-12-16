# Incentive Design and Economics

Track 1 allocates 30% of judging weight to incentive mechanism design. This document specifies how GasGolf pays useful work, limits capture, and converts subnet activity into sustainable demand.

## Participants

| Role | Contribution | Compensation |
| --- | --- | --- |
| Validator | Serves tasks, evaluates candidates, submits weights | Bittensor validator emissions proportional to stake and weight-setting participation |
| Miner | Produces semantically equivalent lower-gas runtime bytecode | Bittensor miner emissions weighted by scored improvements; direct bounty share from paid pools |
| Task poster | Funds a bounty with target bytecode and constraints | Receives public attestation and optimized bytecode |
| Delegators | Stake TAO/GAS to validators | Share of validator emissions |

## Scoring and weight function

For a valid miner submission on a task:

```
score_bps = floor(10000 * (baseline_gas - candidate_gas) / baseline_gas)
weight_i ∝ score_i ^ 1.5
```

Rules:

- Zero score for any semantic mismatch, oversized bytecode, or improvement below `min_gain_bps`.
- `gamma = 1.5` rewards better optimizers superlinearly but preserves a gradient for improving miners.
- Any single miner is capped at 35% of normalized validator weight when at least two positive miners exist. This prevents a temporary optimizer monopoly from making the subnet winner-take-all. With only two positive miners the cap cannot hold for both at once; the current code renormalizes capped shares to 50/50. With three or more, no positive miner exceeds 35%.
- Before weight normalization, identical candidates submitted by multiple hotkeys on the same task are collapsed by `effective_submission_scores`: all copies share one score unit equally. This is the on-chain duplicate-candidate Sybil mitigation used by the validator.
- Weights are normalized to sum to 1 before `subtensor.set_weights`.

## Bounty split

Paid task pools use a top-three split via `bounty_split`:

| Rank | Share |
| --- | ---: |
| 1 | 60% |
| 2 | 25% |
| 3 | 15% |

If fewer than three valid submissions exist, shares are renormalized over available winners. Solutions remain public after the task closes so the buyer retains the optimized artifact and the network accumulates a benchmark corpus.

## Why miners keep improving

1. **Emission gradient:** higher gas savings produce higher weights and emissions.
2. **Bounty gradient:** paid tasks add direct rewards on top of emissions.
3. **Reputation:** attestations are portable proof of optimizer quality across tasks.
4. **Miner diversity:** the 35% cap and power-law curve keep multiple independent optimizers economically live; a single failure does not halt useful output.

## Attack and failure analysis

| Attack | Mitigation |
| --- | --- |
| Submit shorter bytecode with different semantics | EVM differential execution over public + holdout calldata; any mismatch scores zero |
| Overfit to public examples | Holdout seed derived from block hash; first five values are boundary cases |
| Return huge bytecode to game one path | EIP-170 runtime size limit enforced before execution |
| Copy a winner after reveal | Evaluation seed changes per block; attestation binds result to task, candidate, and seed |
| Same optimizer copied by many Sybil hotkeys | `effective_submission_scores` groups by `(task_id, candidate_hash)`; N identical copies split one score unit, so coalition weight falls sharply (see simulation: 86.23% -> 35.90%) |
| One miner dominates all weights | 35% cap after normalization; with two positive miners the cap renormalizes to 50/50 |
| Validator collusion / lazy evaluation | Every result includes deterministic attestation; independent validators can replay and challenge; stake is at risk socially and economically |
| Zero-improvement spam | Strict improvement threshold (`min_gain_bps`); zero-score submissions receive no weight |
| Task spam | Task posters fund bounties; validators choose task sets; paid tasks require prepaid pool |

## Simulation results (2026-12-16)

The reproducible simulation is `scripts/simulate_incentives.py`; machine-readable output is `docs/incentive_simulation.json`.

### Ten-miner distribution and the 35% cap

Scores (bps): `1000, 500, 400, 300, 250, 200, 150, 100, 50, 0`. With `gamma = 1.5`, the top miner's uncapped share is 47.93%, so the cap binds:

| Miner | Score | Uncapped share | Capped weight |
| --- | ---: | ---: | ---: |
| miner01 | 1000 | 47.93% | 35.00% |
| miner02 | 500 | 16.95% | 21.16% |
| miner03 | 400 | 12.13% | 15.14% |
| miner04 | 300 | 7.88% | 9.83% |
| miner05 | 250 | 5.99% | 7.48% |
| miner06 | 200 | 4.29% | 5.35% |
| miner07 | 150 | 2.78% | 3.48% |
| miner08 | 100 | 1.52% | 1.89% |
| miner09 | 50 | 0.54% | 0.67% |
| miner10 | 0 | 0% | 0% |

Sum of capped weights = 1.0; max weight = 0.35.

### Bounty split (60% / 25% / 15%)

A 1,000-unit pool with three valid winners pays 600 / 250 / 150. With two winners, the available 60% and 25% shares renormalize to 705.88 / 294.12. With one winner, that winner receives 1,000.

### Sybil: duplicate candidate submission

Setup: four honest miners score `500, 350, 200, 100`; an attacker copies one 900-bps candidate across five hotkeys.

- Without deduplication, each Sybil hotkey receives 17.25% weight (below the 35% per-hotkey cap) and the attacker coalition controls **86.23%** of validator weight.
- With `effective_submission_scores`, each duplicate receives an effective 180 bps, so each Sybil hotkey receives 7.18% and the coalition falls to **35.90%**. The honest miners recover to 33.24% / 19.47% / 8.41% / 2.97%.

The residual 0.90 percentage-point excess over the 35% single-miner cap occurs because the cap is still applied per hotkey, not per duplicate-candidate cluster. The duplicate rule removes most of the copy-Sybil leverage; it does not make a coalition of distinct submissions disappear.

### Collusion: distinct high-scoring candidates

Three colluders submit distinct candidates scoring `600, 500, 400` against honest miners scoring `300, 200, 100`. After normalization the colluders hold 34.26% / 26.06% / 18.65%, a coalition share of **78.96%**. The 35% per-hotkey cap bounds each identity but not a coalition of distinct submissions. This is a known residual risk of a permissionless, pseudonymous subnet; closing it requires an additional layer such as stake bonds with slashing, validator identity/reputation, or third-party audit challenges. Those layers are specified as future work, not implemented in this testnet prototype.

## Sustainability

GasGolf has two revenue layers:

1. **Protocol bounty fee.** Paid tasks route a small protocol fee (governance-set, initially 2%) to the subnet treasury. Treasury funds security audits, benchmark maintenance, and grants for open-source optimizers.
2. **Enterprise subscriptions.** Teams needing private bytecode analysis can buy evaluation capacity and private task rooms without disclosing bytecode publicly; public tasks remain the default for emission-bearing work.

Costs scale with EVM execution, which is cheap for small runtime bytecode and can be batched. As the task corpus grows, validators reuse the same harness and scoring code.

## Token and emission loop

- Bittensor emissions reward validators and miners for useful weight-setting and optimization.
- Paid bounties add demand-side cash flow independent of emissions.
- Treasury fee revenue is directed to audits, public benchmark expansion, and miner grants, reducing dependence on emission-only incentives over time.
- Long-term success metric: paid bounty volume per active miner, not merely emission yield.