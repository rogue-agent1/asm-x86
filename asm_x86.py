#!/usr/bin/env python3
"""Simple x86-like assembly parser and emulator."""

OPCODES = {"MOV": 0x01, "ADD": 0x02, "SUB": 0x03, "MUL": 0x04, "DIV": 0x05,
           "CMP": 0x06, "JMP": 0x07, "JZ": 0x08, "JNZ": 0x09, "PUSH": 0x0A,
           "POP": 0x0B, "CALL": 0x0C, "RET": 0x0D, "HLT": 0xFF, "NOP": 0x00}

REGS = {"EAX": 0, "EBX": 1, "ECX": 2, "EDX": 3, "ESP": 4, "EBP": 5}

class Instruction:
    def __init__(self, op, args=None, label=None):
        self.op = op; self.args = args or []; self.label = label
    def __repr__(self):
        prefix = f"{self.label}: " if self.label else ""
        return f"{prefix}{self.op} {', '.join(str(a) for a in self.args)}"

def parse(source: str) -> list:
    instructions = []
    label = None
    for line in source.strip().splitlines():
        line = line.strip()
        if not line or line.startswith(";"): continue
        if ";" in line: line = line[:line.index(";")]
        line = line.strip()
        if line.endswith(":"):
            label = line[:-1]; continue
        parts = line.replace(",", " ").split()
        op = parts[0].upper()
        args = [int(a) if a.lstrip("-").isdigit() else a.upper() for a in parts[1:]]
        instructions.append(Instruction(op, args, label))
        label = None
    return instructions

class CPU:
    def __init__(self):
        self.regs = {r: 0 for r in REGS}
        self.flags = {"ZF": False}
        self.stack = []
        self.ip = 0

    def execute(self, instructions, max_steps=10000):
        labels = {}
        for i, inst in enumerate(instructions):
            if inst.label: labels[inst.label.upper()] = i
        self.ip = 0; steps = 0
        while self.ip < len(instructions) and steps < max_steps:
            inst = instructions[self.ip]; steps += 1
            op = inst.op
            if op == "HLT": break
            elif op == "NOP": pass
            elif op == "MOV":
                val = self._resolve(inst.args[1])
                self.regs[inst.args[0]] = val
            elif op == "ADD":
                self.regs[inst.args[0]] += self._resolve(inst.args[1])
            elif op == "SUB":
                self.regs[inst.args[0]] -= self._resolve(inst.args[1])
            elif op == "MUL":
                self.regs[inst.args[0]] *= self._resolve(inst.args[1])
            elif op == "CMP":
                diff = self._resolve(inst.args[0]) - self._resolve(inst.args[1])
                self.flags["ZF"] = diff == 0
            elif op == "JMP":
                self.ip = labels[inst.args[0]]; continue
            elif op == "JZ":
                if self.flags["ZF"]: self.ip = labels[inst.args[0]]; continue
            elif op == "JNZ":
                if not self.flags["ZF"]: self.ip = labels[inst.args[0]]; continue
            elif op == "PUSH":
                self.stack.append(self._resolve(inst.args[0]))
            elif op == "POP":
                self.regs[inst.args[0]] = self.stack.pop()
            self.ip += 1
        return self.regs

    def _resolve(self, arg):
        if isinstance(arg, int): return arg
        return self.regs.get(arg, 0)

if __name__ == "__main__":
    src = "MOV EAX, 10\nMOV EBX, 20\nADD EAX, EBX\nHLT"
    instructions = parse(src)
    cpu = CPU()
    regs = cpu.execute(instructions)
    print(f"EAX = {regs['EAX']}")

def test():
    src = "MOV EAX, 10\nMOV EBX, 20\nADD EAX, EBX\nHLT"
    cpu = CPU()
    regs = cpu.execute(parse(src))
    assert regs["EAX"] == 30
    # Loop
    loop_src = ("MOV EAX, 0\nMOV ECX, 5\n"
                "LOOP:\nADD EAX, 1\nSUB ECX, 1\nCMP ECX, 0\nJNZ LOOP\nHLT")
    cpu2 = CPU()
    regs2 = cpu2.execute(parse(loop_src))
    assert regs2["EAX"] == 5
    assert regs2["ECX"] == 0
    # Stack
    stack_src = "PUSH 42\nPUSH 7\nPOP EAX\nPOP EBX\nHLT"
    cpu3 = CPU()
    regs3 = cpu3.execute(parse(stack_src))
    assert regs3["EAX"] == 7
    assert regs3["EBX"] == 42
    print("  asm_x86: ALL TESTS PASSED")
