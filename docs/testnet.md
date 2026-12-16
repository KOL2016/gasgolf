# Bittensor Testnet Evidence

## Registration

- **Network:** Bittensor testnet (`wss://test.finney.opentensor.ai:443`)
- **NetUID:** `720`
- **Project:** GasGolf — verifiable EVM gas-optimization bounty subnet
- **Wallet address recorded in prior HackQuest form:** `0xd269F605F38784B76B747d0905033ad18b4C6DE5`

## On-chain identity query

A read-only Substrate RPC query was executed on 2026-12-16 against the testnet storage map `SubtensorModule.SubnetIdentitiesV3`. It returned one identity record for NetUID 720:

```
GasGolf
https://github.com/AceVikings/gasgolf
noreply@example.com
https://github.com/AceVikings/gasgolf
gasgolf
Verifiable EVM gas-optimization bounty subnet
https://github.com/AceVikings/gasgolf
Bittensor Global Hackathon 2026 testnet entry
```

The on-chain identity still carries the previous repository URL. The canonical repository after migration is `https://github.com/KOL2016/gasgolf`. Updating the on-chain URL requires the subnet owner wallet, which was not available in the build environment.

## SDK query script

`scripts/query_testnet.py` performs a read-only check with Bittensor 10.5:

```bash
python scripts/query_testnet.py --network test --netuid 720
```

Expected fields: `netuid=720`, `exists=true`, current block, `n`, `uids`, `hotkeys`, and `axons`.

## Local deployment status

- Testnet subnet registration: **completed prior to repo migration**.
- Reference validator/miner neurons: **implemented and syntax-checked locally**; live public endpoints require host provisioning and registered hotkeys.
- Evaluator and local demo: **completed and reproducible** without wallet keys.