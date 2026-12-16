# Demo Script (90 seconds)

1. **Problem (0:00–0:15).** Show `tasks/square.json`: 16 test cases, baseline gas 1,344. Say: "Every bytecode optimizer claims savings; GasGolf makes the claim verifiable."
2. **Run evaluator (0:15–0:35).** Run `python scripts/run_local_demo.py`. Point to the table: four tasks earn positive scores; the negative control earns zero because its return value does not match.
3. **Show attestation (0:35–0:50).** Open `docs/demo_evaluation.json` and show one deterministic attestation plus `task_hash`, `candidate_hash`, and `eval_seed`.
4. **Incentive loop (0:50–1:10).** Show `gasgolf/scoring.py` and `docs/economics.md`: power-law weights, 35% cap, 60/25/15 bounty split. Explain: "Better optimization earns more, but no single miner can capture the subnet."
5. **Bittensor integration (1:10–1:25).** Show `gasgolf/protocol.py` and `gasgolf/neurons/validator.py`, and note testnet NetUID 720 from `docs/testnet.md`.
6. **Close (1:25–1:30).** "GasGolf is a verifiable marketplace for EVM gas savings, native to Bittensor. Upload bytecode, reward miners, verify every result."

## Commands to keep open

```bash
python scripts/run_local_demo.py
python -m pytest -q
python -m gasgolf.cli evaluate --task tasks/square.json --optimize --seed 0xabababababababababababababababababababababababababababababababab
```