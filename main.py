# Fastest maze shortest path: bidirectional BFS, two engines, picked
# per maze by corridor fraction.
# Open mazes: frontier as one big-int bitset (one bit per byte of maze
# text; newline bytes are wall bits, so shifts never wrap rows) and one
# BFS level is a handful of C-speed big-int ops.
# Corridor mazes (most open cells have <=2 open neighbours, so the path
# is long and frontiers tiny): plain bidirectional BFS over cells.
import os
import sys

# '#' and '\n' -> '0' (wall), everything else ('.', 'S', 'E') -> '1' (open)
_BITS = bytes(48 if b in (35, 10) else 49 for b in range(256))
# '#' and '\n' -> 1 (wall), everything else -> 0 (open)
_WALL = bytes(1 if b in (35, 10) else 0 for b in range(256))


def solve_cells(data, w, s, e):
    pad = b"#" * w
    va = bytearray((pad + data + pad).translate(_WALL))
    ve = bytearray(va)
    s += w
    e += w
    va[s] = 1
    ve[e] = 1
    fa = [s]
    fe = [e]
    da = 0
    de = 0
    while fa and fe:
        if len(fa) <= len(fe):
            da += 1
            nxt = []
            add = nxt.append
            for i in fa:
                for nb in (i - 1, i + 1, i - w, i + w):
                    if not va[nb]:
                        if ve[nb]:
                            return da + de
                        va[nb] = 1
                        add(nb)
            fa = nxt
        else:
            de += 1
            nxt = []
            add = nxt.append
            for i in fe:
                for nb in (i - 1, i + 1, i - w, i + w):
                    if not ve[nb]:
                        if va[nb]:
                            return da + de
                        ve[nb] = 1
                        add(nb)
            fe = nxt
    return -1


def solve(data):
    # data: maze bytes, rows joined by '\n', no trailing newline
    n = len(data)
    w = data.find(b"\n") + 1
    if w == 0:
        w = n + 1  # single row: stride past the end, up/down hit nothing
    s = data.find(b"S")
    e = data.find(b"E")
    if n < 3000:
        return solve_cells(data, w, s, e)
    open_bits = int(data.translate(_BITS), 2)
    a = open_bits << 1
    b = open_bits >> 1
    c = open_bits << w
    d = open_bits >> w
    at_least_3 = (a & b & (c | d)) | (c & d & (a | b))
    corridor = (open_bits & ~at_least_3).bit_count()
    if corridor * 20 > open_bits.bit_count() * 11:  # >55% corridor cells
        return solve_cells(data, w, s, e)
    walls = ~open_bits
    s_bit = 1 << (n - 1 - s)
    e_bit = 1 << (n - 1 - e)
    va = walls | s_bit  # visited from S, walls pre-marked
    ve = walls | e_bit  # visited from E
    fa = s_bit
    fe = e_bit
    da = 0
    de = 0
    while fa and fe:
        if fa.bit_count() <= fe.bit_count():
            fa = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & ~va
            da += 1
            if fa & ve:
                return da + de
            va |= fa
        else:
            fe = ((fe << 1) | (fe >> 1) | (fe << w) | (fe >> w)) & ~ve
            de += 1
            if fe & va:
                return da + de
            ve |= fe
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            raw = fh.read()
    else:  # local testing only; the grader always provides /input
        name = "stdin.in"
        raw = sys.stdin.buffer.read()
    answers = []
    for chunk in raw.strip(b"\n").split(b"\n\n"):
        if chunk:
            answers.append(str(solve(chunk)))
    out = ("\n".join(answers) + "\n").encode()
    if names:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(out)
    else:
        sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
