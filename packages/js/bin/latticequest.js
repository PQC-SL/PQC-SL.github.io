#!/usr/bin/env node
import { createInterface } from 'node:readline';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import * as lq from '../src/core.js';

const HELP = `Lattice Quest ${lq.spec.version}

  latticequest play [level 0-5]        find the hidden lattice point
  latticequest daily                   today's puzzle, the same in every language
  latticequest scan <path>             list lines naming algorithms due for replacement
  latticequest check <algorithm>       is this algorithm staying or going?
  latticequest mosca <secret> <move> <threat>   years; should you act now?
  latticequest demo                    a real ML-KEM-768 and ML-DSA-65 run
`;
const fail = (m) => { console.error(m); process.exit(2); };

async function play(p) {
  console.log(`Find the lattice point nearest the target (${p.target}).
Step A = (${p.basis[0]})   Step B = (${p.basis[1]})
Type how many of each to take, such as: 2 -1. Type q to give up.`);
  const rl = createInterface({ input: process.stdin });
  let tries = 0;
  process.stdout.write('> ');
  for await (const line of rl) {
    if (line.trim() === 'q') { rl.close(); break; }
    const m = line.trim().match(/^(-?\d+)[\s,]+(-?\d+)$/);
    if (m) {
      tries++;
      const w = lq.walk(p, +m[1], +m[2]);
      if (w.solved) { console.log(`Solved in ${tries} ${tries === 1 ? 'try' : 'tries'}. In 2 dimensions that is a puzzle; ML-KEM-768 hides its secret in hundreds.`); rl.close(); return; }
      console.log(`You are at (${w.at}), squared distance ${w.distance2}.`);
    } else console.log('Two whole numbers, please, such as: 2 -1');
    process.stdout.write('> ');
  }
  console.log(`The answer was ${p.solution.join(' ')}.`);
}

const SKIP = new Set(['node_modules', '.git', 'target', 'vendor', 'dist', '.venv', '__pycache__']);
function* files(path) {
  if (!statSync(path).isDirectory()) { yield path; return; }
  for (const e of readdirSync(path, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const full = join(path, e.name);
    if (e.isDirectory()) yield* files(full);
    else if (e.isFile() && statSync(full).size <= 1_000_000) yield full;
  }
}

function scan(path) {
  let n = 0;
  for (const f of files(path)) {
    const text = readFileSync(f, 'utf8');
    if (text.includes('\0')) continue;
    for (const h of lq.scan(text)) { n++; console.log(`${f}:${h.line}: ${h.rule} -> ${h.use}`); }
  }
  console.log(`${n} line${n === 1 ? '' : 's'} to review. This matches text; confirm each one before changing it.`);
  process.exitCode = n ? 1 : 0;
}

async function demo() {
  const { ml_kem768: kem, ml_dsa65: dsa } = await import('../src/real.js');
  const k = kem.keygen(), c = kem.encapsulate(k.publicKey), got = kem.decapsulate(c.cipherText, k.secretKey);
  console.log(`ML-KEM-768: public key ${k.publicKey.length} bytes, ciphertext ${c.cipherText.length} bytes, secrets match: ${Buffer.from(got).equals(Buffer.from(c.sharedSecret))}`);
  const d = dsa.keygen(), msg = new TextEncoder().encode('hello'), sig = dsa.sign(msg, d.secretKey);
  console.log(`ML-DSA-65: signature ${sig.length} bytes, valid: ${dsa.verify(sig, msg, d.publicKey)}`);
}

const [cmd, ...args] = process.argv.slice(2);
const now = new Date();
const today = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map((v) => String(v).padStart(2, '0')).join('-');
try {
  if (cmd === 'play') await play(lq.puzzle(Math.floor(Math.random() * 2 ** 32), Number(args[0] ?? 1)));
  else if (cmd === 'daily') await play(lq.daily(today));
  else if (cmd === 'scan' && args[0]) scan(args[0]);
  else if (cmd === 'check' && args[0]) {
    const a = lq.lookup(args.join(' ')) ?? fail(`Unknown. Try: ${lq.spec.algorithms.map((x) => x.id).join(', ')}`);
    console.log(`${a.name}: ${a.verdict}. ${a.why}\nUse: ${a.use}`);
  } else if (cmd === 'mosca' && args.length === 3 && args.every((v) => v !== '' && Number.isFinite(+v))) {
    const m = lq.mosca(...args.map(Number));
    console.log(m.atRisk ? `Act now: exposed for ${m.gap} years.` : `Not yet exposed: ${-m.gap} years to spare.`);
  } else if (cmd === 'demo') await demo();
  else { console.log(HELP); process.exitCode = cmd && !['help', '--help', '-h'].includes(cmd) ? 2 : 0; }
} catch (e) { fail(e.message); }
