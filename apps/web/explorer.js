'use strict';
{
const { save, store, gems, shuffle, loadCrypto, byMistakes, STAGES, openStage } = window.MINE;
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const KIND = { setup: ['Setup', '#c9a59d'], key: ['Key exchange', '#ff9f90'], proof: ['Proof', '#ffd23f'], data: ['Data', '#19c2b0'] };
const RANKS = [[0, 'Newcomer'], [4, 'Lamp bearer'], [12, 'Lock picker'], [22, 'Key smith'], [34, 'Lattice guide'], [48, 'Mine captain']];
const still = matchMedia('(prefers-reduced-motion: reduce)');
const S = { p: PROTOCOLS[0], mode: 0, view: 'net', step: 0, tab: 'mission', open: null, speed: 1, playing: false, run: 0, m: null };
const at = (v, mode = S.mode) => (Array.isArray(v) ? v[mode] : v);
const packets = (mode = S.mode) => S.p.packets.filter((k) => !k.only || mode);
const fields = (k) => k.fields.map(([n, b, note, o = {}]) => ({ name: at(n), bytes: at(b), note: at(note), weak: o.weak && !(S.mode && Array.isArray(b)), live: o.live && at(o.live) })).filter((f) => f.bytes);
const size = (k) => fields(k).reduce((t, f) => t + f.bytes, 0);
const fmt = (n) => (n >= 1e6 ? `${(n / 1e6).toFixed(1)} MB` : n >= 1e4 ? `${(n / 1e3).toFixed(1)} kB` : `${n.toLocaleString('en')} B`);
const label = (id) => S.p.nodes[id][1];

/* ---------- network drawing: sprites rendered by tools/render ---------- */
// Height in SVG units from the device's foot to the centre of its square sprite.
const AIM = { laptop: 26, server: 48, stack: 36, router: 24, phone: 39, chip: 10 }, SPRITE = 183.7;
const sprite = (type, k = 1) => `<image href="art/${type}.webp" x="${-SPRITE / 2 * k}" y="${(-AIM[type] - SPRITE / 2) * k}" width="${SPRITE * k}" height="${SPRITE * k}"/>`;
const POS = {
  wide: { box: [900, 530], a: [140, 400], hub: [420, 285], b: [735, 182], c: [735, 410], d: [140, 182], lan: { a: [290, 455], b: [848, 130] } },
  tall: { box: [460, 640], a: [88, 520], hub: [200, 345], b: [365, 150], c: [365, 510], d: [88, 150], lan: { a: [240, 565], b: [235, 112] } },
};
const LOCK = '<circle r="10.500" fill="#0b6d63" stroke="#d5fff9" stroke-width="1.500"/><path d="M-3-1V-3.500a3 3 0 0 1 6 0V-1" fill="none" stroke="#fff" stroke-width="1.800"/><rect x="-4.800" y="-1" width="9.600" height="6.800" rx="1.300" fill="#fff"/>';
let L = POS.wide;
// Slide any text that would leave the drawing back inside it.
function keepInside(svg) {
  const [, , W] = svg.getAttribute('viewBox').split(' ').map(Number);
  svg.querySelectorAll('text').forEach((t) => {
    t.removeAttribute('dx'); if (!t.textContent || !svg.clientWidth) return;
    const b = t.getBBox(), at0 = +(/translate\(([-\d.]+)/.exec(t.parentNode.getAttribute('transform') || '') || [0, 0])[1], l = b.x + at0, r = l + b.width;
    if (l < 6) t.setAttribute('dx', 6 - l); else if (r > W - 6) t.setAttribute('dx', W - 6 - r);
  });
}
const poly = (pts) => `M${pts.map((p) => p.join(' ')).join('L')}`;
// The places a packet passes, in order. Traffic from behind a gateway starts and ends at the inner device.
const path = (k) => { const p = [L[k.from], L.hub, L[k.to]]; return k.lan ? [L.lan[k.from], ...p, L.lan[k.to]] : p; };
// What each device holds after the first n packets.
const holds = (n) => Object.assign({}, S.p.start, ...packets().slice(0, n).map((k) => k.now));
function drawNet() {
  const svg = $('#net'), n = S.p.nodes, lan = S.p.lan || {};
  L = svg.clientWidth && svg.clientWidth < 560 ? POS.tall : POS.wide;
  const [W, H] = L.box, tall = L === POS.tall, K = tall ? 1 : 1.1;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const wire = (d) => `<path d="${d}" stroke="#0008" stroke-width="10" transform="translate(0 5)"/><path d="${d}" stroke="#14070c" stroke-width="8"/><path d="${d}" stroke="#7a4b50" stroke-width="2" transform="translate(0 -2)"/>`;
  const cable = Object.keys(n).map((id) => wire(poly([L[id], L.hub]))).join('') + Object.keys(lan).map((id) => wire(poly([L.lan[id], L[id]]))).join('');
  const text = (y, s, size, more = '') => `<text y="${y}" text-anchor="middle" fill="#fff6f0" font-size="${size}" font-weight="700" ${more}>${s}</text>`;
  const foot = (type) => (type === 'phone' ? 40 : 60);
  const dev = (id, type, name) => `<g transform="translate(${L[id]})">${sprite(type, K)}${text(foot(type), name, 18)}${id === 'hub' ? '' : text(foot(type) + 21, '', 15, `data-now="${id}" style="fill:#7ff0e2"`)}</g>`;
  const inner = Object.entries(lan).map(([id, [type, name]]) => `<g transform="translate(${L.lan[id]})">${sprite(type, .6)}${text(38, name, 15)}</g>`).join('');
  const [hx, hy] = L.hub;
  svg.innerHTML = `<image href="art/floor-${tall ? 'tall' : 'wide'}.webp" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice"/><g stroke-linecap="round" stroke-linejoin="round" fill="none">${cable}<g id="tube"></g><g id="route"></g></g>${n.d ? dev('d', ...n.d) : ''}${dev('b', ...n.b)}${inner}${n.c ? dev('c', ...n.c) : ''}${dev('hub', 'router', 'Public network')}<image href="art/magpie.webp" x="${hx - 97}" y="${hy - 108}" width="215" height="124"/><g id="pile"></g>${dev('a', ...n.a)}<g id="fly"></g>`;
  drawLive();
}
const letter = (x, y, k, s = 1, seal = k.seal) => `<ellipse cx="${x}" cy="${y + 15 * s}" rx="${19 * s}" ry="${4 * s}" fill="#0006"/><image href="art/letter-${k.kind}.webp" x="${x - 24 * s}" y="${y - 18.5 * s}" width="${48 * s}" height="${37 * s}"/>${seal ? `<g transform="translate(${x + 19 * s} ${y - 12 * s}) scale(${s * .95})">${LOCK}</g>` : ''}`;
// Everything that changes from step to step: the route in use, the sealed channel, what each device holds, and the magpie's pile.
function drawLive(k = packets()[S.step - 1]) {
  const g = $('#pile'); if (!g) return;
  const [x, y] = L.hub, list = packets().slice(0, S.step), now = holds(S.step);
  $$('#net [data-now]').forEach((t) => { t.textContent = now[t.dataset.now] || ''; });
  const line = S.p.tube && [...list, k].some((q) => q && q.seal) ? poly([L.a, L.hub, L.b]) : '';
  $('#tube').innerHTML = line && `<path d="${line}" stroke="#19c2b0" stroke-width="30" opacity=".38"/><path d="${line}" stroke="#7ff0e2" stroke-width="2" stroke-dasharray="1 9" transform="translate(0 -14)"/><path d="${line}" stroke="#7ff0e2" stroke-width="2" stroke-dasharray="1 9" transform="translate(0 14)"/>`;
  const pts = k && path(k), c = k && KIND[k.kind][1];
  $('#route').innerHTML = k ? `<path d="${poly(pts)}" stroke="${c}" stroke-width="5"/>${pts.slice(1).map((q, i) => { const p = pts[i], t = q === L.hub ? .5 : .58, far = Math.hypot(q[0] - p[0], q[1] - p[1]) > 90; return far ? `<path d="M11 0L-9-11V11Z" fill="${c}" stroke="#2a0812" stroke-width="2" transform="translate(${p[0] + (q[0] - p[0]) * t} ${p[1] + (q[1] - p[1]) * t}) rotate(${Math.atan2(q[1] - p[1], q[0] - p[0]) * 180 / Math.PI})"/>` : ''; }).join('')}` : '';
  g.innerHTML = list.map((q, i) => letter(x + 112 + (i % 2) * 5, y + 22 - i * 8, q, .8, 0)).join('') + (list.length ? `<text x="${x + 142}" y="${y + 28}" fill="#fff6f0" font-size="16" font-weight="700">${list.length} copied</text>` : '');
  keepInside($('#net'));
}
function drawSeq() {
  const svg = $('#net'), ids = [...(S.p.order || 'ab')], list = packets(), narrow = svg.clientWidth && svg.clientWidth < 560, W = narrow ? 460 : 900, ROW = 66, H = Math.max(narrow ? 0 : 470, 176 + list.length * ROW);
  const edge = ids.length > 3 && narrow ? 56 : narrow ? 76 : 104, x = (id) => edge + ids.indexOf(id) * (W - 2 * edge) / (ids.length - 1), F = narrow ? 14 : 16;
  const words = (s) => { if (!narrow || s.length < 10 || !s.includes(' ')) return ['', s]; const i = s.indexOf(' ', s.split(' ').length > 2 ? s.indexOf(' ') + 1 : 0); return [s.slice(0, i), s.slice(i + 1)]; };
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const heads = ids.map((id) => { const [up, low] = words(label(id)); return `<path d="M${x(id)} 134V${H - 10}" stroke="#1a0a10" stroke-width="7"/><path d="M${x(id) - 1} 134V${H - 10}" stroke="#7a4b50" stroke-width="2"/><g transform="translate(${x(id)} 72)">${sprite(S.p.nodes[id][0], .54)}</g>${[up, low].map((s, i) => `<text x="${x(id)}" y="${narrow ? 111 + i * 16 : 120}" text-anchor="middle" fill="#fff6f0" font-size="${narrow ? 14 : 18}" font-weight="700">${s}</text>`).join('')}`; }).join('');
  const rows = list.map((k, i) => {
    const y = 172 + i * ROW, a = x(k.from), b = x(k.to), d = Math.sign(b - a), on = i < S.step, c = KIND[k.kind][1], t = at(k.info), n = at(k.n) || 1;
    // Hop over the line of any device that this packet does not visit.
    const over = ids.filter((id) => (x(id) - a) * d > 1 && (b - x(id)) * d > 1).sort((p, q) => (x(p) - x(q)) * d).map((id) => `H${x(id) - d * 7}a7 7 0 0 ${d > 0 ? 1 : 0} ${d * 14} 0`).join('');
    const one = (dy) => `<path d="M${a} ${y + dy}${over}H${b - d * 8}" fill="none" stroke="${c}" stroke-width="${i === S.step - 1 ? (n > 1 ? 4.500 : 6) : 3.500}"/><path d="M${b - d * 2} ${y + dy}l${-d * 14}-8v16Z" fill="${c}"/>`;
    const notes = Object.entries(k.now || {}).map(([id, s]) => `<text x="${x(id)}" y="${y + 23 + (n > 1 ? 6 : 0)}" text-anchor="middle" style="fill:#7ff0e2" font-size="${F - 2}" font-weight="700">${s}</text>`);
    return `<g data-row="${i}" opacity="${on ? 1 : .45}">${Array.from({ length: n }, (_, j) => one((j - (n - 1) / 2) * 9)).join('')}<text data-label x="${(a + b) / 2 + (k.seal ? 12 : 0)}" y="${y - 13 - (n - 1) * 4}" text-anchor="middle" fill="#fff6f0" font-size="${F}">${t}</text>${k.seal ? `<g data-lock="${y - 18 - (n - 1) * 4}">${LOCK}</g>` : ''}${notes.join('')}</g>`;
  }).join('');
  svg.innerHTML = `<image href="art/floor-${narrow ? 'tall' : 'wide'}.webp" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice" opacity=".7"/>${heads}${rows}`;
  keepInside(svg);
  $$('[data-lock]', svg).forEach((g) => { // the lock goes just before its label
    const t = $('[data-label]', g.parentNode); let l = t.getBBox().x - 14;
    if (l < 14) { t.setAttribute('dx', +(t.getAttribute('dx') || 0) + 14 - l); l = 14; }
    g.setAttribute('transform', `translate(${l} ${g.dataset.lock}) scale(.85)`);
  });
}
const drawScene = () => (S.view === 'net' ? drawNet() : drawSeq());
const flash = () => still.matches || S.view !== 'net' || document.hidden;
function fly(k) {
  const run = S.run, g = $('#fly'), n = at(k.n) || 1, big = Math.min(1.7, 1 + Math.log10(Math.max(1, size(k) / n / 200)) / 3.4);
  if (!g || flash()) return Promise.resolve(true);
  const pts = path(k), M = pts.indexOf(L.hub), legs = pts.length - 1, [mx, my] = [L.hub[0] + 114, L.hub[1] + 4], gap = .22, T = 750 * (legs + (n - 1) * gap) / S.speed;
  const mix = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
  return new Promise((done) => {
    const t0 = performance.now();
    const frame = (now) => {
      if (run !== S.run) { done(false); return; }
      const t = Math.min(1, (now - t0) / T), far = t * (legs + (n - 1) * gap);
      let out = '';
      if (far > M) { const u = Math.min(1, (far - M) * 1.2), [cx, cy] = mix(L.hub, [mx, my], u); out = letter(cx, cy - 34 * Math.sin(u * Math.PI), k, .8); }
      for (let j = n - 1; j >= 0; j--) {
        const p = Math.min(legs, far - j * gap); if (p < 0) continue;
        const i = Math.min(legs - 1, Math.floor(p)), [x, y] = mix(pts[i], pts[i + 1], p - i);
        out += letter(x, y - 16, k, big, k.seal && (!k.lan || (p >= 1 && p <= legs - 1)));
      }
      g.innerHTML = out;
      if (t < 1) requestAnimationFrame(frame); else { g.innerHTML = ''; done(true); }
    };
    requestAnimationFrame(frame);
  });
}

/* ---------- playback ---------- */
function sync() {
  const list = packets(), k = list[S.step - 1];
  $('#cap').textContent = S.step === 0 ? `${S.p.name}: ${list.length} packets. Press Play, and keep an eye on the magpie.` : S.step === list.length && !S.playing ? at(S.p.verdict) : at(k.say);
  $('#prog').textContent = `${S.step} of ${list.length} packets`;
  $('[data-c=play]').textContent = S.playing ? 'Pause' : S.step === list.length ? 'Replay' : 'Play';
  const lock = !!S.m && S.m.stage === 0;
  $$('#play button').forEach((b) => { b.disabled = (lock && b.dataset.c !== 'speed') || (b.dataset.c === 'prev' && !S.step) || (b.dataset.c === 'next' && S.step === list.length); });
  $$('[data-mode]').forEach((b) => { b.setAttribute('aria-pressed', +b.dataset.mode === S.mode); b.disabled = !!S.m; });
  $$('[data-view]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.view === S.view));
  drawLive(); drawFlow(); if (S.view === 'seq') drawSeq();
}
async function step() {
  const k = packets()[S.step]; if (!k) return false;
  const run = ++S.run;
  $('#cap').textContent = at(k.say); drawLive(k);
  if (!(await fly(k)) || run !== S.run) return false;
  S.step++; sync(); return true;
}
async function play() {
  if (S.playing) { S.playing = false; S.run++; $('#fly') && ($('#fly').innerHTML = ''); sync(); return; }
  if (S.step >= packets().length) S.step = 0;
  S.playing = true; sync();
  while (S.playing && S.step < packets().length) {
    if (!(await step())) return;
    const run = S.run;
    await new Promise((r) => setTimeout(r, (still.matches ? 1600 : 900) / S.speed));
    if (run !== S.run) return;
  }
  S.playing = false; sync();
}
const stop = () => { S.playing = false; S.run++; const g = $('#fly'); if (g) g.innerHTML = ''; };
$('#play').onclick = (e) => {
  const c = e.target.closest('button')?.dataset.c; if (!c) return;
  if (c === 'play') play();
  if (c === 'next') { stop(); step(); }
  if (c === 'prev') { stop(); S.step = Math.max(0, S.step - 1); sync(); }
  if (c === 'reset') { stop(); S.step = 0; sync(); }
  if (c === 'speed') { S.speed = S.speed === 1 ? 2 : S.speed === 2 ? .5 : 1; e.target.textContent = `${S.speed}×`; }
};
$('.scene2 .tools').onclick = (e) => {
  const b = e.target.closest('button'); if (!b) return;
  stop();
  if (b.dataset.view) S.view = b.dataset.view;
  if (b.dataset.mode) { S.mode = +b.dataset.mode; S.step = 0; S.open = null; if (S.tab === 'packet') S.tab = 'about'; drawSide(); }
  drawScene(); sync();
};

/* ---------- packet list and inspector ---------- */
$('#kinds').innerHTML = Object.values(KIND).map(([n, c]) => `<span><i class="dot" style="background:${c}"></i>${n}</span>`).join('') + `<span><svg width="16" height="16" viewBox="-11 -11 22 22" aria-hidden="true">${LOCK}</svg>Sealed: the magpie cannot read it today</span>`;
function drawFlow() {
  const hide = S.m && S.m.stage === 0;
  $('#flow').innerHTML = packets().map((k, i) => (hide && i >= S.step ? '' : `<li><button data-k="${i}" class="${i < S.step ? 'on' : ''} ${S.open === i && S.tab === 'packet' ? 'open' : ''}"><span class="n" style="background:${KIND[k.kind][1]}">${i + 1}</span><span class="w">${label(k.from)} to ${label(k.to)}</span><span>${at(k.info)}${k.seal ? ' <svg width="15" height="15" viewBox="-11 -11 22 22" role="img" aria-label="Sealed" style="display:inline-block;vertical-align:-2px">' + LOCK + '</svg>' : ''}</span><span class="z">${fmt(size(k))}</span></button></li>`)).join('') || '<li style="padding:4px 8px 10px">The packets appear here as you put them in order.</li>';
}
$('#flow').onclick = (e) => {
  const b = e.target.closest('[data-k]'); if (!b) return;
  S.open = +b.dataset.k; setTab('packet'); drawFlow(); $(`[data-k="${S.open}"]`)?.focus({ preventScroll: true });
  if (innerWidth < 841) $('.side').scrollIntoView({ block: 'start' });
};
let sample;
async function liveBytes() {
  if (!sample) { const { ml_kem768: kem, x25519 } = await loadCrypto(); const k = kem.keygen(); sample = { pk: k.publicKey, ct: kem.encapsulate(k.publicKey).cipherText, x: x25519.getPublicKey(x25519.utils.randomSecretKey()) }; }
  return sample;
}
function packetTab() {
  const list = packets(), k = list[S.open]; if (!k) return '<h2>Packet inspector</h2><p style="margin-top:10px">Choose a packet from the list to look inside it.</p>';
  const f = fields(k), total = size(k);
  return `<h2>${at(k.info)}</h2><p style="margin-top:8px">${at(k.say)}</p><div class="seglen" aria-hidden="true">${f.map((x) => `<i class="${x.weak ? 'w' : x.live && x.live !== 'x' ? 'l' : ''}" style="flex:${Math.max(x.bytes / total, .015)}"></i>`).join('')}</div><ul class="fields">${f.map((x) => `<li><b><span>${x.name}</span><span>${fmt(x.bytes)}</span></b>${x.weak ? '<span class="t">Breakable once the old locks fall. </span>' : ''}${x.note}${x.live ? `<code data-live="${x.live}">Making real bytes…</code>` : ''}</li>`).join('')}</ul><p style="font-size:14px;margin-top:12px">Sizes of keys, signatures and ciphertexts are exact. Other parts are typical. The bytes shown are real ones, made in your browser just now.</p><div class="row"><button class="alt" data-go="-1" ${S.open ? '' : 'disabled'}>Previous</button><button class="alt" data-go="1" ${S.open < list.length - 1 ? '' : 'disabled'}>Next</button></div>`;
}
async function fillLive() {
  const els = $$('#side [data-live]'); if (!els.length) return;
  try {
    const b = await liveBytes();
    els.forEach((e) => { const v = b[e.dataset.live], n = Math.min(32, v.length); e.textContent = Array.from(v.slice(0, n), (x) => x.toString(16).padStart(2, '0')).join(' ') + (v.length > n ? ` … and ${(v.length - n).toLocaleString('en')} more` : ''); });
  } catch { els.forEach((e) => { e.textContent = 'The crypto library did not load.'; }); }
}
const aboutTab = () => `<h2>${S.p.name}</h2><p style="margin-top:4px;color:var(--soft)">${S.p.full}</p><p>${S.p.about}</p><dl>${S.p.facts.map(([k, v]) => `<div><dt>${k}</dt><dd>${at(v)}</dd></div>`).join('')}</dl><h3 style="margin-bottom:10px">Is it ready?</h3><div class="ready">${S.p.ready.map(([k, n, t]) => `<div class="r${n}"><b>${k}: ${['not yet', 'partly', 'ready'][n]}.</b> ${t}.</div>`).join('')}</div><p><a href="${S.p.link[0]}">${S.p.link[1]}</a></p>`;

/* ---------- missions ---------- */
function missionTab() {
  const m = S.m, p = S.p, got = save.gems[`x-${p.id}`] || 0;
  if (!m) return `<h2>Mission: ${p.name}</h2><p style="margin-top:8px">${p.about}</p>${gems(got)}<p style="margin-top:14px"><b>Three steps:</b> put the packets in order, find what the magpie is after, then change the locks. No mistakes earns three crystals.</p><button data-m="start">${got ? 'Play the mission again' : 'Start the mission'}</button>`;
  const bar = `<div class="steps3" role="img" aria-label="Step ${Math.min(3, m.stage + 1)} of 3">${[0, 1, 2].map((i) => `<i class="${i < m.stage ? 'on' : ''}"></i>`).join('')}</div>`;
  if (m.stage === 3) {
    const i = PROTOCOLS.indexOf(p), next = [...PROTOCOLS.slice(i + 1), ...PROTOCOLS.slice(0, i)].find((q) => !save.gems[`x-${q.id}`]);
    return `${bar}<h2>${m.score === 3 ? 'Flawless' : m.score === 2 ? 'Well guarded' : 'Locks changed'}</h2><div style="margin:12px 0">${gems(m.score)}</div><p>${p.verdict[1]}</p><p><b>In the real world:</b> ${p.ready.map(([k, , t]) => `${k.toLowerCase()}: ${t[0].toLowerCase() === t[0] ? t : t}`).join('. ')}.</p><div class="row">${next ? `<button data-m="next" data-id="${next.id}">Next: ${next.name}</button>` : '<button data-m="mine">All protocols done. Visit the mine</button>'}<button class="alt" data-m="start">Try again</button></div>`;
  }
  const o = m.options, head = m.stage === 0 ? `<h2>What happens ${S.step ? 'next' : 'first'}?</h2><p style="margin-top:8px">Packet ${S.step + 1} of ${packets().length}.</p>` : m.stage === 1 ? `<h2>Think like the magpie</h2><p style="margin-top:8px">${p.hunt.q}</p>` : `<h2>Change the lock</h2><p style="margin-top:8px">Choose a replacement for: <b>${p.slots[m.slot].label.toLowerCase()}</b>.</p>`;
  return `${bar}${head}<div class="opts">${o.map((x, i) => `<button class="alt" data-o="${i}" ${m.busy || m.out.has(i) ? 'disabled' : ''}>${x[0]}</button>`).join('')}</div><p class="say ${m.tone}" aria-live="polite">${m.msg}</p>${m.cont ? '<button data-m="cont">Continue</button>' : ''}<p style="margin-top:14px"><button class="alt" data-m="quit">Leave the mission</button></p>`;
}
function deal() {
  const m = S.m, p = S.p; m.out = new Set(); m.missed = false; m.cont = false; m.busy = false;
  if (m.stage === 0) {
    const list = packets(), k = list[S.step], name = (q) => `${label(q.from)}: ${at(q.info)}`, seen = new Set([name(k)]);
    const later = shuffle(list.slice(S.step + 1).filter((q) => !seen.has(name(q)) && seen.add(name(q)))).map((q) => [name(q), 0, 'That comes later. Something has to happen first.']);
    m.options = shuffle([[name(k), 1], ...[...later, ...shuffle(p.decoys).map((d) => [d, 0, 'That never happens in this protocol, and the magpie would love it.'])].slice(0, 2)]);
  } else {
    const h = m.stage === 1 ? p.hunt : p.slots[m.slot];
    m.options = shuffle([[h.right, 1], ...shuffle(h.wrong || h.opts).map(([t, why]) => [t, 0, why])]);
  }
}
async function answer(i) {
  const m = S.m, [, ok, why] = m.options[i];
  if (!ok) { if (!m.missed) m.wrong++; m.missed = true; m.out.add(i); m.msg = why; m.tone = 'bad'; drawSide(); return; }
  m.busy = true; m.tone = 'good'; m.msg = m.stage === 0 ? 'Right.' : m.stage === 1 ? `Right. ${S.p.hunt.why}` : 'Right.';
  if (m.stage === 0) {
    drawSide(); await step(); if (S.m !== m) return;
    if (S.step === packets().length) { m.stage = 1; m.msg = 'In the right order. The magpie has a copy of everything.'; }
    deal(); sync(); drawSide(); $('#side [data-o]')?.focus({ preventScroll: true }); return;
  }
  m.options.forEach((_, j) => m.out.add(j)); m.cont = true; drawSide(); $('[data-m=cont]').focus({ preventScroll: true });
}
function onward() {
  const m = S.m; m.msg = ''; m.tone = '';
  if (m.stage === 1) { m.stage = 2; m.slot = 0; } else if (++m.slot >= S.p.slots.length) {
    m.stage = 3; m.score = byMistakes(m.wrong); const id = `x-${S.p.id}`;
    save.gems[id] = Math.max(save.gems[id] || 0, m.score); store(); tally(); drawList();
    S.mode = 1; S.step = 0; S.open = null; drawScene(); drawSide(); play(); return;
  }
  deal(); drawSide(); $('#side [data-o]')?.focus({ preventScroll: true });
}
function begin() { stop(); S.mode = 0; S.step = 0; S.open = null; S.m = { stage: 0, wrong: 0, msg: '', tone: '' }; deal(); drawScene(); sync(); drawSide(); }

function drawSide() {
  $$('.tabs button').forEach((b) => b.setAttribute('aria-selected', b.dataset.tab === S.tab));
  $('#side').innerHTML = S.tab === 'mission' ? missionTab() : S.tab === 'about' ? aboutTab() : packetTab();
  if (S.tab === 'packet') fillLive();
}
const setTab = (t) => { S.tab = t; drawSide(); drawFlow(); };
$('.tabs').onclick = (e) => { const b = e.target.closest('button'); if (b) setTab(b.dataset.tab); };
$('#side').onclick = (e) => {
  const b = e.target.closest('button'); if (!b || b.disabled) return;
  if (b.dataset.o) answer(+b.dataset.o);
  else if (b.dataset.go) { S.open += +b.dataset.go; drawSide(); drawFlow(); }
  else if (b.dataset.m === 'start') begin();
  else if (b.dataset.m === 'cont') onward();
  else if (b.dataset.m === 'next') location.hash = b.dataset.id;
  else if (b.dataset.m === 'mine') location.hash = 'mine';
  else if (b.dataset.m === 'quit') { stop(); S.m = null; S.step = 0; drawScene(); sync(); drawSide(); }
};

/* ---------- list, rank, routing ---------- */
function drawList() {
  const q = $('#find').value.trim().toLowerCase(), hit = PROTOCOLS.filter((p) => `${p.name} ${p.full} ${p.group}`.toLowerCase().includes(q));
  $('#plist').innerHTML = [...new Set(hit.map((p) => p.group))].map((g) => `<h2>${g}</h2>${hit.filter((p) => p.group === g).map((p) => `<button data-id="${p.id}" ${p === S.p ? 'aria-current="true"' : ''}><span>${p.name}</span><small>${p.full}</small>${gems(save.gems[`x-${p.id}`] || 0)}</button>`).join('')}`).join('') || '<p style="padding:14px">Nothing by that name.</p>';
}
$('#find').oninput = drawList;
$('#plist').onclick = (e) => { const b = e.target.closest('[data-id]'); if (b) location.hash = b.dataset.id; };
function tally() {
  const max = (PROTOCOLS.length + STAGES.length) * 3, n = [...PROTOCOLS.map((p) => `x-${p.id}`), ...STAGES.map(([id]) => id)].reduce((t, id) => t + (save.gems[id] || 0), 0);
  $('#rank').textContent = RANKS.findLast(([k]) => n >= k)[1]; $('#total').textContent = `${n} of ${max} crystals`; $('#meter').style.width = `${n / max * 100}%`;
}
addEventListener('lq:gems', tally);
function route() {
  const h = location.hash.slice(1), k = STAGES.findIndex(([id]) => id === h), page = k >= 0 ? 'stage' : h === 'facts' ? 'facts' : h === 'mine' ? 'map' : 'explorer';
  stop();
  for (const id of ['explorer', 'map', 'stage', 'facts']) document.getElementById(id).hidden = id !== page;
  const nav = page === 'stage' || page === 'map' ? 'mine' : page;
  $$('[data-nav]').forEach((a) => { if (a.dataset.nav === nav) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  if (page === 'explorer') {
    const p = PROTOCOLS.find((x) => x.id === h) || S.p;
    if (p !== S.p) Object.assign(S, { p, mode: 0, step: 0, open: null, tab: 'mission', m: null });
    drawList(); drawScene(); sync(); drawSide();
    const cur = $('#plist [aria-current]'), box = $('#plist'); if (cur && box.scrollWidth > box.clientWidth) box.scrollLeft = cur.offsetLeft - box.offsetLeft - 20;
  }
  if (page === 'stage') { openStage(k); $('#title').focus({ preventScroll: true }); } else scrollTo(0, 0);
}
addEventListener('hashchange', route);
addEventListener('keydown', (e) => {
  if ($('#explorer').hidden || e.target.closest('input,button,a') || e.ctrlKey || e.metaKey || e.altKey) return;
  const c = { ' ': 'play', ArrowRight: 'next', ArrowLeft: 'prev' }[e.key];
  if (c) { e.preventDefault(); $(`[data-c=${c}]`).click(); }
  if (e.key === '/') { e.preventDefault(); $('#find').focus(); }
});
let wide; new ResizeObserver(() => { const w = $('#net').clientWidth >= 560; if (w !== wide && $('#net').clientWidth) { wide = w; stop(); drawScene(); sync(); } }).observe($('#net'));
tally(); route();
}
