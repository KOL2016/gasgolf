# Architecture

## Protocol flow

1. **Task publication.** A validator loads deterministic task files from `tasks/`. Each task contains a baseline runtime bytecode program, public calldata vectors, a fuzz-vector count, hardfork (`cancun` by default), gas limit, and minimum improvement threshold in basis points.
2. **Miner request.** The validator opens a directory of registered peer axons from `metagraph()`, then sends `GasGolfSynapse(task_id, mode="solve", task_json, eval_seed)` over Dendrite to each peer for every active task.
3. **Miner response.** A miner parses the task, checks `task_id`, runs its optimizer, and fills `candidate_bytecode`. The protocol is optimizer-agnostic.
4. **Differential evaluation.** The validator executes baseline and candidate bytecode case-by-case in the same EthereumJS EVM instance/harness. A case matches only when `return_value`, `exception`, and `logs` are identical.
5. **Score.** If every public and holdout case matches and the candidate is within `max_bytecode_bytes`, gas savings in basis points become the miner score. Below `min_gain_bps` the score is zero.
6. **Attestation.** The evaluator hashes task hash, candidate hash, eval seed, hardfork, case counts, gas totals, score, and semantic result into a SHA-256 attestation.
7. **Weights.** Per-miner scores are aggregated across tasks, normalized with `score^gamma` (`gamma=1.5`), capped at 35% per miner, and submitted with `subtensor.set_weights`.

## Anti-overfitting holdout

Public calldata catches interface mistakes. The holdout vector is derived from `derive_eval_seed(task_id, block_hash)` and `derive_calldata(eval_seed, count)`. The first five values are fixed boundary cases: `0`, `1`, `2`, `2^255`, `2^256 - 1`; remaining values are SHA-256 outputs keyed by the evaluation seed. Because the seed binds a task to a future block hash, a miner cannot precompute answers against a fixed hidden corpus.

## Semantic gate

The evaluator compares a canonical semantic signature:

```json
{"exception": null, "logs": [], "return_value": "0x..."}
```

Return data alone is insufficient: a submission that changes revert behavior or emits different logs is rejected even if it saves gas. Bytecode exceeding EIP-170's 24,576-byte runtime limit is rejected.

## Reference optimizer

`gasgolf/optimizer.py` is a bounded fixed-point peephole engine:

- removes `DUP1 POP`;
- folds identity operations `PUSH1 0 ADD/SUB/OR/XOR`;
- rewrites `2 * calldata[0]` multiplication and exponentiation into `DUP1 ADD` / `DUP1 MUL`;
- replaces `PUSH1 0` with Shanghai+ `PUSH0`.

It is auditable and deterministic. The scoring protocol does not require miners to use it.

## Neuron interfaces

- **`GasGolfSynapse`** inherits `bt.Synapse` when Bittensor is installed. Fields cover `task_id`, `mode` (`solve`, `challenge`, `evaluate`), `task_json`, `candidate_bytecode`, `eval_seed`, and evaluation output.
- **Validator axon** serves `challenge` and `evaluate` modes and blacklists unregistered requesters.
- **Miner axon** serves `solve` mode and blacklists unregistered requesters.

The code pins `bittensor==10.5.0` because version 11.x removed the classic `Axon`/`Dendrite`/`Synapse` APIs used here.

## Failure handling

- Malformed candidate hex or oversized bytecode: invalid, score 0.
- Semantic mismatch on any case: invalid, score 0.
- Gas savings below task threshold: score 0.
- Unresponsive miner: skipped for that round.
- No valid submissions: validator skips `set_weights` instead of submitting an empty vector.