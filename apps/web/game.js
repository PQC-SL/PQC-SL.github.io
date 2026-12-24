'use strict';
{
const $ = (s, r = document) => r.querySelector(s);
const SAVE = 'latticequest:v1';
let save = { gems: {}, daily: {} };
try { const s = JSON.parse(localStorage.getItem(SAVE)); if (s && s.gems) save = { gems: s.gems, daily: s.daily || {} }; } catch { /* private mode */ }
const store = () => { try { localStorage.setItem(SAVE, JSON.stringify(save)); } catch { /* private mode */ } };
const gems = (n) => `<span class="gems" role="img" aria-label="${n} of 3 crystals">${[1, 2, 3].map((i) => `<img src="art/${i <= n ? 'gem' : 'gemoff'}.webp" alt="" width="30" height="30">`).join('')}</span>`;
const say = (root, text, tone = '') => { const e = $('.say', root); e.textContent = text; e.className = `say ${tone}`; };
const byMistakes = (n) => (n === 0 ? 3 : n <= 2 ? 2 : 1);
const shuffle = (a) => { a = [...a]; for (let i = a.length; i > 1;) { const j = Math.floor(Math.random() * i--); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const wait = () => new Promise((r) => setTimeout(r, 30));

/* ---------- lattice board, shared by chamber 2 and the daily puzzle ---------- */
function board(root, p, { good, onSolved }) {
  let a = 0, b = 0, moves = 0, trail = [[0, 0]], history = [], over = false;
  const [f, g] = p.basis;
  const steps = [[1, 0, f, 1], [-1, 0, f, -1], [0, 1, g, 1], [0, -1, g, -1]];
  const arrow = ([x, y], s) => { const l = 24 / Math.hypot(x, y), X = x * l * s, Y = -y * l * s; return `<svg viewBox="-30 -30 60 60" aria-hidden="true"><g stroke="#3b0d1b" stroke-width="6" stroke-linecap="round" fill="none"><path d="M${-X * .8} ${-Y * .8}L${X} ${Y}"/><path d="M${X - X * .5 - Y * .4} ${Y - Y * .5 + X * .4}L${X} ${Y}L${X - X * .5 + Y * .4} ${Y - Y * .5 - X * .4}"/></g></svg>`; };
  root.innerHTML = `<div class="two"><svg class="board" role="img" aria-label="Lattice board"></svg><div><p><b>${good ? 'These are the private steps: short and almost square.' : 'These are the public steps: long and nearly parallel.'}</b> Land on the crystal nearest the letter.</p><div class="pads">${steps.map(([, , v, s], i) => `<button class="alt" data-i="${i}" aria-label="Step ${v[0] * s} across, ${v[1] * s} up">${arrow(v, s)}<span>${v[0] * s}, ${v[1] * s}</span></button>`).join('')}</div><div class="row"><button class="alt" data-do="undo">Undo</button><button class="alt" data-do="reset">Start over</button><button class="alt" data-do="hint">Hint</button></div><p class="say" aria-live="polite"></p></div></div>`;
  const svg = $('.board', root);
  const pos = () => LQ.walk(p, a, b);
  function draw() {
    const at = pos().at;
    const pts = [...trail, p.target, [0, 0], ...(over ? [] : steps.map(([da, db]) => LQ.walk(p, a + da, b + db).at))];
    const xs = pts.map((q) => q[0]), ys = pts.map((q) => q[1]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
    const half = Math.max(Math.max(...xs) - cx, Math.max(...ys) - cy, 11) + 3, u = half / 100;
    svg.setAttribute('viewBox', `${cx - half} ${-cy - half} ${2 * half} ${2 * half}`);
    const [h, v] = p.good, det = h[0] * v[1] - h[1] * v[0];
    let dots = '', pins = '', count = 0;
    const R = Math.ceil(half * 1.6 / 3.5), i0 = Math.round((cx * v[1] - cy * v[0]) / det), j0 = Math.round((h[0] * cy - h[1] * cx) / det), z = Math.min(u * 13, 2.7);
    for (let i = i0 - R; i <= i0 + R; i++) for (let j = j0 - R; j <= j0 + R; j++) {
      const x = i * h[0] + j * v[0], y = i * h[1] + j * v[1];
      if (Math.abs(x - cx) < half + 1 && Math.abs(y - cy) < half + 1) { count++; dots += `M${x} ${-y}h0`; pins += `<image href="art/salt.webp" x="${x - z / 2}" y="${-y - z / 2}" width="${z}" height="${z}"/>`; }
    }
    // Real crystals up close; plain dots when zoomed far out, where hundreds of images would be slow.
    const field = count <= 260 ? pins : `<path d="${dots}" stroke="#fff6f0" stroke-width="${Math.min(u * 3.6, 1.1)}" stroke-linecap="round" opacity=".85"/>`;
    const ghosts = over ? '' : steps.map(([da, db]) => { const q = LQ.walk(p, a + da, b + db).at; return `<path d="M${at[0]} ${-at[1]}L${q[0]} ${-q[1]}" stroke="#ff9f90" stroke-width="${u * .9}" stroke-dasharray="${u * 2.5}" opacity=".75"/><circle cx="${q[0]}" cy="${-q[1]}" r="${u * 3.2}" fill="none" stroke="#ff9f90" stroke-width="${u}"/>`; }).join('');
    const line = trail.map((q) => `${q[0]} ${-q[1]}`).join('L');
    svg.innerHTML = `${field}${ghosts}<g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="M${line}" stroke="#0007" stroke-width="${u * 4}" transform="translate(0 ${u})"/><path d="M${line}" stroke="#0c7f73" stroke-width="${u * 3}"/><path d="M${line}" stroke="#7ff0e2" stroke-width="${u}"/></g>
<circle cx="${p.target[0]}" cy="${-p.target[1]}" r="${u * 11}" fill="#ffd23f" opacity=".22"/><image href="art/letter-setup.webp" x="${p.target[0] - u * 11}" y="${-p.target[1] - u * 8.5}" width="${u * 22}" height="${u * 17}"/>
<image href="art/mole.webp" x="${at[0] - u * 12}" y="${-at[1] - u * 23}" width="${u * 24}" height="${u * 26}"/>`;
  }
  function apply(da, db, cost = 1) {
    if (over) return;
    history.push([a, b, trail.length]); a += da; b += db; moves += cost; trail.push(pos().at);
    const w = pos();
    if (w.solved) {
      over = true; root.querySelectorAll('button').forEach((x) => { x.disabled = true; });
      say(root, `Letter reached in ${moves} moves. The shortest route is ${p.par}.`, 'good'); draw(); onSolved(moves);
    } else {
      const t = LQ.walk(p, ...p.solution).distance2;
      say(root, w.distance2 <= t + 16 ? 'Very close, but another crystal is nearer.' : `Moves: ${moves}. Distance to the letter: ${Math.sqrt(w.distance2).toFixed(1)}.`); draw();
    }
  }
  function act(name) {
    if (over) return;
    if (name === 'undo' && history.length) { const [x, y, n] = history.pop(); a = x; b = y; trail.length = n; moves = Math.max(0, moves - 1); say(root, `Moves: ${moves}.`); draw(); }
    if (name === 'reset') { a = b = moves = 0; trail = [[0, 0]]; history = []; say(root, 'Back at the start.'); draw(); }
    if (name === 'hint') {
      const da = Math.sign(p.solution[0] - a), db = Math.sign(p.solution[1] - b);
      const A = LQ.walk(p, a + da, b).distance2, B = LQ.walk(p, a, b + db).distance2;
      if (da && (!db || A <= B)) apply(da, 0, 3); else apply(0, db, 3);
      if (!over) say(root, `One right step taken. Hints count as 3 moves. Moves: ${moves}.`);
    }
  }
  root.onclick = (ev) => { const t = ev.target.closest('button'); if (!t || t.disabled) return; if (t.dataset.i) { const s = steps[t.dataset.i]; apply(s[0], s[1]); } else act(t.dataset.do); };
  draw();
}

/* ---------- 1. the magpie ---------- */
function magpie(root, finish) {
  const MOVE = 5, FALL = 8;
  const letters = shuffle([['Hospital scan results', 'Private for 25 years', 25], ['A login code', 'Useless after one minute', 0], ['National identity records', 'Private for 50 years', 50], ['Engine design, trade secret', 'Private for 15 years', 15], ['Tomorrow’s lunch menu', 'Not secret at all', 0], ['Support chat history', 'Private for 2 years', 2], ['Merger contract', 'Private for 4 years', 4]]);
  let i = 0, wrong = 0;
  function show() {
    const [name, note] = letters[i];
    root.innerHTML = `<div class="two"><div class="letter"><b>${name}</b><p style="margin:12px 0 0">${note}</p></div><div><p>In this round, moving to new locks takes <b>${MOVE} years</b>, and the old locks fall in <b>${FALL} years</b>.</p><p>Letter ${i + 1} of ${letters.length}</p><div class="row"><button data-a="1">Move it now</button><button class="alt" data-a="0">It can wait</button></div></div></div><p class="say" aria-live="polite">Would the magpie still find this letter useful once the old locks fall?</p>`;
  }
  root.onclick = (ev) => {
    const t = ev.target.closest('button'); if (!t) return;
    if (t.dataset.next) { if (++i < letters.length) show(); else finish(byMistakes(wrong)); return; }
    const [, , years] = letters[i], m = LQ.mosca(years, MOVE, FALL), right = m.atRisk === (t.dataset.a === '1');
    if (!right) wrong++;
    const span = Math.max(12, Math.min(years + MOVE, 30)), pc = (y) => `${Math.min(100, y / span * 100)}%`;
    $('.two > div:last-child', root).innerHTML = `<div class="bar"><i style="left:0;width:${pc(MOVE)};background:#ff9f90">Moving</i><i style="left:${pc(MOVE)};width:${pc(Math.min(years, span - MOVE))};background:#fff6f0">${years ? 'Still secret' : ''}</i><u style="left:${pc(FALL)}">Locks fall</u></div><button data-next="1">${i + 1 < letters.length ? 'Next letter' : 'Finish'}</button>`;
    say(root, `${right ? 'Right.' : 'Not this time.'} ${MOVE} years to move plus ${years} years of secrecy is ${MOVE + years}. ${m.atRisk ? `That runs ${m.gap} years past the day the locks fall, so it must move now.` : `That is within the ${FALL} years we have.`}`, right ? 'good' : 'bad');
  };
  show();
}

/* ---------- 2. the lattice ---------- */
function lattice(root, finish) {
  const rooms = [[3, 0], [1, 1], [5, 2], [22, 3]];
  let i = 0, extra = 0;
  function show() {
    root.innerHTML = `<h3 style="margin-bottom:14px">Room ${i + 1} of ${rooms.length}</h3><div id="b"></div><div id="n"></div>`;
    const p = LQ.puzzle(...rooms[i]);
    board($('#b', root), p, { good: i === 0, onSolved(m) {
      extra += Math.max(0, m - p.par);
      const last = i === rooms.length - 1;
      $('#n', root).innerHTML = `<button style="margin-top:14px">${last ? 'Finish' : i ? 'Next room' : 'Now try it with the public steps'}</button>`;
      $('#n button', root).onclick = () => { if (last) finish(extra <= 3 ? 3 : extra <= 14 ? 2 : 1); else { i++; show(); } };
      $('#n button', root).focus();
    } });
  }
  show();
}

/* ---------- 3. noise ---------- */
function solveMod(A, b, q) {
  const n = A[0].length, M = A.map((r, i) => [...r, b[i]]);
  const inv = (x) => { let r = 1, e = q - 2; while (e) { if (e & 1) r = r * x % q; x = x * x % q; e >>= 1; } return r; };
  for (let c = 0; c < n; c++) {
    const p = M.findIndex((r, i) => i >= c && r[c]); if (p < 0) return null;
    [M[c], M[p]] = [M[p], M[c]];
    const v = inv(M[c][c]); M[c] = M[c].map((x) => x * v % q);
    for (let r = 0; r < n; r++) if (r !== c && M[r][c]) { const k = M[r][c]; M[r] = M[r].map((x, j) => (((x - k * M[c][j]) % q) + q) % q); }
  }
  return M.map((r) => r[n]);
}
/** Gaussian elimination, repeated for every small noise guess up to `guess`. */
function thief(pub, guess) {
  const { q, A, b } = pub, n = A[0].length, w = 2 * guess + 1;
  let o = 0; while (o + n <= A.length && !solveMod(A.slice(o, o + n), b.slice(o, o + n), q)) o++;
  const rows = A.slice(o, o + n);
  for (let k = 0; k < w ** n; k++) {
    const rhs = rows.map((_, i) => (((b[o + i] - (Math.floor(k / w ** i) % w - guess)) % q) + q) % q);
    const s = solveMod(rows, rhs, q);
    if (s && A.every((r, i) => { const d = (((b[i] - r.reduce((t, c, j) => t + c * s[j], 0)) % q) + q) % q; return Math.min(d, q - d) <= guess; })) return s;
  }
  return null;
}
function noise(root, finish) {
  const rounds = [
    { q: 97, m: 12, guess: 0, text: 'The magpie solves plain equations, like the ones from school.' },
    { q: 97, m: 20, guess: 1, text: 'Now it also tries every noise of size 1. The key is longer too, so noise piles up faster.' },
    { q: 113, m: 16, guess: 2, text: 'Now it tries every noise up to size 2.' },
  ];
  let i = 0, sends = 0;
  function show() {
    const r = rounds[i];
    root.innerHTML = `<h3>Round ${i + 1} of ${rounds.length}</h3><p style="margin-top:8px">${r.text}</p><div class="two"><svg viewBox="-120 -120 240 240" style="width:100%;max-height:52vh" role="img" aria-label="Decoding dial"></svg><div><label for="amt"><b>Noise: <output id="out">0</output></b></label><input type="range" id="amt" min="0" max="10" value="0"><button id="send">Send 32 bits</button><p class="say" aria-live="polite">Each bit lands on the dial. Near the top reads as 0, near the bottom as 1.</p><div id="n"></div></div></div>`;
    const dial = (dots = '') => { $('svg', root).innerHTML = `<image href="art/gauge.webp" x="-120" y="-120" width="240" height="240"/><g fill="#fff6f0" font-family="Bowlby One,Impact,sans-serif" font-size="24" text-anchor="middle"><text y="-34">0</text><text y="52">1</text></g>${dots}`; };
    dial();
    $('#amt', root).oninput = (e) => { $('#out', root).textContent = e.target.value; };
    $('#send', root).onclick = () => {
      sends++;
      const B = +$('#amt', root).value, rng = new LQ.Rng(Math.floor(Math.random() * 2 ** 32)), key = LQ.keygen(rng, { q: r.q, m: r.m, noise: B });
      let errors = 0;
      dial(Array.from({ length: 32 }, (_, k) => { const bit = k % 2, d = LQ.decryptBit(key, LQ.encryptBit(rng, key, bit)), t = d.raw / r.q * 2 * Math.PI, rad = 72 + (k % 4) * 7; if (d.bit !== bit) errors++; return `<circle cx="${rad * Math.sin(t)}" cy="${-rad * Math.cos(t)}" r="6" fill="url(#${d.bit === bit ? 'bead' : 'beadbad'})" stroke="#1a0408" stroke-width=".8"/>`; }).join(''));
      const stolen = thief({ q: key.q, A: key.A, b: key.b }, r.guess);
      if (stolen) say(root, `The magpie solved the equations and read the key: ${stolen.join(', ')}. ${B ? 'That much noise is easy to guess. ' : 'With no noise this is plain algebra. '}Add noise.`, 'bad');
      else if (errors) say(root, `The magpie is stuck, but ${errors} of 32 bits crossed the line (yellow) and Moll read them wrong. Use less noise.`, 'bad');
      else {
        say(root, `All 32 bits arrived, and the magpie got nothing. Noise ${B} hides the key and still leaves the bits readable.`, 'good');
        $('#send', root).disabled = true;
        $('#n', root).innerHTML = `<button>${i + 1 < rounds.length ? 'Next round' : 'Finish'}</button>`;
        $('#n button', root).onclick = () => { if (++i < rounds.length) show(); else finish(sends <= 4 ? 3 : sends <= 7 ? 2 : 1); };
      }
    };
  }
  root.onclick = null; show();
}

/* ---------- 4. signing ---------- */
function signing(root, finish) {
  const Y = 20, C = 4, SAFE = Y - C, r = (n) => Math.floor(Math.random() * (2 * n + 1)) - n;
  const list = shuffle(Array.from({ length: 10 }, (_, i) => { for (;;) { const y = r(Y), c = r(C), z = Math.abs(y + c); if (c && (i < 4 ? z > SAFE : i < 7 ? z >= SAFE - 4 && z <= SAFE : z < SAFE - 4)) return [y, c]; } }));
  let i = 0, wrong = 0;
  const signed = (v) => (v < 0 ? `− ${-v}` : `+ ${v}`), neat = (v) => String(v).replace('-', '−');
  const line = (z) => { const x = (v) => 250 + v * 10; return `<svg viewBox="0 0 500 92" role="img" aria-label="Number line with the safe band from ${-SAFE} to ${SAFE}"><rect x="${x(-Y - C)}" y="34" width="${(Y + C) * 20}" height="18" rx="9" fill="url(#tubeR)"/><rect x="${x(-SAFE)}" y="34" width="${SAFE * 20}" height="18" fill="url(#tubeT)"/><g fill="#fff6f0" font-size="17" font-weight="700" text-anchor="middle"><text x="${x(-SAFE)}" y="78">−${SAFE}</text><text x="${x(0)}" y="78">0</text><text x="${x(SAFE)}" y="78">${SAFE}</text></g>${z === undefined ? '' : `<path d="M${x(z)} 32l-11-20h22Z" fill="url(#pin)" stroke="#1a0408"/>`}</svg>`; };
  function show(z) {
    const [y, c] = list[i];
    root.innerHTML = `<p>Signature ${i + 1} of ${list.length}. Add the two numbers.</p><div class="sum"><span>${neat(y)}<small>random mask</small></span><span>${signed(c)}<small>part that depends on the key</small></span></div>${line(z)}<div class="row">${z === undefined ? '<button data-a="1">Publish it</button><button class="alt" data-a="0">Throw it away</button>' : `<button data-next="1">${i + 1 < list.length ? 'Next' : 'See what the magpie saw'}</button>`}</div><p class="say" aria-live="polite">${z === undefined ? `Publish only if the total sits in the safe band, −${SAFE} to ${SAFE}.` : ''}</p>`;
  }
  function reveal() {
    const count = (all) => { const h = new Map(); for (let k = 0; k < 40000; k++) { const z = r(Y) + 3; if (all || Math.abs(z) <= SAFE) h.set(z, (h.get(z) || 0) + 1); } return h; };
    const plot = (h) => { const top = Math.max(...h.values()); let s = ''; for (let z = -Y - C; z <= Y + C; z++) { const v = (h.get(z) || 0) / top * 84; s += `<rect x="${250 + z * 10 - 4}" y="${96 - v}" width="8" height="${v}" fill="${h === bad ? '#ff9f90' : '#19c2b0'}"/>`; } return `<svg viewBox="0 0 500 122"><path d="M0 97H500M250 97v7" stroke="#ffc9bd" stroke-width="2"/>${s}<text x="250" y="119" fill="#fff6f0" font-size="16" text-anchor="middle">0</text></svg>`; };
    const bad = count(true), good = count(false);
    root.innerHTML = `<h3>The magpie studies 40,000 signatures</h3><div class="two" style="margin-top:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr))"><div>${plot(bad)}<p><b>Everything published.</b> The heap sits 3 to the right of centre, and that shift comes straight from the key.</p></div><div>${plot(good)}<p><b>Only safe ones published.</b> The heap is flat and centred whatever the key is, so there is nothing to learn.</p></div></div><button>Finish</button>`;
    $('button', root).onclick = (e) => { e.stopPropagation(); finish(byMistakes(wrong)); };
  }
  root.onclick = (ev) => {
    const t = ev.target.closest('button'); if (!t) return;
    if (t.dataset.next) { if (++i < list.length) show(); else { root.onclick = null; reveal(); } return; }
    if (t.dataset.a === undefined) return;
    const z = list[i][0] + list[i][1], safe = Math.abs(z) <= SAFE, right = safe === (t.dataset.a === '1');
    if (!right) wrong++;
    show(z);
    say(root, `${right ? 'Right.' : 'Careful.'} The total is ${neat(z)}, ${safe ? 'inside the band. Every key could have made it, so it gives nothing away.' : 'outside the band. Only some keys can reach it, so it is a clue. Try a new mask.'}`, right ? 'good' : 'bad');
  };
  show();
}

/* ---------- 5. assay room, real algorithms ---------- */
let cryptoReady;
const loadCrypto = () => cryptoReady ||= new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'pqc.js'; s.onload = () => ok(PQC); s.onerror = () => { cryptoReady = null; no(new Error('The crypto library did not load. Check your connection and open the chamber again.')); }; document.head.append(s); });
const hex = (b) => Array.from(b.slice(0, 12), (x) => x.toString(16).padStart(2, '0')).join(' ') + ' …';
const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
const ms = (t) => `${Math.max(1, Math.round(performance.now() - t))} ms`;
async function assay(root, finish) {
  root.innerHTML = '<p>Unpacking the instruments…</p>';
  let P; try { P = await loadCrypto(); } catch (e) { root.textContent = e.message; return; }
  const kem = P.ml_kem768, dsa = P.ml_dsa65, S = {};
  let wrong = 0, i = 0;
  const steps = [
    ['Moll wants to share a secret with her friend across the valley. What does she do first?', 'Make a fresh pair of keys', ['Pick a password and shout it', 'Encrypt the letter with AES-256'], 'A fresh pair for each conversation means one stolen key cannot open old letters.', () => { const t = performance.now(); S.m = kem.keygen(); S.x = P.x25519.utils.randomSecretKey(); return `<b>Keys made in ${ms(t)}.</b> ML-KEM-768 and X25519 together: if one falls, the other still protects the letter.`; }],
    ['What may she send across the valley, with the magpie watching?', 'Both public keys', ['Both secret keys', 'Nothing, it is never safe'], 'Public keys are made to be seen. The secret ones never leave the room.', () => { const x = P.x25519.getPublicKey(S.x); S.xp = x; return `<b>Sent: ${S.m.publicKey.length} bytes of ML-KEM and ${x.length} bytes of X25519.</b> Post-quantum keys are bigger. That is the main price.<br><code>${hex(S.m.publicKey)}</code>`; }],
    ['Her friend has the public keys. What next?', 'Encapsulate: wrap a new random secret so only Moll can open it', ['Reply with the secret in plain text', 'Sign the public key and stop there'], 'That is the KEM in ML-KEM: a key-encapsulation mechanism.', () => { const t = performance.now(), c = kem.encapsulate(S.m.publicKey); S.ct = c.cipherText; S.ss = c.sharedSecret; const fx = P.x25519.utils.randomSecretKey(); S.fp = P.x25519.getPublicKey(fx); S.fs = P.x25519.getSharedSecret(fx, S.xp); return `<b>Wrapped in ${ms(t)}. ${S.ct.length + S.fp.length} bytes sent back.</b><br><code>${hex(S.ct)}</code>`; }],
    ['The wrapped secret arrives. How does Moll open it?', 'Decapsulate with her secret key', ['Try every possible key', 'Ask the magpie nicely'], 'Her secret key is the good set of steps from the lattice chamber.', () => { const a = kem.decapsulate(S.ct, S.m.secretKey), b = P.x25519.getSharedSecret(S.x, S.fp); return `<b>${same(a, S.ss) && same(b, S.fs) ? 'Both sides hold the same secret.' : 'The secrets differ. Please report this.'}</b> It now keys fast AES-256, which stays in use.<br><code>${hex(a)}</code>`; }],
    ['The magpie flips one bit of the wrapped secret on its way. What does Moll’s ML-KEM return?', 'A different, useless secret', ['A clear error message', 'The same secret as before'], 'ML-KEM stays quiet on purpose. An error message would tell the magpie something about the key.', () => { const bad = S.ct.slice(); bad[7] ^= 1; const out = kem.decapsulate(bad, S.m.secretKey); return `<b>${same(out, S.ss) ? 'Unexpected match. Please report this.' : 'Different secret, no error.'}</b> The conversation simply fails to start.<br><code>${hex(out)}</code>`; }],
    ['The secret is shared, but with whom? Which tool proves who sent something?', 'A signature, ML-DSA', ['A bigger ML-KEM key', 'More noise'], 'ML-KEM keeps things private. ML-DSA proves who sent them. You need both.', () => { const t = performance.now(); S.d = dsa.keygen(); return `<b>ML-DSA-65 keys made in ${ms(t)}.</b> Public key ${S.d.publicKey.length} bytes. Try them below.`; }],
  ];
  root.innerHTML = '<ol class="log"></ol><div id="q" style="margin-top:18px"></div>';
  const log = $('.log', root), Q = $('#q', root);
  function ask() {
    const [q, right, bad, why, run] = steps[i];
    Q.innerHTML = `<h3 style="margin-bottom:14px">${q}</h3><div class="row">${shuffle([right, ...bad]).map((t) => `<button class="alt">${t}</button>`).join('')}</div><p class="say" aria-live="polite"></p>`;
    let missed = false;
    Q.querySelectorAll('button').forEach((b) => { b.onclick = async () => {
      if (b.textContent !== right) { if (!missed) wrong++; missed = true; b.disabled = true; say(Q, 'That would help the magpie, or nobody. Try another.', 'bad'); return; }
      Q.querySelectorAll('button').forEach((x) => { x.disabled = true; });
      await wait();
      log.insertAdjacentHTML('beforeend', `<li>${run()}<br>${why}</li>`);
      if (++i < steps.length) ask(); else sign();
    }; });
  }
  function sign() {
    Q.innerHTML = `<label for="msg"><b>Write a letter and sign it</b></label><input type="text" id="msg" maxlength="200" value="Meet at the old shaft at noon" style="margin:8px 0 14px"><div class="row"><button id="s">Sign it</button><button id="v" class="alt" disabled>Check the signature</button></div><p class="say" aria-live="polite">Sign it, then change one letter and check again.</p><div id="n"></div>`;
    const enc = () => new TextEncoder().encode($('#msg', Q).value); let sig;
    $('#s', Q).onclick = async () => { say(Q, 'Signing…'); await wait(); const t = performance.now(); sig = dsa.sign(enc(), S.d.secretKey); $('#v', Q).disabled = false; say(Q, `Signed in ${ms(t)}. The signature is ${sig.length} bytes; ECDSA on P-256 uses 64. Now change the letter and check it.`, 'good'); };
    $('#v', Q).onclick = async () => { await wait(); const ok = dsa.verify(sig, enc(), S.d.publicKey); say(Q, ok ? 'Valid. Moll wrote exactly this. Change one letter and check again.' : 'Rejected. The letter is not the one Moll signed.', ok ? 'good' : 'bad'); if (!ok && !$('#n button', Q)) { $('#n', Q).innerHTML = '<button>Finish</button>'; $('#n button', Q).onclick = () => finish(byMistakes(wrong)); } };
  }
  ask();
}

/* ---------- 6. migration ---------- */
function migration(root, finish) {
  const FIX = { kem: 'ML-KEM hybrid', dsa: 'ML-DSA', keep: 'Leave it' };
  const jobs = [
    ['Public website', 'X25519 key exchange', 'kem', 2, 8], ['Staff VPN', 'P-256 key exchange', 'kem', 3, 9], ['Medical records transfer', 'RSA key transport', 'kem', 4, 10],
    ['Firmware updates', 'ECDSA signatures', 'dsa', 6, 9], ['Login tokens', 'RS256 signatures', 'dsa', 2, 4], ['Company certificate authority', 'RSA signatures', 'dsa', 5, 6], ['Backup tapes', 'AES-256 encryption', 'keep', 0, 0],
  ];
  const cost = (order) => { let w = 0, t = 0; for (const j of order) { w += j[3]; t += w * j[4]; } return t; };
  const best = cost([...jobs].sort((a, b) => b[4] / (b[3] || .01) - a[4] / (a[3] || .01)));
  let order = [], pick = null, wrong = 0;
  const pips = (n, c = '') => `<span class="pip ${c}" aria-hidden="true">${'<i></i>'.repeat(n)}</span>`;
  function show(msg = 'Choose what to fix first. Tall risk and little work is a good start.', tone = '') {
    const left = jobs.filter((j) => !order.includes(j)), weeks = order.reduce((t, j) => t + j[3], 0);
    root.innerHTML = `<p>One crew, one job at a time. Each week a system waits, its risk is added to the bill.</p><div class="track" aria-hidden="true">${order.filter((j) => j[3]).map((j) => `<i style="width:${j[3] / 22 * 100}%">${j[3]}w</i>`).join('')}</div><p><b>Week ${weeks} of 22. Bill so far: ${cost(order)}</b></p><div class="two"><div class="jobs">${left.map((j) => `<button class="alt" data-j="${jobs.indexOf(j)}" ${pick === j ? 'style="background:#ffd3c9"' : ''} aria-pressed="${pick === j}"><span>${j[0]}</span><span>${j[3] ? `${j[3]} weeks` : 'no work'}</span><small>${j[1]}</small><small>risk ${j[4]} ${pips(j[4])}</small></button>`).join('')}</div><div>${pick ? `<h3 style="margin-bottom:12px">${pick[0]}: which fix?</h3><div class="row">${Object.entries(FIX).map(([k, v]) => `<button data-f="${k}">${v}</button>`).join('')}</div>` : ''}<p class="say ${tone}" aria-live="polite">${msg}</p>${order.length ? '<button class="alt" data-undo="1">Undo last job</button>' : ''}</div></div>`;
  }
  root.onclick = (ev) => {
    const t = ev.target.closest('button'); if (!t) return;
    if (t.dataset.j) { pick = jobs[t.dataset.j]; show(`It uses ${pick[1]}.`); }
    else if (t.dataset.undo) { order.pop(); pick = null; show('Taken off the plan.'); }
    else if (t.dataset.f) {
      if (t.dataset.f !== pick[2]) { wrong++; show({ kem: 'This system needs to agree on a secret, which is key exchange. ML-KEM does that, and a hybrid keeps the old lock as well.', dsa: 'This system proves who made something. That is a signature, so ML-DSA.', keep: 'AES-256 is symmetric. The new threats are aimed at public-key methods, so leave it.' }[pick[2]], 'bad'); return; }
      const done = pick; order.push(pick); pick = null;
      if (order.length < jobs.length) { show(`${done[0]} is safe.`, 'good'); return; }
      const bill = cost(order), ratio = bill / best;
      show(`Every system is safe. Your bill is ${bill}; the lowest possible is ${best}.${ratio > 1 ? ' Divide risk by weeks, and do the highest first.' : ''}`, 'good');
      $('[data-undo]', root).outerHTML = '<div class="row"><button data-end="1">Finish</button><button class="alt" data-again="1">Plan again</button></div>';
      root.dataset.g = Math.max(1, (ratio <= 1.05 ? 3 : ratio <= 1.25 ? 2 : 1) - (wrong > 2 ? 1 : 0));
    } else if (t.dataset.end) finish(+root.dataset.g);
    else if (t.dataset.again) { order = []; wrong = 0; show(); }
  };
  show();
}

/* ---------- map ---------- */
const alt = { magpie: 'A magpie guarding a heap of sealed letters', lattice: 'A mole among rows of salt crystals', noise: 'A brass gauge with teal beads', signing: 'A sealed document, a stamp and a feather', assay: 'A flask, crystals and scales on a bench', migration: 'A mine cart full of crystals' };
const STAGES = [
  ['magpie', 'The magpie’s hoard', 'Which letters need new locks today?', magpie, 'Attackers can copy encrypted traffic now and wait. This is called “harvest now, decrypt later”. The rule you used is Mosca’s inequality: if years of secrecy plus years to migrate exceed the years until the old locks fall, you are already late. The 5 and 8 in this round are examples. Nobody knows the real date.'],
  ['lattice', 'Lost in the lattice', 'Find the nearest crystal, first with good steps, then with bad ones.', lattice, 'Both sets of steps reach exactly the same crystals. With short, square steps the way is obvious. With long, slanted ones you have to fight for it. That gap is what lattice cryptography rests on: the private key is the good description, and the public key is the bad one. You can win in 2 dimensions. ML-KEM-768 works in hundreds, where the best known methods, classical or quantum, are hopeless.'],
  ['noise', 'A pinch of noise', 'Add enough noise to hide the key, but not so much that the letter is lost.', noise, 'This is learning with errors, the problem under ML-KEM and ML-DSA. Without noise, a public key is a set of equations anyone can solve. A little random error in each one ruins that method, while the key holder can still round to the right answer. The standards choose sizes where wrong reads almost never happen.'],
  ['signing', 'Sign, check, throw away', 'Publish only the signatures that say nothing about your key.', signing, 'ML-DSA really does this. It makes a signature, tests it, and starts again if the result could leak anything about the key. ML-DSA-65 needs about 5 tries on average, and it still finishes in milliseconds or less. The technique is called Fiat–Shamir with aborts.'],
  ['assay', 'The assay room', 'Run the real ML-KEM-768 and ML-DSA-65 in your browser.', assay, 'You just ran FIPS 203 and FIPS 204. The pairing of X25519 with ML-KEM-768 is the hybrid that major browsers already offer when they open a secure page. The visible cost is size: about a kilobyte each way, and a signature of 3,309 bytes.'],
  ['migration', 'Close the old shaft', 'Seven systems and one crew. Plan the move.', migration, 'Real migrations start with an inventory, since you cannot replace what you have not found. The best order here is highest risk per week of work, a scheduling result known as Smith’s rule. Real plans also have dependencies: suppliers, hardware that cannot be updated, and certificates that must change together.'],
];
function drawMap() {
  $('#rooms').innerHTML = STAGES.map(([id, name, line]) => `<li><button class="room" data-id="${id}"><img src="art/room-${id}.webp" alt="${alt[id]}" width="768" height="432" loading="lazy"><div><b>${name}</b><span>${line}</span>${gems(save.gems[id] || 0)}</div></button></li>`).join('');
  dispatchEvent(new Event('lq:gems'));
  $('#go').textContent = STAGES.every(([id]) => save.gems[id]) ? 'Train again' : STAGES.some(([id]) => save.gems[id]) ? 'Continue training' : 'Start training';
}
$('#rooms').onclick = (e) => { const b = e.target.closest('[data-id]'); if (b) location.hash = b.dataset.id; };
$('#go').onclick = () => { location.hash = (STAGES.find(([id]) => !save.gems[id]) || STAGES[0])[0]; };

function openStage(k) {
  const [id, name, line, run, real] = STAGES[k], done = $('#done');
  $('#title').textContent = name; $('#goal').textContent = line; done.innerHTML = '';
  // A fresh node per visit, so nothing left running from the last chamber can touch this one.
  const root = document.createElement('div'); root.className = 'pit'; root.id = 'pit'; $('#pit').replaceWith(root);
  run(root, (n) => {
    if (!root.isConnected || done.innerHTML) return;
    save.gems[id] = Math.max(save.gems[id] || 0, n); store(); drawMap();
    const next = STAGES[k + 1];
    done.innerHTML = `<div class="done"><h3>${n === 3 ? 'Perfect. All three crystals.' : n === 2 ? 'Well done. Two crystals.' : 'Chamber cleared. One crystal.'}</h3>${gems(n)}<p><b>In the real world.</b> ${real}</p><div class="row">${next ? `<button data-go="${next[0]}">Next: ${next[1]}</button>` : '<button data-go="tls">Go to the explorer</button>'}<button class="alt" data-again="1">Play this again</button></div></div>`;
    root.inert = true;
    $('.done', done).scrollIntoView({ block: 'nearest' }); $('button', done).focus({ preventScroll: true });
    done.onclick = (e) => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.go) location.hash = b.dataset.go; else openStage(k); };
  });
  scrollTo(0, 0);
}

/* ---------- daily ---------- */
function drawDaily() {
  const d = new Date(), date = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((v) => String(v).padStart(2, '0')).join('-');
  const root = $('#daily'), p = LQ.daily(date);
  const result = (m) => {
    const text = `Lattice Quest ${date}: ${m} moves (shortest ${p.par})`;
    root.innerHTML = `<h3>${date}: solved in ${m} moves</h3><p style="margin-top:8px">The shortest route is ${p.par}. A new seam opens tomorrow.</p><div class="row"><button id="copy">Copy my result</button><button class="alt" id="re">Play it again</button></div><p class="say" aria-live="polite"></p>`;
    root.onclick = null;
    $('#copy').onclick = async () => { try { await navigator.clipboard.writeText(text); say(root, 'Copied.', 'good'); } catch { say(root, text); } };
    $('#re').onclick = (e) => { e.stopPropagation(); play(); };
  };
  const play = () => board(root, p, { onSolved(m) { const old = save.daily.date === date ? save.daily.moves : Infinity; save.daily = { date, moves: Math.min(old, m) }; store(); setTimeout(() => result(save.daily.moves), 1400); } });
  if (save.daily.date === date) result(save.daily.moves); else play();
}

/* ---------- facts ---------- */
const NEWS = [
  ['Aug 2024', 'NIST published the first three standards: ML-KEM (FIPS 203), ML-DSA (FIPS 204) and SLH-DSA (FIPS 205). All run on ordinary computers.', 'https://csrc.nist.gov/projects/post-quantum-cryptography', 'NIST'],
  ['2 Dec 2026', 'The NSA told US national security systems to speed up at once, after AI companies privately reported discoveries affecting some cryptography in use. The agencies have not named the algorithm, and no working attack has been published. Press reports point to elliptic curves.', 'https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/', 'NSA'],
  ['End of 2027', 'Cloudflare’s goal for being fully post-quantum, moved forward from 2029.', 'https://www.neoteo.com/en/cloudflare-targets-a-full-post-quantum-migration-by-the-end-of-2027', 'NeoTeo'],
  ['31 Dec 2030', 'US national security equipment that cannot support the CNSA 2.0 algorithms is due to be phased out.', 'https://daveroythecyberguy.com/blog/nsa-pqc-immediate-actions-migrate-now/', 'Summary of the NSA dates'],
  ['2028, 2031, 2035', 'The UK’s NCSC asks organisations to finish discovery and planning by 2028, the highest-priority moves by 2031, and everything by 2035.', 'https://www.ncsc.gov.uk/guidance/pqc-migration-timelines', 'NCSC'],
  ['21% and 49%', 'Share of organisations putting quantum security measures in place, and share that have not begun, in PwC’s survey of nearly 4,000 leaders.', 'https://www.pwc.com/us/en/services/consulting/cybersecurity-data-tech-risk/library/ai-accelerating-q-day.html', 'PwC'],
];
const WORDS = [['ML-KEM', 'Agrees on a shared secret in public. Replaces RSA key transport, ECDH and X25519 used alone.'], ['ML-DSA', 'Proves who made something and that it has not changed. Replaces RSA signatures, ECDSA and Ed25519.'], ['Hybrid', 'An old lock and a new one together. An attacker has to break both.'], ['Lattice', 'A regular grid of points, in hundreds of dimensions. Finding the nearest point from a bad description of the grid is believed hard for every kind of computer.'], ['AES-256', 'Fast encryption for the data itself. It is not affected by these changes and stays.'], ['Crypto-agility', 'Building systems so an algorithm can be swapped without rebuilding everything.']];
$('#news').innerHTML = NEWS.map(([d, t, u, s]) => `<div class="fact"><div class="big">${d}</div><div><p>${t}</p><a href="${u}">${s}</a></div></div>`).join('');
$('#words').innerHTML = WORDS.map(([w, t]) => `<div class="fact"><div class="big">${w}</div><p>${t}</p></div>`).join('');

window.MINE = { save, store, gems, say, shuffle, loadCrypto, byMistakes, STAGES, openStage };
drawMap(); drawDaily();
if ('serviceWorker' in navigator && location.protocol === 'https:' && window.top === window) navigator.serviceWorker.register('sw.js').catch(() => {});
}
