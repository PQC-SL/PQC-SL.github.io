// Lattice Quest core. Integer-only and deterministic: every port in this repo
// must reproduce spec/vectors.json exactly. TOY MATHS FOR TEACHING, NOT SECURITY.
import spec from './spec.js';

export { spec };

/** mulberry32. Predictable on purpose; never use it for keys. */
export class Rng {
  constructor(seed) { this.state = seed >>> 0; }
  next() {
    this.state = (this.state + 0x6d2b79f5) >>> 0;
    let t = this.state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t = (t ^ (t + Math.imul(t ^ (t >>> 7), t | 61))) >>> 0;
    return (t ^ (t >>> 14)) >>> 0;
  }
  int(n) { return this.next() % n; }
}

const SKEW = [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2]];

/** Closest-vector puzzle. Level 0 hands you the good (private) basis; 1-5 skew it. */
export function puzzle(seed, level) {
  if (!Number.isInteger(level) || level < 0 || level > 5) throw new RangeError('level must be 0 to 5');
  const r = new Rng((seed ^ Math.imul(level, 0x9e3779b1)) >>> 0);
  const u = 4 + r.int(3), v = 4 + r.int(3), s1 = r.int(3) - 1, s2 = r.int(3) - 1;
  const sign = r.int(2) ? 1 : -1;
  const g1 = [u, s1], g2 = [s2, v];
  const k = SKEW[level][0] * sign, m = SKEW[level][1] * sign;
  const b1 = [g1[0] + k * g2[0], g1[1] + k * g2[1]];
  const b2 = [g2[0] + m * b1[0], g2[1] + m * b1[1]];
  let x = r.int(5) - 2;
  const y = r.int(5) - 2;
  if (x === 0 && y === 0) x = 2;
  const e = [r.int(3) - 1, r.int(3) - 1];
  const point = [x * g1[0] + y * g2[0], x * g1[1] + y * g2[1]];
  const a = x * (1 + k * m) - y * m, b = y - x * k;
  return {
    seed: seed >>> 0, level, good: [g1, g2], basis: [b1, b2],
    target: [point[0] + e[0], point[1] + e[1]], point,
    solution: [a + 0, b + 0], par: Math.abs(a) + Math.abs(b),
  };
}

/** Where a steps of basis[0] and b steps of basis[1] land, and squared distance to the target. */
export function walk(p, a, b) {
  const [f, g] = p.basis;
  const at = [a * f[0] + b * g[0], a * f[1] + b * g[1]];
  const dx = at[0] - p.target[0], dy = at[1] - p.target[1];
  return { at, distance2: dx * dx + dy * dy, solved: at[0] === p.point[0] && at[1] === p.point[1] };
}

/** The puzzle everyone gets on a date ("YYYY-MM-DD"), in every language. */
export function daily(date) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) throw new RangeError('date must be YYYY-MM-DD');
  return puzzle(Number(date.replaceAll('-', '')), 3);
}

const mod = (a, q) => ((a % q) + q) % q;

/** Toy learning-with-errors key: b = A*s + e (mod q). */
export function keygen(rng, { n = 4, q = 97, m = 12, noise = 1 } = {}) {
  const s = Array.from({ length: n }, () => rng.int(q));
  const A = [], b = [];
  for (let i = 0; i < m; i++) {
    const row = Array.from({ length: n }, () => rng.int(q));
    const e = rng.int(2 * noise + 1) - noise;
    A.push(row);
    b.push(mod(row.reduce((t, c, j) => t + c * s[j], e), q));
  }
  return { q, s, A, b };
}

export function encryptBit(rng, { q, A, b }, bit) {
  const u = A[0].map(() => 0);
  let v = bit ? Math.floor(q / 2) : 0;
  for (let i = 0; i < A.length; i++) {
    if (!rng.int(2)) continue;
    A[i].forEach((c, j) => { u[j] = (u[j] + c) % q; });
    v = (v + b[i]) % q;
  }
  return { u, v };
}

/** raw sits near 0 for a 0 bit and near q/2 for a 1 bit. */
export function decryptBit({ q, s }, { u, v }) {
  const raw = mod(v - u.reduce((t, c, j) => t + c * s[j], 0), q);
  return { raw, bit: 4 * raw > q && 4 * raw < 3 * q ? 1 : 0 };
}

/** Mosca's inequality: act now if secrecy years + migration years > years until codes fall. */
export function mosca(secrecy, migration, threat) {
  const gap = secrecy + migration - threat;
  return { atRisk: gap > 0, gap };
}

export function lookup(name) {
  const key = name.trim().toLowerCase();
  return spec.algorithms.find((a) => a.id === key || a.name.toLowerCase() === key) ?? null;
}

const rules = spec.rules.map((r) => ({ ...r, re: new RegExp(r.pattern, 'i') }));
const hybrid = new RegExp(spec.hybrid, 'i');

/** Flag lines that mention public-key algorithms due for replacement. A text match, not proof of use. */
export function scan(text) {
  const out = [];
  text.split(/\r?\n/).forEach((line, i) => {
    const isHybrid = hybrid.test(line);
    for (const r of rules) {
      if (!r.re.test(line) || (r.hybridOk && isHybrid)) continue;
      out.push({ line: i + 1, rule: r.id, use: lookup(r.algorithm).use });
    }
  });
  return out;
}
