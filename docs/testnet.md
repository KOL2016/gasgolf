# Bittensor Testnet Evidence

## Current deployment — NetUID 758

- **Network:** Bittensor testnet (`wss://test.finney.opentensor.ai:443`)
- **NetUID:** `758`
- **Project:** GasGolf — verifiable EVM gas-optimization bounty subnet
- **Subnet owner coldkey:** `5GQnJnfXDWuQ9HWTLBg1Qz96oFtWUXNKFHZbqCTzs8Jhve8E`
- **Validator hotkey (UID 0):** `5Dr58ThsXJToLewfKA2bddvxLfT4em3DnppUQwx39a2qehQG`
- **Miner hotkey (UID 1):** `5CX6HJuQN52bprobE2wYzYqwhsG8A168LbY1FJMnW6AAvn2G`
- **Miner hotkey (UID 2):** `5Gy55yVnzTajyKpB2BW74vaR7jxhg87WDmyS94PerWH95gS7`
- **Public Axon endpoints:** `9.136.236.200:8093` (UID 1), `9.136.236.200:8092` (UID 2)
- **HackQuest EVM wallet address:** `0xd269F605F38784B76B747d0905033ad18b4C6DE5`

### On-chain identity (SubnetIdentitiesV3[758])

Queried on 2026-12-23:

```
subnet_name:      KOL2016
github_repo:      https://github.com/KOL2016/gasgolf
subnet_contact:   lklbar100861@gmail.com
subnet_url:       https://github.com/KOL2016/gasgolf
discord:          gasgolf
description:      GasGolf — verifiable EVM gas-optimization subnet (KOL2016)
additional:       gasgolf
```

### Live loop evidence

On 2026-12-22/23, the validator (UID 0) queried the two miner Axons, evaluated their bytecode candidates, computed weights, and submitted a commit-reveal weight update. Commit blocks were 8717624 and 8717625.

Raw storage queries at block 8717938 returned:

- `SubnetworkN[758] = 3`
- `Tempo[758] = 360`
- `Burn[758] = 509,784,012 RAO` (~0.5098 TAO at query time)
- `SubnetOwner[758] = 5GQnJnfXDWuQ9HWTLBg1Qz96oFtWUXNKFHZbqCTzs8Jhve8E`
- `Keys[758, 0..2]` = validator, miner1, miner2 hotkeys listed above
- `LastUpdate[758] = [8717625, 8717436, 8717439]`
- `Weights[758, 0] = [(1, 65535), (2, 65535)]`
- `Weights[758, 1] = []`, `Weights[758, 2] = []`
- Coldkey free balance: `1.094253454 TAO`

All current submission evidence uses NetUID 758. The weights are currently equal 50/50 for UID 1 and UID 2; committing differentiated per-task weights is the next technical step.

## Historical record — NetUID 720

NetUID 720 was the prior testnet registration recorded in the original HackQuest form. Its subnet owner coldkey was not available in the build environment, so its on-chain identity and validation loop could not be updated. A read-only query on 2026-12-16 showed `SubnetworkN = 6`, `Tempo = 360`, six registered hotkeys with no advertised public Axon endpoints, and an identity pointing to the legacy repository `https://github.com/AceVikings/gasgolf`. NetUID 720 is retained here only as prior-work history and is not used for the current submission.

## Read-only verification

`scripts/query_testnet.py` performs a read-only check with Bittensor 10.5:

```bash
python scripts/query_testnet.py --network test --netuid 758
```

Expected fields: `netuid=758`, `exists=true`, current block, `n`, `uids`, `hotkeys`, and `axons`.

For direct storage verification (useful when the installed Bittensor SDK hits SCALE type errors on the current runtime):

```python
import bittensor as bt
st = bt.Subtensor(network="test")
sub = st.substrate
for storage, params in [
    ("SubnetworkN", [758]),
    ("Tempo", [758]),
    ("SubnetOwner", [758]),
    ("Keys", [758, 0]),
    ("Keys", [758, 1]),
    ("Keys", [758, 2]),
    ("Weights", [758, 0]),
    ("LastUpdate", [758]),
    ("SubnetIdentitiesV3", [758]),
]:
    print(storage, params, sub.query(module="SubtensorModule", storage_function=storage, params=params))
```

## Local deployment status

- Testnet subnet registration: **completed** at NetUID 758.
- On-chain identity: **completed** for NetUID 758.
- Reference validator/miner neurons: **implemented** and **live-tested** on the public testnet with public Axon endpoints.
- Evaluator and local demo: **completed and reproducible** without wallet keys.