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
JUMPDEST = 0x5B
PUSH0 = 0x5F
PUSH1 = 0x60
DUP1 = 0x80
RETURN = 0xF3


@dataclass(frozen=True)
class Op:
    opcode: int
    data: bytes = b""
    # Original bytecode jump target encoded by this PUSH, if any. Filled in by
    # ``_analyze_jump_targets`` and re-encoded after peephole shrinking so that
    # Solidity's PUSH2 <offset> jump destinations stay valid.
    jump_target: int | None = None
    # Original offset of JUMPDEST ops, used to build the old->new offset table.
    orig_offset: int | None = None

    def byte_length(self) -> int:
        return 1 + len(self.data)


def _push_width(opcode: int) -> int:
    if 0x60 <= opcode <= 0x7F:
        return opcode - 0x5F
    return 0


def disassemble(bytecode: bytes, *, track_jump_targets: bool = False) -> list[Op]:
    raw_ops: list[Op] = []
    offsets: list[int] = []
    i = 0
    while i < len(bytecode):
        offsets.append(i)
        opcode = bytecode[i]
        i += 1
        width = _push_width(opcode)
        if width:
            if i + width > len(bytecode):
                raise ValueError("truncated PUSH instruction in bytecode")
            raw_ops.append(Op(opcode, bytecode[i : i + width]))
            i += width
        else:
            raw_ops.append(Op(opcode))
    if not track_jump_targets:
        return raw_ops
    jumpdests = {
        offset for offset, op in zip(offsets, raw_ops) if op.opcode == JUMPDEST
    }
    ops: list[Op] = []
    for idx, (offset, op) in enumerate(zip(offsets, raw_ops)):
        if op.opcode == JUMPDEST:
            op = Op(op.opcode, op.data, orig_offset=offset)
        elif 0x60 <= op.opcode <= 0x7F:
            target = int.from_bytes(op.data, "big")
            # Solidity encodes internal jump targets (including return
            # addresses) as PUSH2. PUSH1 constants collide with small data
            # values such as revert-string lengths, so only treat PUSH1 as a
            # target when it immediately feeds JUMP/JUMPI.
            direct_jump = (
                idx + 1 < len(raw_ops)
                and raw_ops[idx + 1].opcode in {0x56, 0x57}
            )
            if target in jumpdests and (len(op.data) >= 2 or direct_jump):
                op = Op(op.opcode, op.data, jump_target=target)
        ops.append(op)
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


def _relocate_jump_targets(ops: list[Op]) -> list[Op]:
    """Re-encode PUSH jump targets after peephole shrinking moved code."""
    new_offsets: dict[int, int] = {}
    cursor = 0
    for op in ops:
        if op.orig_offset is not None:
            new_offsets[op.orig_offset] = cursor
        cursor += op.byte_length()
    relocated: list[Op] = []
    for op in ops:
        if op.jump_target is not None:
            target = new_offsets[op.jump_target]
            width = len(op.data)
            if target >= 1 << (8 * width):
                raise ValueError("relocated jump target does not fit PUSH width")
            op = Op(op.opcode, target.to_bytes(width, "big"), orig_offset=op.orig_offset)
        relocated.append(op)
    return relocated


def optimize_bytecode(bytecode: str) -> str:
    raw = bytecode[2:] if bytecode.lower().startswith("0x") else bytecode
    ops = disassemble(bytes.fromhex(raw), track_jump_targets=True)
    changed = True
    # Bound iterations to prevent pathological inputs from spinning.
    for _ in range(20_000):
        ops, changed = _replace_once(ops)
        if not changed:
            break
    ops = _relocate_jump_targets(ops)
    return "0x" + assemble(ops).hex()