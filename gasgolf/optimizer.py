"""Reference miner optimizer: deterministic EVM peephole optimization.

This is intentionally a small, auditable baseline miner. The scoring protocol
is optimizer-agnostic: stronger miners can replace ``optimize_bytecode`` with
SMT/LLM/search pipelines as long as the resulting runtime bytecode preserves
observable behavior on validator holdout tests.
"""

from __future__ import annotations

from dataclasses import dataclass

# Opcodes used by the reference peephole engine.
STOP = 0x00
ADD = 0x01
MUL = 0x02
SUB = 0x03
EXP = 0x0A
OR = 0x17
XOR = 0x18
CALLDATALOAD = 0x35
POP = 0x50
PUSH0 = 0x5F
PUSH1 = 0x60
DUP1 = 0x80
RETURN = 0xF3


@dataclass(frozen=True)
class Op:
    opcode: int
    data: bytes = b""

    def byte_length(self) -> int:
        return 1 + len(self.data)


def _push_width(opcode: int) -> int:
    if 0x60 <= opcode <= 0x7F:
        return opcode - 0x5F
    return 0


def disassemble(bytecode: bytes) -> list[Op]:
    ops: list[Op] = []
    i = 0
    while i < len(bytecode):
        opcode = bytecode[i]
        i += 1
        width = _push_width(opcode)
        if width:
            if i + width > len(bytecode):
                raise ValueError("truncated PUSH instruction in bytecode")
            ops.append(Op(opcode, bytecode[i : i + width]))
            i += width
        else:
            ops.append(Op(opcode))
    return ops


def assemble(ops: list[Op]) -> bytes:
    return b"".join(bytes([op.opcode]) + op.data for op in ops)


def is_push1_zero(op: Op) -> bool:
    return op.opcode == PUSH1 and op.data == b"\x00"


def _replace_once(ops: list[Op]) -> tuple[list[Op], bool]:
    n = len(ops)
    for i in range(n):
        # DUP1 POP is a no-op pair.
        if i + 1 < n and ops[i].opcode == DUP1 and ops[i + 1].opcode == POP:
            return ops[:i] + ops[i + 2 :], True

        # PUSH1 0 ADD/SUB/OR/XOR are identity operations on the left value.
        if i + 1 < n and is_push1_zero(ops[i]) and ops[i + 1].opcode in {ADD, SUB, OR, XOR}:
            return ops[:i] + ops[i + 2 :], True

        # PUSH1 2; PUSH1 0; CALLDATALOAD; MUL(x) -> x; DUP1; ADD (2*x).
        if i + 3 < n and ops[i].opcode == PUSH1 and ops[i].data == b"\x02" and is_push1_zero(ops[i + 1]):
            if ops[i + 2].opcode == CALLDATALOAD and ops[i + 3].opcode == MUL:
                replacement = [Op(PUSH1, b"\x00"), Op(CALLDATALOAD), Op(DUP1), Op(ADD)]
                return ops[:i] + replacement + ops[i + 4 :], True

        # PUSH1 2; PUSH1 0; CALLDATALOAD; EXP(x^2) -> x; DUP1; MUL.
        if i + 3 < n and ops[i].opcode == PUSH1 and ops[i].data == b"\x02" and is_push1_zero(ops[i + 1]):
            if ops[i + 2].opcode == CALLDATALOAD and ops[i + 3].opcode == EXP:
                replacement = [Op(PUSH1, b"\x00"), Op(CALLDATALOAD), Op(DUP1), Op(MUL)]
                return ops[:i] + replacement + ops[i + 4 :], True

        # Shanghai+ PUSH0 is one byte and 2 gas instead of 3-byte/3-gas PUSH1 0.
        if is_push1_zero(ops[i]):
            return ops[:i] + [Op(PUSH0)] + ops[i + 1 :], True
    return ops, False


def optimize_bytecode(bytecode: str) -> str:
    raw = bytecode[2:] if bytecode.lower().startswith("0x") else bytecode
    ops = disassemble(bytes.fromhex(raw))
    changed = True
    # Bound iterations to prevent pathological inputs from spinning.
    for _ in range(1000):
        ops, changed = _replace_once(ops)
        if not changed:
            break
    return "0x" + assemble(ops).hex()