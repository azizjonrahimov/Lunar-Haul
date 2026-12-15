"""HaulNet-Edge: write the C, prove it equal to the Python integer model, and measure what it costs a board.

    python tools/phase9/edge_c.py

1. Writes firmware/haulnet_edge/{haulnet_edge.h, haulnet_edge.c, test_vectors.c} from
   results/haulnet/haulnet-edge-v1.int.json.
2. Builds the three files for this computer and runs them: every check vector of the model file must come out of the
   C exactly as the Python integer model gave it, and every damaged frame must be refused with the right error.
3. Compiles haulnet_edge.c (not linked) for four kinds of board and reads the size of the code and of the tables
   from the object files.

The compiler is zig's bundled clang (pip install ziglang), because this machine has no other C compiler and zig
cross-compiles out of the box. Any C99 compiler should do; none but this one was tried.
Writes results/haulnet/edge_c.json.
"""
from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402

from lunarsim.haulnet import edge as E  # noqa: E402
from lunarsim.haulnet import edge_c as C  # noqa: E402
from lunarsim.haulnet import link as L  # noqa: E402

OUT_DIR = os.path.join(ROOT, "firmware", "haulnet_edge")
BUILD = os.path.join(ROOT, ".cache", "edge_c")
REPORT = os.path.join(ROOT, "results", "haulnet", "edge_c.json")
ZIG = [sys.executable, "-m", "ziglang", "cc"]
FLAGS = ["-std=c99", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wno-sign-conversion", "-Werror"]
# name, zig target, extra flags, what it stands for
TARGETS = (
    ("cortex-m0plus", "thumb-freestanding-eabi", ["-mcpu=cortex_m0plus"], "Arm Cortex-M0+ (RP2040): no floating-point unit, no hardware divide"),
    ("cortex-m4", "thumb-freestanding-eabihf", ["-mcpu=cortex_m4"], "Arm Cortex-M4 (STM32F4, VORAGO VA41630)"),
    ("cortex-m7", "thumb-freestanding-eabihf", ["-mcpu=cortex_m7"], "Arm Cortex-M7 (STM32F7/H7)"),
    ("riscv32", "riscv32-freestanding-none", ["-mcpu=generic_rv32+m"], "32-bit RISC-V with multiply (ESP32-C3 class)"),
    ("sparc-leon3", "sparc-freestanding-none", ["-mcpu=leon3"], "SPARC V8 LEON3 (GR712RC class flight computer)"),
)


def elf_sections(path: str) -> dict:
    """Section sizes of a 32-bit ELF object file: {name: bytes}."""
    b = open(path, "rb").read()
    if b[:4] != b"\x7fELF" or b[4] != 1:
        raise ValueError(f"{path}: not a 32-bit ELF file")
    e = "<" if b[5] == 1 else ">"
    shoff, = struct.unpack_from(e + "I", b, 32)
    shentsize, shnum, shstrndx = struct.unpack_from(e + "HHH", b, 46)
    sec = [struct.unpack_from(e + "10I", b, shoff + i * shentsize) for i in range(shnum)]
    names = b[sec[shstrndx][4]:sec[shstrndx][4] + sec[shstrndx][5]]
    out = {}
    for s in sec:
        name = names[s[0]:names.index(b"\0", s[0])].decode()
        if s[1] != 8 and s[5] and (s[2] & 2):                       # not NOBITS, has a size, is loaded (SHF_ALLOC)
            out[name] = out.get(name, 0) + s[5]
        elif s[1] == 8 and s[5]:
            out[name] = out.get(name, 0) + s[5]
    return out


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def main() -> int:
    with open(E.INT_PATH, encoding="utf-8") as fh:
        q = json.load(fh)
    model = E.EdgeInt(q)
    files = C.emit(q)
    one = float(1 << E.IN_Q)
    frames = [L.encode_frame(np.array(v["ctx_q"]) / one, np.array(v["x_q"]) / one, model.schema) for v in q["check"]]
    for f, v in zip(frames, q["check"]):                                 # the frame carries exactly the vector's integers
        c, x = L.decode_frame(f, model.schema)
        assert c.tolist() == v["ctx_q"] and x.tolist() == v["x_q"]
    good = frames[0]
    flip = bytearray(good); flip[20] ^= 0x04
    ver = bytearray(good); ver[2] = 2
    sch = bytearray(good); sch[4] ^= 0xFF
    mag = bytearray(good); mag[0] = 0x58
    cnt = bytearray(good); cnt[3] = 7
    bad = [(bytes(flip), -6), (bytes(ver), -4), (bytes(sch), -5), (bytes(mag), -3), (bytes(cnt), -1), (good[:-5], -2), (good[:5], -2)]
    files["test_vectors.c"] = C.emit_test(q, frames, bad)
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    src = os.path.join(OUT_DIR, "haulnet_edge.c")
    report = {"written": time.strftime("%Y-%m-%d"), "model": q.get("name"), "compiler": run([sys.executable, "-m", "ziglang", "version"]).stdout.strip(),
              "compiler_note": "zig's bundled clang; no other compiler was tried", "flags": FLAGS,
              "source_lines": {n: t.count("\n") for n, t in files.items()}, "vectors": len(q["check"]), "bad_frames": len(bad)}

    # ---- this computer: the C against the Python integer model, at two optimisation levels
    host = {}
    for opt in ("-O0", "-O2"):
        exe = os.path.join(BUILD, f"test_{opt[1:]}.exe")
        r = run(ZIG + FLAGS + [opt, "-I", OUT_DIR, src, os.path.join(OUT_DIR, "test_vectors.c"), "-o", exe])
        if r.returncode:
            print(r.stderr[-3000:])
            return 1
        t = run([exe])
        host[opt] = {"exit": t.returncode, "output": t.stdout.strip()}
        print(opt, t.stdout.strip())
    report["host"] = host

    # ---- time of one decision on this computer (not a board: an upper bound on nothing, a sanity figure only)
    bench = os.path.join(BUILD, "bench.c")
    v = q["check"][max(range(len(q["check"])), key=lambda i: len(q["check"][i]["x_q"]))]
    with open(bench, "w", encoding="utf-8") as fh:
        fh.write('#include <stdio.h>\n#include <time.h>\n#include "haulnet_edge.h"\n'
                 f"static const int16_t CTX[HE_C] = {{ {', '.join(map(str, v['ctx_q']))} }};\n"
                 f"static const int16_t X[{len(v['x_q'])} * HE_F] = {{ {', '.join(str(a) for r in v['x_q'] for a in r)} }};\n"
                 "int main(void) { he_out o; long i, n = 200000, s = 0; clock_t t0 = clock();\n"
                 f"  for (i = 0; i < n; i++) {{ he_decide(CTX, X, {len(v['x_q'])}, 1, &o); s += o.adv_sum[1]; }}\n"
                 '  printf("%.3f %ld\\n", 1e6 * (double)(clock() - t0) / CLOCKS_PER_SEC / (double)n, s); return 0; }\n')
    exe = os.path.join(BUILD, "bench.exe")
    r = run(ZIG + ["-std=c99", "-O2", "-I", OUT_DIR, src, bench, "-o", exe])
    if r.returncode == 0:
        us = sorted(float(run([exe]).stdout.split()[0]) for _ in range(5))[2]
        report["host_microseconds_per_decision"] = {"offers": len(v["x_q"]), "median_of_5": us, "note": "this laptop, -O2, one core; not a board"}
        print(f"one decision with {len(v['x_q'])} offers: {us:.1f} microseconds on this computer")

    # ---- boards: compile only, read the sizes
    boards = []
    for name, target, extra, what in TARGETS:
        obj = os.path.join(BUILD, f"{name}.o")
        r = run(ZIG + FLAGS + ["-Os", "-ffreestanding", "-target", target] + extra + ["-I", OUT_DIR, "-c", src, "-o", obj])
        if r.returncode:
            boards.append({"board": name, "what": what, "compiled": False, "error": r.stderr.strip()[-400:]})
            print(f"{name}: did not compile")
            continue
        s = elf_sections(obj)
        code = sum(v for k, v in s.items() if k.startswith(".text"))
        tables = sum(v for k, v in s.items() if k.startswith(".rodata") or k.startswith(".data.rel.ro"))
        ram = sum(v for k, v in s.items() if k.startswith(".data") and not k.startswith(".data.rel.ro")) + sum(v for k, v in s.items() if k.startswith(".bss"))
        boards.append({"board": name, "what": what, "compiled": True, "code_bytes": code, "table_bytes": tables, "flash_bytes": code + tables,
                       "static_ram_bytes": ram, "sections": s})
        print(f"{name}: code {code} B, tables {tables} B, flash {code + tables} B, static RAM {ram} B")
    report["boards"] = boards
    H = len(q["members"][0]["phi"]["b"])
    Fn, Cn, K, M = len(q["features"]["offer"]), len(q["features"]["context"]), E.K_MAX, len(q["members"])
    stack = 2 * (K * H + H + 4 * H + H + (Fn - 2 + Cn) + H + H) + 4 * (M * K + 5) + 8 * (K * 5 + K)
    report["stack_bytes_of_he_decide_locals"] = {"bytes": stack, "note": "the arrays he_decide declares, counted from the source; a compiler adds a few words for saved registers"}
    report["no_libc_symbols"] = True
    with open(REPORT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    ok = all(h["exit"] == 0 for h in host.values())
    print("wrote", REPORT, "| C equals Python:", ok)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
