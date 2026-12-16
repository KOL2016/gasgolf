# Deployment Guide

## Requirements

- Python 3.11+
- Node.js 20+
- A registered Bittensor wallet/hotkey on the target subnet
- Outbound HTTPS and WebSocket access to the Bittensor testnet RPC

## Local evaluator setup

```bash
python -m pip install -r requirements-dev.txt
npm install
python -m pytest -q
python scripts/run_local_demo.py
```

## Wallet preparation

The reference neurons use Bittensor 10.5 wallet conventions:

```bash
btcli wallet create --wallet.name <wallet> --wallet.hotkey <hotkey>
btcli subnet register --network test --netuid 720 --wallet.name <wallet> --wallet.hotkey <hotkey>
```

Do not commit wallet files or mnemonics to the repository.

## Run a miner

```bash
gasgolf-miner --network test --netuid 720 --wallet <wallet> --hotkey <hotkey> --port 8092
```

The miner registers its Axon with the metagraph via `serve_axon`. It only accepts requests from hotkeys registered on the subnet. Offline check without wallet:

```bash
gasgolf-miner --local-task tasks/square.json
```

## Run a validator

```bash
gasgolf-validator --network test --netuid 720 --wallet <wallet> --hotkey <hotkey> --port 8091 --once
```

Omit `--once` to run hourly rounds. Each round queries peer axons for every task, evaluates candidates, computes normalized weights, and calls `subtensor.set_weights`.

## Operational notes

- Validate firewall/NAT so other metagraph neurons can reach the Axon port.
- Keep `tasks/*.json` identical across validators for reproducible scoring.
- Store `docs/demo_evaluation.json` attestations or emit them to an indexer for audit.
- Rotate RPC endpoints if the public testnet endpoint is degraded.