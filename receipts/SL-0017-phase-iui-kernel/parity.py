"""PHASE-IUI-KERNEL-001 parity: the browser kernel (kernel.js, run under node) against the Python carrier (SL-0010) and an
independent Python reference for the typed operators. Run: python3 receipts/SL-0017-phase-iui-kernel/parity.py | diff - receipts/SL-0017-phase-iui-kernel/RESULTS.txt
Needs node (>= 18). Standard library only."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def load(name, rel):
    path = HERE.parent / rel
    spec = importlib.util.spec_from_file_location(name, path)
    mod = sys.modules.get(name) or importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    if not getattr(mod, "_loaded", False):
        spec.loader.exec_module(mod)
        mod._loaded = True
    return mod


K = load("sl0010_carrier", "SL-0010-phase-carrier-001/carrier.py")
AD = load("sl0012_adapter", "SL-0012-crt-adapter/adapter.py")


# --- independent reference for the typed operators (written from the declared definitions) -------------------------
def st_text(n, s, k): return f"{n},{s:03d},{k}"
def r_turn(n, s, k, j): return (n + j, s, k + j)
def r_mirror(n, s, k): return (-n - (1 if s else 0), (137 - s) % 137, -k)
def r_corr(n, s, k): return (n - k, s, 0)
def r_endure(n, s, k, m): return (n + 4 * m, s, k)
def r_relocate(n, s, k, u):
    if not 0 <= u < 548: raise ValueError("u out of range")
    return (4 * (n // 4) + u // 137, u % 137, k)


def reference_ops(n, s, k):
    u = K.State(n, s, k).t
    return {"tm1": st_text(*r_turn(n, s, k, -1)), "t1": st_text(*r_turn(n, s, k, 1)), "t2": st_text(*r_turn(n, s, k, 2)),
            "mir": st_text(*r_mirror(n, s, k)), "corr": st_text(*r_corr(n, s, k)),
            "e1": st_text(*r_endure(n, s, k, 1)), "em1": st_text(*r_endure(n, s, k, -1)),
            "r0": st_text(*r_relocate(n, s, k, 0)), "r1": st_text(*r_relocate(n, s, k, 137)), "r2": st_text(*r_relocate(n, s, k, 411)),
            "r3": st_text(*r_relocate(n, s, k, 547)), "r4": st_text(*r_relocate(n, s, k, (u + 274) % 548))}


def sha(text): return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ref_record(n, s, k):
    S = K.State(n, s, k)
    A, ARef = AD.crt_from_row(S.t), AD.crt_from_row(S.t_ref)
    return {"bytes": K.canonical_bytes(S).decode("ascii"), "algebra": K.algebra(S), "language": K.language(S), "colour": K.colour(S),
            "glyph": sha(K.glyph(S)), "geometry": sha(K.geometry(S)), "geometryCrt": sha(AD.geometry_crt(S)),
            "u": S.t, "uRef": S.t_ref, "A": A, "ARef": ARef, "pi": S.t % 274, "c": str(S.c), "ops": reference_ops(n, s, k)}


def ref_trace(start, steps):
    def apply(st, op, arg):
        n, s, k = st
        if op == "turn": return r_turn(n, s, k, arg)
        if op == "mirror": return r_mirror(n, s, k)
        if op == "corr": return r_corr(n, s, k)
        if op == "endure": return r_endure(n, s, k, arg)
        if op == "relocate": return r_relocate(n, s, k, arg)
        raise ValueError("unknown operator")
    def inverse(before, op, arg):
        if op == "turn": return ("turn", -arg)
        if op == "mirror": return ("mirror", None)
        if op == "corr": return ("turn", before[2])
        if op == "endure": return ("endure", -arg)
        return ("relocate", K.State(*before).t)
    dump = lambda o: json.dumps(o, separators=(",", ":"))
    head, entries = start, []
    for op, arg in steps:
        before = head
        e = {"i": len(entries), "before": st_text(*before), "op": op, "arg": None if arg is None else str(arg)}
        try:
            after = apply(before, op, arg)
        except ValueError as ex:
            e.update(after=None, status="REJECTED: " + str(ex))
        else:
            iop, iarg = inverse(before, op, arg)
            e.update(after=st_text(*after), status="INVERSE OK" if apply(after, iop, iarg) == before else "INVERSE MISMATCH")
            head = after
        e["receipt"] = sha(dump({k: e[k] for k in ("i", "before", "op", "arg", "after", "status")}))
        entries.append(e)
    body = {"schema": "R2-IUI-TRACE/1", "carrier": K.SCHEMA, "start": st_text(*start), "entries": entries, "head": st_text(*head)}
    return dump({**body, "sha256": sha(dump(body))}), st_text(*head), [e["status"] for e in entries]


def rejects():
    good = K.State(4_000_000, 98, 1)
    gb, gg, ga = K.canonical_bytes(good).decode(), K.glyph(good), K.algebra(good)
    gc, gl, ge = K.colour(good), K.language(good), K.geometry(good)
    two = gg.replace(".", "#", 1)
    import re
    x2 = re.search(r'x2="(-?[0-9]+)"', ge).group(1)
    return [
        ("bytes", "canonical", gb), ("bytes", "Arabic-Indic digit in n", gb.replace("n=4000000", "n=\u0664000000")), ("bytes", "missing LF", gb[:-1]),
        ("bytes", "address not zero padded", gb.replace("a=098", "a=98")), ("bytes", "k=-0", gb.replace("k=1", "k=-0")),
        ("bytes", "leading zero in n", gb.replace("n=4000000", "n=04000000")), ("bytes", "palette 2", gb.replace("palette=1", "palette=2")),
        ("bytes", "non-ASCII schema", gb.replace("R2", "R\u00b2")),
        ("glyph", "canonical", gg), ("glyph", "header version", gg.replace("R2-GLYPH/1", "R2-GLYPH/2")), ("glyph", "two current cells", two),
        ("glyph", "leading zero in c", gg.replace("c=1000000", "c=01000000")),
        ("algebra", "canonical", ga), ("algebra", "wrong matrix", ga.replace("[[0,-1],[1,0]]", "[[1,0],[0,1]]")), ("algebra", "n != 4c + p", ga.replace("p=0", "p=1")),
        ("algebra", "leading zero in t", ga.replace("t=98", "t=098")),
        ("colour", "canonical", gc), ("colour", "hue on a rounding tie", "oklch(0.900 0.000 45.000)"), ("colour", "chroma not a multiple of 40", "oklch(0.900 0.041 10.000)"),
        ("colour", "hue 360", "oklch(0.900 0.000 360.000)"),
        ("language", "canonical", gl), ("language", "minus zero lift", "carry minus 0 quarter north address 001 turn 0."),
        ("language", "address not zero padded", gl.replace("098", "98")), ("language", "minus zero turn", gl.replace("turn 1", "turn minus 0")),
        ("geometry", "canonical", ge), ("geometry", "marker radius changed", ge.replace('r="12"', 'r="13"', 1)),
        ("geometry", "point off the table", ge.replace(f'x2="{x2}"', f'x2="{int(x2) + 1}"', 1)), ("geometry", "stroke changed", ge.replace('stroke="black"/>\n<circle cx="' , 'stroke="red"/>\n<circle cx="', 1)),
    ]


def ref_reject(reader, text):
    try:
        if reader == "bytes": r = K.decode_bytes(text.encode("ascii"))
        elif reader == "glyph": r = K.decode_glyph(text)
        elif reader == "algebra": r = K.decode_algebra(text)
        elif reader == "language": r = K.decode_language(text)
        elif reader == "colour": r = K.decode_colour(text)
        else: r = K.decode_geometry(text)
    except (ValueError, UnicodeEncodeError, UnicodeDecodeError):
        return "reject"
    return "accept " + (",".join(map(str, r)) if isinstance(r, tuple) else st_text(r.n, r.a, r.k))


def report():
    states = [(4 * c + p, a, k) for c in (-1, 0, 5) for p in range(4) for a in range(137) for k in range(-4, 5)]
    big = [(4 * c + p, a, k) for c in (10**20, -(10**20 + 3)) for p in range(4) for a in (0, 1, 98, 136) for k in (-9, -5, -1, 0, 3, 7)]
    allst = states + big
    traces = [((4_000_000, 98, 1), [("corr", None), ("mirror", None), ("turn", 1), ("endure", 2), ("relocate", 300), ("turn", -2)]),
              ((-5, 0, 0), [("mirror", None), ("mirror", None), ("relocate", 548), ("endure", -1), ("corr", None)])]
    rj = rejects()
    shas = ["", "abc", "R2-PHASE-CARRIER/001", "²→Φ", "x" * 1000]
    job = {"states": [[str(n), a, str(k)] for n, a, k in allst], "rejects": [[r[0], r[2]] for r in rj], "sha": shas,
           "traces": [{"start": [str(t[0][0]), t[0][1], str(t[0][2])], "steps": [[o, None if a is None else (a if o == "relocate" else str(a))] for o, a in t[1]]} for t in traces]}
    got = json.loads(subprocess.run(["node", str(HERE / "dump.js")], input=json.dumps(job), capture_output=True, text=True, check=True).stdout)
    out, ok = [], True
    def line(label, cond, extra=""):
        nonlocal ok
        ok = ok and bool(cond)
        out.append(f"{'PASS' if cond else 'FAIL'} {label}" + (f" {extra}" if extra else ""))
    out += ["PHASE-IUI-KERNEL-001 parity", "", "[primitives]"]
    line("sha256: browser implementation equals hashlib", got["sha"] == [sha(x) for x in shas], f"{len(shas)} strings")
    line("coordinate table: 548 points equal", [tuple(p) for p in got["table"]] == list(K.table()))
    kernel_text = (HERE / "kernel.js").read_text(encoding="utf-8")
    page = (HERE / "phase-iui.html").read_text(encoding="utf-8")
    line("playable page embeds kernel.js byte for byte, once", page.count(kernel_text) == 1)
    out += ["", "[exhaustive readers, 548 ticks x 3 lift bands x 9 turns, plus 192 large-lift fixtures]"]
    bad = {}
    for (n, a, k), g in zip(allst, got["states"]):
        ref = ref_record(n, a, k)
        for key, val in ref.items():
            if g[key] != val: bad.setdefault(key, []).append((n, a, k))
    for key in ("bytes", "algebra", "language", "colour", "glyph", "geometry", "geometryCrt", "u", "uRef", "A", "ARef", "pi", "c", "ops"):
        line(f"browser == python: {key}", key not in bad, f"{len(allst)} states" + (f"; first mismatch {bad[key][0]}" if key in bad else ""))
    line("browser inverse readers return the state (bytes, glyph, algebra, language)", all(g["dec"] for g in got["states"]))
    line("browser inverse readers return the retained part (geometry, CRT geometry, colour)", all(g["decPart"] for g in got["states"]))
    out += ["", "[operator relations, evaluated in the browser kernel over every state]"]
    names = ["mirror is an involution", "mirror conjugates turn(j) to turn(-j), j in -1,1,2,3", "corr = turn(-k)", "corr is idempotent", "turn(1) then turn(-1) is the identity",
             "turn adds 137 to the tick, mirror negates it", "endure holds u and u_ref and advances c by 1", "mirror conjugates endure(1) to endure(-1)",
             "endure commutes with turn and with corr", "corr lands on the reference tick with d = 0", "CRT address = u + 137((-s) mod 4)", "CRT round trip and pi-frame invariance"]
    for i, name in enumerate(names):
        line(name, all(g["flags"][i] == "1" for g in got["states"]), f"{len(allst)} states")
    out += ["", "[typed rejections: browser and python agree on every input]"]
    for (reader, tag, text), g in zip(rj, got["rejects"]):
        want = ref_reject(reader, text)
        line(f"{reader}: {tag}", g == want, want if want == "reject" else want[:40])
    out += ["", "[append-only trace, digest and replay]"]
    for (start, steps), g in zip(traces, got["traces"]):
        ex, head, statuses = ref_trace(start, steps)
        line(f"trace from {st_text(*start)}: export bytes equal", g["export"] == ex, f"{len(ex)} bytes, head {head}")
        line(f"trace from {st_text(*start)}: statuses equal and import replays to head", g["statuses"] == statuses and g["replay"] == head == g["head"], ",".join(sorted(set(statuses))))
    out += ["", "RESULT PASS" if ok else "RESULT FAIL"]
    return out


def main():
    a, b = report(), report()
    if a != b:
        print("NONDETERMINISTIC"); return 1
    print("\n".join(a))
    return 0 if a[-1] == "RESULT PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
