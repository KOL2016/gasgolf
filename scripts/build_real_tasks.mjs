#!/usr/bin/env node
/**
 * Compile the representative contracts in contracts/ with solc 0.8.30 and write
 * deterministic GasGolf benchmark task JSON files into tasks/.
 *
 * Baseline bytecode is compiled with optimizer disabled on the Paris EVM target
 * so that safe PUSH1 0 -> PUSH0 improvements are measurable on Cancun. This is
 * a reproducible benchmark builder, not a claim that the contracts are audited
 * production deployments.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { bytesToHex, utf8ToBytes } from "@ethereumjs/util";
import { keccak_256 } from "@noble/hashes/sha3.js";

const require = createRequire(import.meta.url);
const solc = require("solc");

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const contractsDir = path.join(root, "contracts");
const tasksDir = path.join(root, "tasks");

function readSources() {
  const sources = {};
  for (const file of fs.readdirSync(contractsDir).filter((f) => f.endsWith(".sol")).sort()) {
    sources[file] = { content: fs.readFileSync(path.join(contractsDir, file), "utf8") };
  }
  return sources;
}

function compile() {
  const input = {
    language: "Solidity",
    sources: readSources(),
    settings: {
      optimizer: { enabled: false, runs: 200 },
      evmVersion: "paris",
      metadata: { appendCBOR: false, bytecodeHash: "none" },
      outputSelection: { "*": { "*": ["abi", "evm.deployedBytecode.object"] } },
    },
  };
  const output = JSON.parse(solc.compile(JSON.stringify(input)));
  const errors = (output.errors || []).filter((e) => e.severity === "error");
  if (errors.length) {
    throw new Error(errors.map((e) => e.formattedMessage).join("\n"));
  }
  return output.contracts;
}

const WORD = 64n;
function pad32(hex) {
  return hex.replace(/^0x/, "").toLowerCase().padStart(64, "0");
}
function encodeArg(value) {
  if (typeof value === "string" && value.startsWith("0x")) {
    if (value.length !== 42) throw new Error(`expected 20-byte address, got ${value}`);
    return pad32(value.slice(2));
  }
  return BigInt(value).toString(16).padStart(64, "0");
}
function encodeCall(signature, args = []) {
  const selector = bytesToHex(keccak_256(utf8ToBytes(signature))).slice(0, 10);
  return selector + args.map(encodeArg).join("");
}

const ADDR = {
  zero: "0x0000000000000000000000000000000000000000",
  one: "0x0000000000000000000000000000000000000001",
  two: "0x0000000000000000000000000000000000000002",
  dead: "0x000000000000000000000000000000000000dEaD",
};

const specs = [
  {
    file: "erc20_balanceof.json",
    task_id: "erc20-balanceof-v1",
    title: "MiniERC20 balanceOf and metadata calls",
    description:
      "Representative ERC-20 runtime compiled from MiniERC20.sol. Public calls cover balanceOf(address), decimals(), totalSupply(), and symbol().",
    contract: "MiniERC20.sol:MiniERC20",
    calldata: [
      encodeCall("balanceOf(address)", [ADDR.zero]),
      encodeCall("balanceOf(address)", [ADDR.one]),
      encodeCall("balanceOf(address)", [ADDR.dead]),
      encodeCall("decimals()"),
      encodeCall("totalSupply()"),
      encodeCall("symbol()"),
    ],
  },
  {
    file: "erc20_transfer.json",
    task_id: "erc20-transfer-v1",
    title: "MiniERC20 transfer, approve, and transferFrom",
    description:
      "Representative ERC-20 runtime compiled from MiniERC20.sol. Covers zero-value transfer success, balance-check revert paths, approve, and transferFrom.",
    contract: "MiniERC20.sol:MiniERC20",
    calldata: [
      encodeCall("transfer(address,uint256)", [ADDR.one, 0]),
      encodeCall("transfer(address,uint256)", [ADDR.one, 1]),
      encodeCall("transfer(address,uint256)", [ADDR.dead, 1000000]),
      encodeCall("approve(address,uint256)", [ADDR.two, 500]),
      encodeCall("transferFrom(address,address,uint256)", [ADDR.one, ADDR.two, 0]),
      encodeCall("allowance(address,address)", [ADDR.one, ADDR.two]),
    ],
  },
  {
    file: "proxy_delegatecall.json",
    task_id: "proxy-delegatecall-v1",
    title: "EIP-1967-style proxy dispatcher",
    description:
      "Representative upgradeable proxy runtime compiled from UpgradeProxy.sol. Covers implementation(), admin(), fallback delegatecall dispatch, and a proxy-target call.",
    contract: "UpgradeProxy.sol:UpgradeProxy",
    calldata: [
      encodeCall("implementation()"),
      encodeCall("admin()"),
      "0xdeadbeef",
      "0xdeadbeef" + "00".repeat(32),
      "0xa9059cbb" + encodeArg(ADDR.one) + encodeArg(1),
      "0x06fdde03",
    ],
  },
  {
    file: "vault_preview_deposit.json",
    task_id: "vault-preview-deposit-v1",
    title: "MiniVault previewDeposit, previewWithdraw, and deposit",
    description:
      "Simplified ERC-4626-style vault runtime compiled from MiniVault.sol. Covers empty-vault share math and deposit revert/success paths.",
    contract: "MiniVault.sol:MiniVault",
    calldata: [
      encodeCall("previewDeposit(uint256)", [1]),
      encodeCall("previewDeposit(uint256)", [1000000000000000000n]),
      encodeCall("previewWithdraw(uint256)", [1]),
      encodeCall("previewWithdraw(uint256)", [1000]),
      encodeCall("deposit(uint256)", [0]),
      encodeCall("deposit(uint256)", [1000000]),
    ],
  },
  {
    file: "router_get_amount_out.json",
    task_id: "router-get-amount-out-v1",
    title: "MiniRouter constant-product getAmountOut and quote",
    description:
      "Constant-product AMM quote runtime compiled from MiniRouter.sol. Covers getAmountOut fee math, zero-reserve reverts, and multi-asset quote().",
    contract: "MiniRouter.sol:MiniRouter",
    calldata: [
      encodeCall("getAmountOut(uint256,uint256,uint256)", [1000, 1000000, 2000000]),
      encodeCall("getAmountOut(uint256,uint256,uint256)", [1000000000000n, 5000000000n, 8000000000n]),
      encodeCall("getAmountOut(uint256,uint256,uint256)", [0, 1000, 2000]),
      encodeCall("quote(address,address,uint256)", [ADDR.one, ADDR.two, 250000]),
      encodeCall("quote(address,address,uint256)", [ADDR.dead, ADDR.zero, 1]),
    ],
  },
  {
    file: "fee_splitter.json",
    task_id: "fee-splitter-v1",
    title: "GasGolf 60/25/15 bounty split and 35% weight cap math",
    description:
      "Bounty split and single-miner weight-cap arithmetic compiled from FeeSplitter.sol. Mirrors GasGolf's 60/25/15 split and 3500 bps cap defaults.",
    contract: "FeeSplitter.sol:FeeSplitter",
    calldata: [
      encodeCall("split(uint256)", [0]),
      encodeCall("split(uint256)", [1]),
      encodeCall("split(uint256)", [1000]),
      encodeCall("applyCap(uint256,uint256,uint256)", [100, 1000, 3500]),
      encodeCall("applyCap(uint256,uint256,uint256)", [500, 1000, 3500]),
      encodeCall("applyCap(uint256,uint256,uint256)", [1, 0, 3500]),
    ],
  },
];

const contracts = compile();
for (const spec of specs) {
  const [sourceName, contractName] = spec.contract.split(":");
  const compiled = contracts[sourceName]?.[contractName];
  if (!compiled) throw new Error(`missing compiled contract ${spec.contract}`);
  const bytecode = compiled.evm.deployedBytecode.object;
  if (!bytecode) throw new Error(`empty deployed bytecode for ${spec.contract}`);
  const task = {
    task_id: spec.task_id,
    title: spec.title,
    description: spec.description,
    baseline_bytecode: `0x${bytecode.toLowerCase()}`,
    public_calldata: spec.calldata.map((c) => (c.startsWith("0x") ? c : `0x${c}`)),
    hardfork: "cancun",
    gas_limit: 3000000,
    fuzz_vectors: 12,
    min_gain_bps: 1,
    max_bytecode_bytes: 24576,
    publisher: "GasGolf reference suite",
    license: "MIT",
    source_contract: spec.contract,
    compiler: "solc 0.8.30",
    baseline_settings: "optimizer=false, evmVersion=paris, runtime bytecode",
  };
  const target = path.join(tasksDir, spec.file);
  fs.writeFileSync(target, JSON.stringify(task, null, 2) + "\n", "utf8");
  console.log(`wrote ${spec.file}: ${bytecode.length / 2} bytes runtime, ${spec.calldata.length} public cases`);
}