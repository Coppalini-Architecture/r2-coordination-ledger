/* Reads a JSON job on stdin, runs the browser kernel, writes JSON on stdout. No DOM. Used by parity.py. */
"use strict";
const K = require("./kernel.js");
const job = JSON.parse(require("fs").readFileSync(0, "utf8"));
const ST = (t) => { const [n, s, k] = t; return K.state(BigInt(n), s, BigInt(k)); };
const T = (st) => K.stateText(st);
const out = { table: K.table(), sha: job.sha.map((x) => K.sha256(x)), states: [], rejects: [], traces: [] };
const same = (a, b) => K.eq(a, b);
for (const raw of job.states) {
  const st = ST(raw), p = K.parts(st);
  const bytes = K.canonicalBytes(st), gl = K.glyph(st), al = K.algebra(st), co = K.colour(st), la = K.language(st), ge = K.geometry(st), gc = K.geometryCrt(st);
  const dec = [K.decodeBytes(bytes), K.decodeGlyph(gl), K.decodeAlgebra(al), K.decodeLanguage(la)].every((x) => same(x, st));
  const g1 = K.decodeGeometry(ge), c1 = K.decodeColour(co), g2 = K.decodeGeometryCrt(gc);
  const decPart = g1[0] === p.u && g1[1] === p.uRef && c1[0] === p.u && c1[1] === p.d && g2[0] === p.u && g2[1] === p.uRef;
  const A = K.crtFromRow(p.u), ARef = K.crtFromRow(p.uRef);
  const ops = {
    tm1: T(K.turn(st, -1n)), t1: T(K.turn(st, 1n)), t2: T(K.turn(st, 2n)), mir: T(K.mirror(st)), corr: T(K.corr(st)),
    e1: T(K.endure(st, 1n)), em1: T(K.endure(st, -1n)),
    r0: T(K.relocate(st, 0)), r1: T(K.relocate(st, 137)), r2: T(K.relocate(st, 411)), r3: T(K.relocate(st, 547)), r4: T(K.relocate(st, (p.u + 274) % 548)),
  };
  const R = (x, j) => K.turn(x, BigInt(j)), M = K.mirror, C = K.corr, E = (x, m) => K.endure(x, BigInt(m));
  const flags = [
    same(M(M(st)), st),
    [-1, 1, 2, 3].every((j) => same(M(R(M(st), j)), R(st, -j))),
    same(C(st), R(st, -st.k)),
    same(C(C(st)), C(st)),
    same(R(R(st, 1), -1), st),
    K.parts(R(st, 1)).u === (p.u + 137) % 548 && K.parts(M(st)).u === (548 - p.u) % 548,
    K.parts(E(st, 1)).u === p.u && K.parts(E(st, 1)).c === p.c + 1n && K.parts(E(st, 1)).uRef === p.uRef,
    same(M(E(M(st), 1)), E(st, -1)),
    same(E(R(st, 1), 1), R(E(st, 1), 1)) && same(C(E(st, 1)), E(C(st), 1)),
    K.parts(C(st)).u === p.uRef && K.parts(C(st)).d === 0,
    K.crtFromRow(p.u) === (p.u + 137 * ((-(p.u % 137) % 4 + 4) % 4)) % 548,
    K.rowFromCrt(A) === p.u && K.piFrame((p.u + 274) % 548) === K.piFrame(p.u),
  ];
  out.states.push({ bytes, algebra: al, language: la, colour: co, glyph: K.sha256(gl), geometry: K.sha256(ge), geometryCrt: K.sha256(gc),
    u: p.u, uRef: p.uRef, A, ARef, pi: K.piFrame(p.u), c: String(p.c), ops, dec, decPart, flags: flags.map((b) => (b ? 1 : 0)).join("") });
}
const DEC = { bytes: K.decodeBytes, glyph: K.decodeGlyph, algebra: K.decodeAlgebra, colour: K.decodeColour, language: K.decodeLanguage, geometry: K.decodeGeometry };
for (const [reader, text] of job.rejects) {
  try { const r = DEC[reader](text); out.rejects.push(Array.isArray(r) ? "accept " + r.join(",") : "accept " + K.stateText(r)); } catch (e) { out.rejects.push("reject"); }
}
for (const tr0 of job.traces) {
  let tr = K.traceNew(ST(tr0.start));
  for (const [op, arg] of tr0.steps) tr = K.traceStep(tr, op, arg === null ? undefined : (op === "relocate" ? arg : BigInt(arg)));
  const ex = K.traceExport(tr);
  out.traces.push({ export: ex, head: K.stateText(tr.head), replay: K.stateText(K.traceImport(ex).head), statuses: tr.entries.map((e) => e.status) });
}
process.stdout.write(JSON.stringify(out));
