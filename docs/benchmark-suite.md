# Benchmark Suite: 10 Tasks (4 microbenchmarks + 6 Solidity bytecode)

GasGolf ships ten deterministic task files in `tasks/`. Four are hand-assembled microbenchmarks used to test scoring primitives. Six are compiled from representative Solidity contracts in `contracts/` to test the evaluator against real dispatcher, storage, proxy, and revert-string bytecode.

## Reproducing the Solidity tasks

```bash
npm install
node scripts/build_real_tasks.mjs
python scripts/run_local_demo.py --out docs/demo_evaluation.json
python -m pytest -q
```

Baseline settings: `solc 0.8.30`, optimizer disabled, `evmVersion: paris`, runtime bytecode, metadata/CBOR appended disabled. Candidate optimization is performed only on bytecode by `gasgolf/optimizer.py`; it converts `PUSH1 0` to `PUSH0` and relocates Solidity `PUSH2` jump targets after shrinking. The evaluator runs both baseline and candidate on public calldata plus 12 seed-derived holdout vectors under Cancun.

## Real-bytecode tasks (evaluated 2026-12-16)

| Task ID | Source contract | Runtime bytes | Public cases | Baseline gas | Candidate gas | Saved | Score | Semantic check |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `erc20-balanceof-v1` | `contracts/MiniERC20.sol:MiniERC20` | 3,170 | 6 | 14,630 | 14,552 | 0.53% | 53 bps | pass (18 cases) |
| `erc20-transfer-v1` | `contracts/MiniERC20.sol:MiniERC20` | 3,170 | 6 | 55,748 | 55,593 | 0.27% | 27 bps | pass (18 cases) |
| `proxy-delegatecall-v1` | `contracts/UpgradeProxy.sol:UpgradeProxy` | 380 | 6 | 42,927 | 42,819 | 0.25% | 25 bps | pass (18 cases) |
| `vault-preview-deposit-v1` | `contracts/MiniVault.sol:MiniVault` | 1,565 | 6 | 82,398 | 82,300 | 0.11% | 11 bps | pass (18 cases) |
| `router-get-amount-out-v1` | `contracts/MiniRouter.sol:MiniRouter` | 1,286 | 5 | 12,846 | 12,642 | 1.58% | 158 bps | pass (17 cases) |
| `fee-splitter-v1` | `contracts/FeeSplitter.sol:FeeSplitter` | 1,066 | 6 | 11,776 | 11,594 | 1.54% | 154 bps | pass (18 cases) |

`docs/demo_evaluation.json` contains the full candidate bytecode, task hash, candidate hash, eval seed, per-task gas totals, and attestation for every task. The negative control still scores zero.

## What each contract exercises

- `MiniERC20`: `balanceOf`, `decimals`, `totalSupply`, `symbol`, `transfer`, `approve`, `transferFrom`, `allowance`; storage reads/writes, events, and `require` revert strings.
- `UpgradeProxy`: EIP-1967 implementation/admin slots, receive, fallback `delegatecall`, and proxy dispatch.
- `MiniVault`: simplified ERC-4626-style `previewDeposit`, `previewWithdraw`, `deposit`, share accounting, and revert paths.
- `MiniRouter`: constant-product `getAmountOut`, `quote`, fee arithmetic, and invalid-reserve revert paths.
- `FeeSplitter`: 60/25/15 bounty split arithmetic and 3,500 bps weight-cap calculation used by the incentive design.

## Notes and limits

- These are small representative contracts for benchmark coverage, not audited production deployments.
- The reference optimizer is deliberately simple; on real Solidity bytecode its gains are small (11-158 bps) because most dispatcher-level redundancy is already handled by the compiler. Stronger miners can replace it without changing the protocol.
- Gas is deterministic EVM execution gas for the listed hardfork and calldata, not a mainnet transaction trace.
- `min_gain_bps` is set to 1 for the Solidity tasks so a verified positive improvement is not discarded when a particular holdout mix lands near the 10 bps default. Semantic equivalence remains a hard gate.