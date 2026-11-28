"""Hack Assembler (Nand2Tetris) - K = 84 -> K mod 3 = 0
Extra feature: all labels and variables are saved with their addresses in symbols.txt.
(Invalid lines also print 'Invalid instruction at line N' instead of crashing.)
Usage: python assembler.py Prog.asm   (creates Prog.hack and symbols.txt)
"""
import sys

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
def dest_bits(d):
    """Dest letters may come in any order (M, D, A, DM, MD, AMD, ...)."""
    if len(set(d)) != len(d) or not set(d) <= set("ADM"):
        return None
    return ("1" if "A" in d else "0") + ("1" if "D" in d else "0") + ("1" if "M" in d else "0")
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

SYMBOLS = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
           "SCREEN": 16384, "KBD": 24576}
for i in range(16):
    SYMBOLS["R%d" % i] = i


def clean(line):
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


def main():
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <file.asm>")
        sys.exit(1)
    path = sys.argv[1]
    with open(path) as f:
        raw = f.readlines()

    # First pass: record labels
    symbols = dict(SYMBOLS)
    labels, variables = {}, {}
    rom = 0
    for text in raw:
        line = clean(text)
        if not line:
            continue
        if line.startswith("("):
            if line.endswith(")") and len(line) > 2:
                symbols[line[1:-1]] = rom
                labels[line[1:-1]] = rom
            continue          # bad labels are reported in pass 2
        rom += 1

    # Second pass: translate
    out, errors, next_var = [], [], 16
    for num, text in enumerate(raw, 1):
        line = clean(text)
        if not line:
            continue
        if line.startswith("("):
            if not (line.endswith(")") and len(line) > 2):
                errors.append(num)
            continue
        if line.startswith("@"):
            sym = line[1:]
            if sym.isdigit():
                val = int(sym)
                if val > 32767:
                    errors.append(num); continue
            elif sym and not sym[0].isdigit() and all(c.isalnum() or c in "_.$:" for c in sym):
                if sym not in symbols:
                    symbols[sym] = next_var
                    variables[sym] = next_var
                    next_var += 1
                val = symbols[sym]
            else:
                errors.append(num); continue
            out.append(format(val, "016b"))
        else:
            dest, jump = "", ""
            comp = line
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            if comp not in COMP or dest_bits(dest) is None or jump not in JUMP:
                errors.append(num); continue
            out.append("111" + COMP[comp] + dest_bits(dest) + JUMP[jump])

    if errors:
        for n in errors:
            print("Invalid instruction at line %d" % n)
        sys.exit(1)

    hack = path.rsplit(".", 1)[0] + ".hack"
    with open(hack, "w") as f:
        f.write("\n".join(out) + "\n")
    with open("symbols.txt", "w") as f:
        f.write("LABELS\n")
        for name, addr in labels.items():
            f.write("%s = %d\n" % (name, addr))
        f.write("\nVARIABLES\n")
        for name, addr in variables.items():
            f.write("%s = %d\n" % (name, addr))
    print("Wrote %s (%d instructions) and symbols.txt" % (hack, len(out)))


if __name__ == "__main__":
    main()
