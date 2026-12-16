#!/usr/bin/env node
// Deterministic EthereumJS EVM execution harness for GasGolf.
// Input: {"cases":[{"code":"0x..","data":"0x..","hardfork":"cancun","gas_limit":"3000000"}]}
// Output: {"ok":true,"results":[{"gas":"..","return_value":"0x..","exception":null,"logs":[],"refund":"0"}]}

import { createEVM } from '@ethereumjs/evm'
import { Common, Hardfork, Mainnet } from '@ethereumjs/common'
import { SimpleStateManager } from '@ethereumjs/statemanager'
import { Account, Address, bytesToHex, hexToBytes } from '@ethereumjs/util'

const FORKS = {
  shanghai: Hardfork.Shanghai,
  cancun: Hardfork.Cancun,
  prague: Hardfork.Prague,
}

function normalizeHex(value) {
  if (typeof value !== 'string') throw new Error('hex value must be a string')
  return value.startsWith('0x') || value.startsWith('0X') ? value : `0x${value}`
}

function serializeLogs(logs) {
  if (!Array.isArray(logs)) return []
  return logs.map((log) => {
    const normalized = log.map((part) => {
      if (Array.isArray(part)) return part.map((item) => bytesToHex(item))
      return bytesToHex(part)
    })
    return normalized
  })
}

async function runCase(item) {
  const forkName = String(item.hardfork || 'cancun').toLowerCase()
  const hardfork = FORKS[forkName]
  if (!hardfork) throw new Error(`unsupported hardfork: ${forkName}`)
  const common = new Common({ chain: Mainnet, hardfork })
  const stateManager = new SimpleStateManager({ common })
  // runCode defaults to the zero address as the execution context. Pre-create
  // that account so SSTORE/SLOAD work on contracts that use persistent storage.
  await stateManager.putAccount(new Address(new Uint8Array(20)), new Account())
  const evm = await createEVM({ common, stateManager })
  const gasLimit = BigInt(item.gas_limit ?? '3000000')
  const result = await evm.runCode({
    code: hexToBytes(normalizeHex(item.code)),
    data: hexToBytes(normalizeHex(item.data || '0x')),
    gasLimit,
  })
  const exception = result.exceptionError
    ? result.exceptionError.error || result.exceptionError.message || String(result.exceptionError)
    : null
  return {
    gas: result.executionGasUsed.toString(),
    return_value: bytesToHex(result.returnValue ?? new Uint8Array()),
    exception,
    logs: serializeLogs(result.logs),
    refund: result.gasRefund ? result.gasRefund.toString() : '0',
  }
}

async function main() {
  let raw = ''
  for await (const chunk of process.stdin) raw += chunk
  if (!raw.trim()) throw new Error('empty stdin: expected JSON payload')
  const payload = JSON.parse(raw)
  const cases = Array.isArray(payload.cases) ? payload.cases : []
  const results = []
  for (const item of cases) {
    results.push(await runCase(item))
  }
  process.stdout.write(JSON.stringify({ ok: true, results }) + '\n')
}

main().catch((error) => {
  process.stdout.write(
    JSON.stringify({ ok: false, error: error instanceof Error ? error.message : String(error) }) + '\n'
  )
  process.exitCode = 1
})