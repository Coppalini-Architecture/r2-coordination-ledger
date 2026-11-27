/* PHASE-IUI kernel 001: pure, DOM-free port of PHASE-CARRIER-001 (SL-0010), the CRT adapter (SL-0012),
 * the turn representation (SL-0013) and the return flow (SL-0014), plus typed operators on the state (n, s, k).
 * Naming: s is the 137-sector (field `a` in SL-0010); q is the quarter phase (field `p`); u = 137 q + s; A is the CRT address.
 * Exact integers only. n and k are BigInt (unbounded lift, as in Python); s, q, u, A are Numbers.
 * Declared operators (new here, parity-tested against an independent Python reference):
 *   turn(j):   (n, s, k) -> (n + j, s, k + j)        current advances j quarters, reference fixed; tick u -> u + 137 j
 *   mirror:    (n, s, k) -> (-n - [s != 0], (137 - s) mod 137, -k)   the lift of u -> -u; reverses the turn
 *   corr:      (n, s, k) -> (n - k, s, 0)              the return; equals turn(-k)
 *   endure(m): (n, s, k) -> (n + 4 m, s, k)            holds the visible tick, advances the lift c by m
 *   relocate(u'): c and k kept, (q, s) set from the tick u'
 * UMD: module.exports in node, globalThis.PhaseKernel in a page. */
(function (root, factory) {
  const K = factory();
  if (typeof module === "object" && module.exports) module.exports = K; else root.PhaseKernel = K;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const SCHEMA = "R2-PHASE-CARRIER/001", N_ADDR = 137, N_TICK = 548, RADIUS = 1000, PALETTE = 1, LEXICON = 1;
  const QUARTERS = ["north", "east", "south", "west"];
  const C1_POWERS = [[[1, 0], [0, 1]], [[0, -1], [1, 0]], [[-1, 0], [0, -1]], [[0, 1], [-1, 0]]];
  const INT = "(0|-?[1-9][0-9]*)";
  const fail = (m) => { throw new Error(m); };
  const big = (x) => (typeof x === "bigint" ? x : fail("lift must be BigInt"));
  const fdiv = (a, b) => { const q = a / b; return (a % b !== 0n && (a < 0n) !== (b < 0n)) ? q - 1n : q; };
  const fmod = (a, b) => a - fdiv(a, b) * b;
  const mod = (a, b) => ((a % b) + b) % b;

  function state(n, s, k) {
    big(n); big(k);
    if (!Number.isInteger(s) || s < 0 || s >= N_ADDR) fail("s out of range 0..136");
    return Object.freeze({ n, s, k });
  }
  const parts = (st) => {
    const c = fdiv(st.n, 4n), q = Number(fmod(st.n, 4n)), nRef = st.n - st.k;
    const cRef = fdiv(nRef, 4n), qRef = Number(fmod(nRef, 4n)), r = Number(fmod(st.k, 4n));
    return { c, q, u: N_ADDR * q + st.s, nRef, cRef, qRef, uRef: N_ADDR * qRef + st.s, d: Math.min(r, 4 - r) };
  };
  const eq = (a, b) => a.n === b.n && a.s === b.s && a.k === b.k;
  const pad3 = (x) => String(x).padStart(3, "0");

  /* canonical bytes */
  function canonicalBytes(st) { return `${SCHEMA} n=${st.n} a=${pad3(st.s)} k=${st.k} palette=${PALETTE} lexicon=${LEXICON}\n`; }
  function decodeBytes(text) {
    if (!/^[\x00-\x7f]*$/.test(text)) fail("canonical bytes rejected");
    const m = new RegExp(`^${SCHEMA.replace("/", "\\/")} n=${INT} a=([0-9]{3}) k=${INT} palette=${PALETTE} lexicon=${LEXICON}\\n$`).exec(text);
    if (!m) fail("canonical bytes rejected");
    return state(BigInt(m[1]), parseInt(m[2], 10), BigInt(m[3]));
  }

  /* coordinate table: 1000 (cos, sin)(2 pi t / 548), BigInt Taylor series, round half even */
  const PI_DIGITS = "31415926535897932384626433832795028841971693993751058209749445923078164062862";
  const SC = 10n ** 90n, PI_S = BigInt(PI_DIGITS) * 10n ** 14n;     // pi scaled by 1e90 (76 given decimals, zero padded)
  let TABLE = null;
  function table() {
    if (TABLE) return TABLE;
    const out = [];
    const rhe = (v) => { const f = fdiv(v, SC), rem = v - f * SC; return Number(2n * rem > SC || (2n * rem === SC && (f & 1n) === 1n) ? f + 1n : f); };
    for (let t = 0; t < N_TICK; t++) {
      const th = (PI_S * BigInt(t)) / 274n;
      let cos = 0n, sin = 0n, tc = SC, ts = th;
      for (let m = 0n; m < 90n; m++) {
        cos += tc; sin += ts;
        tc = -((tc * th) / SC * th) / SC / ((2n * m + 1n) * (2n * m + 2n));
        ts = -((ts * th) / SC * th) / SC / ((2n * m + 2n) * (2n * m + 3n));
      }
      out.push(Object.freeze([rhe(1000n * cos), rhe(1000n * sin)]));
    }
    return (TABLE = Object.freeze(out));
  }

  /* glyph */
  function glyph(st) {
    const p = parts(st), rows = [0, 1, 2, 3].map(() => Array(N_ADDR).fill("."));
    rows[p.qRef][st.s] = "o"; rows[p.q][st.s] = p.q === p.qRef ? "@" : "#";
    return ["R2-GLYPH/1", ...rows.map((r) => r.join("")), `c=${p.c} c_ref=${p.cRef}`].join("\n") + "\n";
  }
  function decodeGlyph(text) {
    const L = text.split("\n");
    if (L.length !== 7 || L[6] !== "" || L[0] !== "R2-GLYPH/1") fail("glyph frame rejected");
    const cur = [], ref = [];
    for (let p = 0; p < 4; p++) {
      const row = L[1 + p];
      if (row.length !== N_ADDR || /[^.o#@]/.test(row)) fail("glyph row rejected");
      for (let a = 0; a < N_ADDR; a++) { if ("#@".includes(row[a])) cur.push([p, a]); if ("o@".includes(row[a])) ref.push([p, a]); }
    }
    const m = new RegExp(`^c=${INT} c_ref=${INT}$`).exec(L[5]);
    if (cur.length !== 1 || ref.length !== 1 || cur[0][1] !== ref[0][1] || !m) fail("glyph cells rejected");
    const n = 4n * BigInt(m[1]) + BigInt(cur[0][0]), nRef = 4n * BigInt(m[2]) + BigInt(ref[0][0]);
    return state(n, cur[0][1], n - nRef);
  }

  /* algebra */
  const matText = (m) => `[[${m[0][0]},${m[0][1]}],[${m[1][0]},${m[1][1]}]]`;
  function algebra(st) { const p = parts(st); return `n=${st.n} c=${p.c} p=${p.q} a=${pad3(st.s)} t=${p.u} k=${st.k} C1^k=${matText(C1_POWERS[Number(fmod(st.k, 4n))])}`; }
  function decodeAlgebra(text) {
    const m = new RegExp(`^n=${INT} c=${INT} p=([0-3]) a=([0-9]{3}) t=(0|[1-9][0-9]*) k=${INT} C1\\^k=(\\[\\[[-0-9,\\[\\]]+)$`).exec(text);
    if (!m) fail("algebra row rejected");
    const n = BigInt(m[1]), c = BigInt(m[2]), p = parseInt(m[3], 10), a = parseInt(m[4], 10), t = parseInt(m[5], 10), k = BigInt(m[6]);
    if (n !== 4n * c + BigInt(p) || t !== N_ADDR * p + a || m[7] !== matText(C1_POWERS[Number(fmod(k, 4n))])) fail("algebra row inconsistent");
    return state(n, a, k);
  }

  /* geometry (row ticks, or CRT addresses through the same drawing) */
  function geometryFromTicks(t, tRef) {
    const T = table(), [x, y] = T[t], [xr, yr] = T[tRef];
    return [
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1100 -1100 2200 2200" data-schema="${SCHEMA}">`,
      `<circle cx="0" cy="0" r="${RADIUS}" fill="none" stroke="black"/>`,
      `<line x1="${xr}" y1="${-yr}" x2="${x}" y2="${-y}" stroke="black"/>`,
      `<circle cx="${xr}" cy="${-yr}" r="12" fill="none" stroke="black"/>`,
      `<circle cx="${x}" cy="${-y}" r="12" fill="black"/>`,
      "</svg>",
    ].join("\n") + "\n";
  }
  const geometry = (st) => { const p = parts(st); return geometryFromTicks(p.u, p.uRef); };
  let INDEX = null;
  function decodeGeometry(text) {
    const m = new RegExp(`<line x1="${INT}" y1="${INT}" x2="${INT}" y2="${INT}" stroke="black"/>`).exec(text);
    if (!m) fail("geometry payload rejected");
    if (!INDEX) { INDEX = new Map(); table().forEach(([x, y], t) => INDEX.set(x + "," + y, t)); }
    const xr = +m[1], yr = -m[2], x = +m[3], y = -m[4];
    if (!INDEX.has(x + "," + y) || !INDEX.has(xr + "," + yr)) fail("geometry point not in table");
    const t = INDEX.get(x + "," + y), tRef = INDEX.get(xr + "," + yr);
    if (text !== geometryFromTicks(t, tRef)) fail("geometry payload not canonical");
    return [t, tRef];
  }

  /* colour */
  function hueMilli(t) {
    const num = 90000 * t, q = Math.floor(num / N_ADDR), r = num - q * N_ADDR;
    return 2 * r > N_ADDR || (2 * r === N_ADDR && q % 2 === 1) ? q + 1 : q;
  }
  function colourFrom(t, d) { const h = hueMilli(t); return `oklch(0.${pad3(900 - 150 * d)} 0.${pad3(40 * d)} ${Math.floor(h / 1000)}.${pad3(h % 1000)})`; }
  const colour = (st) => { const p = parts(st); return colourFrom(p.u, p.d); };
  function decodeColour(text) {
    const m = /^oklch\(0\.([0-9]{3}) 0\.([0-9]{3}) ([0-9]{1,3})\.([0-9]{3})\)$/.exec(text);
    if (!m) fail("colour payload rejected");
    const chroma = parseInt(m[2], 10), d = Math.floor(chroma / 40), hh = parseInt(m[3] + m[4], 10);
    const num = hh * N_ADDR, q = Math.floor(num / 90000), r = num - q * 90000;
    const t = 2 * r > 90000 || (2 * r === 90000 && q % 2 === 1) ? q + 1 : q;      // half-even, as Python round
    if (chroma % 40 || ![0, 1, 2].includes(d) || t < 0 || t >= N_TICK || text !== colourFrom(t, d)) fail("colour payload not canonical");
    return [t, d];
  }

  /* language */
  const itok = (x) => (x < 0n ? "minus " : "") + (x < 0n ? -x : x).toString();
  function language(st) { const p = parts(st); return `carry ${itok(p.c)} quarter ${QUARTERS[p.q]} address ${pad3(st.s)} turn ${itok(st.k)}.`; }
  function decodeLanguage(text) {
    const m = /^carry (minus )?(0|[1-9][0-9]*) quarter (north|east|south|west) address ([0-9]{3}) turn (minus )?(0|[1-9][0-9]*)\.$/.exec(text);
    if (!m || (m[1] && m[2] === "0") || (m[5] && m[6] === "0")) fail("sentence rejected");
    const c = m[1] ? -BigInt(m[2]) : BigInt(m[2]), k = m[5] ? -BigInt(m[6]) : BigInt(m[6]);
    return state(4n * c + BigInt(QUARTERS.indexOf(m[3])), parseInt(m[4], 10), k);
  }

  /* CRT adapter and pi-frame (SL-0012, SL-0014) */
  const checkTick = (u, name) => { if (!Number.isInteger(u) || u < 0 || u >= N_TICK) fail(name + " out of range"); return u; };
  const crtFromQS = (q, s) => { if (!Number.isInteger(q) || q < 0 || q > 3 || !Number.isInteger(s) || s < 0 || s >= N_ADDR) fail("q or s out of range"); return s + N_ADDR * mod(q - s, 4); };
  const qsFromRow = (u) => { checkTick(u, "u"); return [Math.floor(u / N_ADDR), u % N_ADDR]; };
  const qsFromCrt = (A) => { checkTick(A, "A"); return [A % 4, A % N_ADDR]; };
  const crtFromRow = (u) => crtFromQS(...qsFromRow(u));
  const rowFromCrt = (A) => { const [q, s] = qsFromCrt(A); return N_ADDR * q + s; };
  const piFrame = (u) => checkTick(u, "u") % 274;
  const geometryCrt = (st) => { const p = parts(st); return geometryFromTicks(crtFromRow(p.u), crtFromRow(p.uRef)); };
  const decodeGeometryCrt = (text) => { const [A, ARef] = decodeGeometry(text); return [rowFromCrt(A), rowFromCrt(ARef)]; };

  /* typed operators */
  const turn = (st, j) => state(st.n + big(j), st.s, st.k + j);
  const mirror = (st) => state(-st.n - (st.s !== 0 ? 1n : 0n), (N_ADDR - st.s) % N_ADDR, -st.k);
  const corr = (st) => state(st.n - st.k, st.s, 0n);
  const endure = (st, m) => state(st.n + 4n * big(m), st.s, st.k);
  const relocate = (st, u) => { const [q, s] = qsFromRow(u); return state(4n * fdiv(st.n, 4n) + BigInt(q), s, st.k); };
  const OPS = {
    turn: { apply: (st, a) => turn(st, a), inverse: (before, a) => ({ op: "turn", arg: -a }) },
    mirror: { apply: (st) => mirror(st), inverse: () => ({ op: "mirror", arg: null }) },
    corr: { apply: (st) => corr(st), inverse: (before) => ({ op: "turn", arg: before.k }) },
    endure: { apply: (st, a) => endure(st, a), inverse: (before, a) => ({ op: "endure", arg: -a }) },
    relocate: { apply: (st, a) => relocate(st, a), inverse: (before) => ({ op: "relocate", arg: parts(before).u }) },
  };
  function apply(st, op, arg) { const o = OPS[op] || fail("unknown operator"); return o.apply(st, arg); }

  /* append-only trace: before -> operator -> after -> inverse check -> receipt line */
  const sha256 = (function () {
    const K = new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
    const rr = (x, n) => (x >>> n) | (x << (32 - n));
    return function (str) {
      const b = []; for (const ch of str) { let c = ch.codePointAt(0); if (c < 0x80) b.push(c); else if (c < 0x800) b.push(0xc0 | c >> 6, 0x80 | c & 63); else if (c < 0x10000) b.push(0xe0 | c >> 12, 0x80 | c >> 6 & 63, 0x80 | c & 63); else b.push(0xf0 | c >> 18, 0x80 | c >> 12 & 63, 0x80 | c >> 6 & 63, 0x80 | c & 63); }
      const bl = b.length; b.push(0x80); while (b.length % 64 !== 56) b.push(0);
      const hi = Math.floor(bl * 8 / 4294967296), lo = (bl * 8) >>> 0; b.push(hi >>> 24, hi >>> 16 & 255, hi >>> 8 & 255, hi & 255, lo >>> 24, lo >>> 16 & 255, lo >>> 8 & 255, lo & 255);
      let h = new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
      const w = new Uint32Array(64);
      for (let i = 0; i < b.length; i += 64) {
        for (let j = 0; j < 16; j++) w[j] = (b[i + 4 * j] << 24) | (b[i + 4 * j + 1] << 16) | (b[i + 4 * j + 2] << 8) | b[i + 4 * j + 3];
        for (let j = 16; j < 64; j++) { const s0 = rr(w[j-15], 7) ^ rr(w[j-15], 18) ^ (w[j-15] >>> 3), s1 = rr(w[j-2], 17) ^ rr(w[j-2], 19) ^ (w[j-2] >>> 10); w[j] = (w[j-16] + s0 + w[j-7] + s1) | 0; }
        let [a, bb, c, d, e, f, g, hh] = h;
        for (let j = 0; j < 64; j++) {
          const S1 = rr(e, 6) ^ rr(e, 11) ^ rr(e, 25), ch = (e & f) ^ (~e & g), t1 = (hh + S1 + ch + K[j] + w[j]) | 0;
          const S0 = rr(a, 2) ^ rr(a, 13) ^ rr(a, 22), mj = (a & bb) ^ (a & c) ^ (bb & c), t2 = (S0 + mj) | 0;
          hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = bb; bb = a; a = (t1 + t2) | 0;
        }
        h = new Uint32Array([h[0] + a, h[1] + bb, h[2] + c, h[3] + d, h[4] + e, h[5] + f, h[6] + g, h[7] + hh]);
      }
      return Array.from(h, (x) => x.toString(16).padStart(8, "0")).join("");
    };
  })();

  const stateText = (st) => `${st.n},${pad3(st.s)},${st.k}`;
  function traceNew(st) { return Object.freeze({ start: st, entries: Object.freeze([]), head: st }); }
  function traceStep(tr, op, arg) {
    const before = tr.head;
    let after, status, rejected = null;
    try { after = apply(before, op, arg); } catch (e) { rejected = e.message; }
    if (rejected !== null) {
      const e = { i: tr.entries.length, before: stateText(before), op, arg: arg === undefined || arg === null ? null : String(arg), after: null, status: "REJECTED: " + rejected };
      return Object.freeze({ start: tr.start, head: before, entries: Object.freeze([...tr.entries, Object.freeze({ ...e, receipt: sha256(JSON.stringify(e)) })]) });
    }
    const inv = OPS[op].inverse(before, arg);
    const back = apply(after, inv.op, inv.arg);
    status = eq(back, before) ? "INVERSE OK" : "INVERSE MISMATCH";
    const e = { i: tr.entries.length, before: stateText(before), op, arg: arg === undefined || arg === null ? null : String(arg), after: stateText(after), status };
    return Object.freeze({ start: tr.start, head: after, entries: Object.freeze([...tr.entries, Object.freeze({ ...e, receipt: sha256(JSON.stringify(e)) })]) });
  }
  function traceExport(tr) {
    const body = { schema: "R2-IUI-TRACE/1", carrier: SCHEMA, start: stateText(tr.start), entries: tr.entries, head: stateText(tr.head) };
    return JSON.stringify({ ...body, sha256: sha256(JSON.stringify(body)) });
  }
  function traceImport(text) {
    const o = JSON.parse(text), { sha256: h, ...body } = o;
    if (body.schema !== "R2-IUI-TRACE/1" || sha256(JSON.stringify(body)) !== h) fail("trace digest mismatch");
    const parse = (t) => { const m = /^(0|-?[1-9][0-9]*),([0-9]{3}),(0|-?[1-9][0-9]*)$/.exec(t); if (!m) fail("trace state rejected"); return state(BigInt(m[1]), parseInt(m[2], 10), BigInt(m[3])); };
    let tr = traceNew(parse(body.start));
    for (const e of body.entries) {
      const arg = e.arg === null ? undefined : (e.op === "relocate" ? parseInt(e.arg, 10) : BigInt(e.arg));
      tr = traceStep(tr, e.op, arg);
      const got = tr.entries[tr.entries.length - 1];
      if (got.after !== e.after || got.status !== e.status || got.receipt !== e.receipt) fail("trace replay mismatch at " + e.i);
    }
    if (stateText(tr.head) !== body.head) fail("trace head mismatch");
    return tr;
  }

  return { SCHEMA, N_ADDR, N_TICK, state, parts, eq, stateText, canonicalBytes, decodeBytes, table, glyph, decodeGlyph, algebra, decodeAlgebra,
    geometryFromTicks, geometry, decodeGeometry, colourFrom, colour, decodeColour, language, decodeLanguage,
    crtFromQS, qsFromRow, qsFromCrt, crtFromRow, rowFromCrt, piFrame, geometryCrt, decodeGeometryCrt,
    turn, mirror, corr, endure, relocate, OPS, apply, sha256, traceNew, traceStep, traceExport, traceImport };
});
