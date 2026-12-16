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
- Any single miner is capped at 35% of normalized validator weight when at least two positive miners exist. This prevents a temporary optimizer monopoly from making the subnet winner-take-all.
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
| One miner dominates all weights | 35% cap after normalization when multiple positive miners exist |
| Validator collusion / lazy evaluation | Every result includes deterministic attestation; independent validators can replay and challenge; stake is at risk socially and economically |
| Zero-improvement spam | Strict improvement threshold (`min_gain_bps`); zero-score submissions receive no weight |
| Task spam | Task posters fund bounties; validators choose task sets; paid tasks require prepaid pool |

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