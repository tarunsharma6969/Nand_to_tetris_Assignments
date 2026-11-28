#!/usr/bin/env python3
"""Hack Assembler for Nand to Tetris (ETCCNT301 Capstone Project).
Includes K=34 feature (K mod 3 == 1): prints a clear message with the line
number (e.g. Line 7: invalid instruction) instead of crashing on invalid lines.
"""

import sys
from pathlib import Path

PREDEFINED_SYMBOLS = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "R0": 0,
    "R1": 1,
    "R2": 2,
    "R3": 3,
    "R4": 4,
    "R5": 5,
    "R6": 6,
    "R7": 7,
    "R8": 8,
    "R9": 9,
    "R10": 10,
    "R11": 11,
    "R12": 12,
    "R13": 13,
    "R14": 14,
    "R15": 15,
    "SCREEN": 16384,
    "KBD": 24576,
}

COMP_TABLE = {
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

DEST_TABLE = {
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "DM":  "011",
    "A":   "100",
    "AM":  "101",
    "MA":  "101",
    "AD":  "110",
    "DA":  "110",
    "AMD": "111",
    "ADM": "111",
    "MAD": "111",
    "MDA": "111",
    "DAM": "111",
    "DMA": "111",
}

JUMP_TABLE = {
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}


def clean_line(raw_line: str) -> str:
    no_comment = raw_line.split("//", 1)[0]
    return no_comment.strip()


def is_valid_symbol_name(name: str) -> bool:
    if not name:
        return False
    first = name[0]
    if first.isdigit():
        return False
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.$:")
    return all(ch in allowed for ch in name)


def encode_c_instruction(line: str, line_no: int):
    if "=" in line and ";" in line:
        dest_part, rest = line.split("=", 1)
        comp_part, jump_part = rest.split(";", 1)
    elif "=" in line:
        dest_part, comp_part = line.split("=", 1)
        jump_part = ""
    elif ";" in line:
        dest_part = ""
        comp_part, jump_part = line.split(";", 1)
    else:
        print(f"Line {line_no}: invalid instruction")
        return None

    dest_part = dest_part.strip()
    comp_part = comp_part.strip()
    jump_part = jump_part.strip()

    if dest_part not in DEST_TABLE or comp_part not in COMP_TABLE or jump_part not in JUMP_TABLE:
        print(f"Line {line_no}: invalid instruction")
        return None

    return f"111{COMP_TABLE[comp_part]}{DEST_TABLE[dest_part]}{JUMP_TABLE[jump_part]}"


def assemble(lines):
    symbol_table = dict(PREDEFINED_SYMBOLS)
    next_var_addr = 16
    instructions = []  # list of (orig_line_no, cleaned_text)

    # First pass: collect labels and instruction lines
    rom_addr = 0
    for idx, raw in enumerate(lines, start=1):
        cleaned = clean_line(raw)
        if not cleaned:
            continue
        if cleaned.startswith("(") and cleaned.endswith(")") and len(cleaned) > 2:
            label = cleaned[1:-1].strip()
            if not is_valid_symbol_name(label):
                print(f"Line {idx}: invalid instruction")
                continue
            if label not in symbol_table:
                symbol_table[label] = rom_addr
        else:
            instructions.append((idx, cleaned))
            rom_addr += 1

    # Second pass: translate A- and C-instructions
    binary_lines = []
    for orig_line_no, inst in instructions:
        if inst.startswith("@"):
            target = inst[1:].strip()
            if not target:
                print(f"Line {orig_line_no}: invalid instruction")
                continue
            if target.isdigit():
                val = int(target)
                if val < 0 or val > 32767:
                    print(f"Line {orig_line_no}: invalid instruction")
                    continue
                binary_lines.append(f"{val:016b}")
            else:
                if not is_valid_symbol_name(target):
                    print(f"Line {orig_line_no}: invalid instruction")
                    continue
                if target not in symbol_table:
                    symbol_table[target] = next_var_addr
                    next_var_addr += 1
                binary_lines.append(f"{symbol_table[target]:016b}")
        else:
            encoded = encode_c_instruction(inst, orig_line_no)
            if encoded is not None:
                binary_lines.append(encoded)

    return binary_lines


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <input.asm> [output.hack]")
        sys.exit(1)

    in_path = Path(sys.argv[1])
    if not in_path.exists():
        print(f"Line 1: invalid instruction")
        sys.exit(1)

    if len(sys.argv) >= 3:
        out_path = Path(sys.argv[2])
    else:
        out_path = in_path.with_suffix(".hack")

    raw_lines = in_path.read_text(encoding="utf-8").splitlines()
    binary_lines = assemble(raw_lines)
    out_path.write_text("\n".join(binary_lines) + ("\n" if binary_lines else ""), encoding="utf-8")


if __name__ == "__main__":
    main()
