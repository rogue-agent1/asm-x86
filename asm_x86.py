#!/usr/bin/env python3
"""x86-like assembler — parses assembly, emits machine code bytes."""
import sys

REGS = {"eax":0,"ecx":1,"edx":2,"ebx":3,"esp":4,"ebp":5,"esi":6,"edi":7}

class Assembler:
    def __init__(self): self.code = []; self.labels = {}; self.fixups = []
    def _reg(self, name): return REGS[name.lower()]
    def _modrm(self, mod, reg, rm): return (mod<<6)|(reg<<3)|rm
    def emit(self, *bytes_): self.code.extend(bytes_)
    def label(self, name): self.labels[name] = len(self.code)
    def assemble_line(self, line):
        line = line.strip()
        if not line or line.startswith(';'): return
        if line.endswith(':'): self.label(line[:-1]); return
        parts = line.replace(',', ' ').split(); op = parts[0].lower()
        if op == 'mov' and parts[1] in REGS and parts[2] in REGS:
            self.emit(0x89, self._modrm(3, self._reg(parts[2]), self._reg(parts[1])))
        elif op == 'mov' and parts[1] in REGS:
            self.emit(0xB8 + self._reg(parts[1]))
            imm = int(parts[2],0) if parts[2].startswith('0x') else int(parts[2])
            self.emit(imm&0xFF, (imm>>8)&0xFF, (imm>>16)&0xFF, (imm>>24)&0xFF)
        elif op == 'add' and parts[1] in REGS and parts[2] in REGS:
            self.emit(0x01, self._modrm(3, self._reg(parts[2]), self._reg(parts[1])))
        elif op == 'sub' and parts[1] in REGS and parts[2] in REGS:
            self.emit(0x29, self._modrm(3, self._reg(parts[2]), self._reg(parts[1])))
        elif op == 'push' and parts[1] in REGS: self.emit(0x50 + self._reg(parts[1]))
        elif op == 'pop' and parts[1] in REGS: self.emit(0x58 + self._reg(parts[1]))
        elif op == 'ret': self.emit(0xC3)
        elif op == 'nop': self.emit(0x90)
        elif op == 'int': self.emit(0xCD, int(parts[1],0))
        elif op == 'xor' and parts[1] in REGS and parts[2] in REGS:
            self.emit(0x31, self._modrm(3, self._reg(parts[2]), self._reg(parts[1])))
        else: self.code.append(f"? {line}")
    def assemble(self, source):
        for line in source.strip().split('\n'): self.assemble_line(line)
        return self.code
    def hexdump(self):
        return ' '.join(f'{b:02x}' if isinstance(b,int) else str(b) for b in self.code)

def main():
    asm = Assembler()
    source = """
    mov eax, 42
    mov ebx, 10
    add eax, ebx
    push eax
    pop ecx
    xor edx, edx
    ret
    """
    code = asm.assemble(source)
    print(f"Assembly: {len([c for c in code if isinstance(c,int)])} bytes")
    print(f"Hex: {asm.hexdump()}")
    print(f"Labels: {asm.labels}")

if __name__ == "__main__": main()
