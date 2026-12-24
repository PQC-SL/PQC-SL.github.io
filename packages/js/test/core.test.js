import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as lq from '../src/core.js';
import { ml_kem768 as kem, ml_dsa65 as dsa } from '../src/real.js';

const V = JSON.parse(readFileSync(new URL('../../../spec/vectors.json', import.meta.url)));

test('shared vectors', () => {
  const r = new lq.Rng(V.rng.seed);
  assert.deepEqual(V.rng.out.map(() => r.next()), V.rng.out);
  for (const p of V.puzzles) assert.deepEqual(lq.puzzle(p.seed, p.level), p);
  assert.deepEqual(lq.daily(V.daily.date), V.daily.puzzle);
  for (const s of V.scan) assert.deepEqual(lq.scan(s.text).map((h) => [h.line, h.rule]), s.hits, s.text);
  const g = new lq.Rng(V.lwe.seed), key = lq.keygen(g);
  assert.deepEqual(key, V.lwe.key);
  assert.deepEqual(V.lwe.bits.map((b) => lq.decryptBit(key, lq.encryptBit(g, key, b)).raw), V.lwe.raw);
});

test('the solution is the unique closest lattice point', () => {
  for (let seed = 0; seed < 400; seed++) for (let level = 0; level < 6; level++) {
    const p = lq.puzzle(seed, level), best = lq.walk(p, ...p.solution);
    assert.ok(best.solved);
    for (let i = -7; i <= 7; i++) for (let j = -7; j <= 7; j++) {
      const x = i * p.good[0][0] + j * p.good[1][0], y = i * p.good[0][1] + j * p.good[1][1];
      if (x === p.point[0] && y === p.point[1]) continue;
      assert.ok((x - p.target[0]) ** 2 + (y - p.target[1]) ** 2 > best.distance2);
    }
  }
});

test('toy encryption always round-trips at default noise', () => {
  const g = new lq.Rng(9);
  for (let i = 0; i < 300; i++) { const k = lq.keygen(g), b = i % 2; assert.equal(lq.decryptBit(k, lq.encryptBit(g, k, b)).bit, b); }
});

test('real ML-KEM and ML-DSA', () => {
  const k = kem.keygen(), c = kem.encapsulate(k.publicKey);
  assert.deepEqual([k.publicKey.length, c.cipherText.length], [1184, 1088]);
  assert.deepEqual(kem.decapsulate(c.cipherText, k.secretKey), c.sharedSecret);
  const bad = c.cipherText.slice(); bad[0] ^= 1;
  assert.notDeepEqual(kem.decapsulate(bad, k.secretKey), c.sharedSecret);
  const d = dsa.keygen(), s = dsa.sign(new Uint8Array([1]), d.secretKey);
  assert.equal(s.length, 3309);
  assert.ok(!dsa.verify(s, new Uint8Array([2]), d.publicKey));
});
