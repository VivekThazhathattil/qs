/* Core: storage, preferences, progress, dialogs, quiz, keyboard, lightbox. Classic script (works from file://). */
(function () {
'use strict';
var D = document, H = D.documentElement, ROOT = H.dataset.root || '', DATA = window.ITSF_DATA || { chapters: [], parts: [], q: {}, order: [] };
var $ = function (s, r) { return (r || D).querySelector(s); };
var $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
var mem = {};
function ld(k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return mem[k] || d; } }
function sv(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { mem[k] = v; } }
function ss(k, v) { try { if (v === undefined) return JSON.parse(sessionStorage.getItem(k)); sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) { return mem['s' + k]; } }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function qurl(id) { return ROOT + 'q/' + id + '.html'; }
var Q = {}, QS = DATA.q || {};
Object.keys(QS).forEach(function (id) { var a = QS[id]; Q[id] = { id: id, label: a[0], ch: a[1], sec: a[2], f: a[3], w: a[4] }; });
var CH = {}; DATA.chapters.forEach(function (c) { CH[c.n] = c; });

/* preferences */
var prefs = ld('itsf.prefs', {});
function savePrefs() { sv('itsf.prefs', prefs); }
function resolveTheme() { var t = prefs.theme || 'auto'; return t === 'auto' ? (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light') : t; }
function applyPrefs() {
  H.dataset.theme = resolveTheme();
  H.style.fontSize = prefs.fs ? prefs.fs + '%' : '';
  if (prefs.font) H.dataset.font = prefs.font; else delete H.dataset.font;
  if (prefs.w) H.dataset.w = prefs.w; else delete H.dataset.w;
  H.classList.toggle('tf', prefs.tf !== false);
}
function setPref(k, v) { prefs[k] = v; savePrefs(); applyPrefs(); }
try { matchMedia('(prefers-color-scheme:dark)').addEventListener('change', applyPrefs); } catch (e) {}

/* progress: {id:{s:'u'|'r', b:1}} */
var prog = ld('itsf.prog', {});
function pget(id) { return prog[id] || {}; }
function pset(id, patch) {
  var p = Object.assign({}, prog[id], patch);
  if (!p.s) delete p.s; if (!p.b) delete p.b;
  if (p.s || p.b) prog[id] = p; else delete prog[id];
  sv('itsf.prog', prog); paint(); D.dispatchEvent(new CustomEvent('itsf:prog', { detail: id }));
}
function counts(ch) {
  var u = 0, r = 0, b = 0, ids = ch ? CH[ch].q : DATA.order;
  ids.forEach(function (id) { var p = prog[id]; if (p) { if (p.s === 'u') u++; if (p.s === 'r') r++; if (p.b) b++; } });
  return { u: u, r: r, b: b, n: ids.length };
}
function paint(root) {
  $$('[data-qid]', root).forEach(function (e) { var p = prog[e.dataset.qid] || {}; e.dataset.s = p.s || ''; e.dataset.b = p.b ? '1' : ''; });
  $$('[data-ring]', root).forEach(function (e) {
    var c = counts(e.dataset.ring === 'all' ? 0 : +e.dataset.ring), pct = c.n ? Math.round(100 * c.u / c.n) : 0;
    e.style.setProperty('--p', pct); e.lastElementChild.textContent = pct + '%';
    e.setAttribute('aria-label', c.u + ' of ' + c.n + ' understood');
  });
  $$('[data-count]', root).forEach(function (e) {
    var c = counts(e.dataset.ch ? +e.dataset.ch : 0); e.textContent = c[e.dataset.count];
  });
}
function lastGet() { return ld('itsf.last', null); }
function lastSet(o) { sv('itsf.last', o); }

/* toast */
var toastEl, toastT;
function toast(msg) {
  if (!toastEl) { toastEl = D.createElement('div'); toastEl.className = 'toast'; toastEl.setAttribute('role', 'status'); D.body.appendChild(toastEl); }
  toastEl.textContent = msg; toastEl.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 1800);
}

/* dialogs */
var dlgs = {};
function dialog(id, html, cls) {
  var d = dlgs[id];
  if (!d) {
    d = dlgs[id] = D.createElement('dialog'); d.id = 'dlg-' + id; if (cls) d.className = cls;
    d.addEventListener('click', function (e) { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
    D.body.appendChild(d);
  }
  d.innerHTML = html;
  if (!d.open) { if (d.showModal) d.showModal(); else d.setAttribute('open', ''); }
  return d;
}
var X = '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-x"/></svg>';
function closeBtn() { return '<button class="ib" data-close aria-label="Close">' + X + '</button>'; }

function help() {
  var k = [['j / →', 'Next question'], ['k / ←', 'Previous question'], ['Space', 'Reveal answer (key result first, then full)'], ['u', 'Mark understood'], ['r', 'Mark review later'], ['b', 'Bookmark'], ['n', 'Next in section'], ['/', 'Search all questions'], ['q', 'Quiz me'], ['d', 'Toggle dark mode'], ['t', 'Toggle try-first'], ['s', 'Settings'], ['?', 'This help']];
  dialog('help', '<div class="dlg"><h2>Keyboard shortcuts ' + closeBtn() + '</h2><table>' + k.map(function (r) { return '<tr><td><kbd>' + r[0].replace(/ \/ /g, '</kbd> <kbd>') + '</kbd></td><td>' + r[1] + '</td></tr>'; }).join('') + '</table><p class="mut">Click a displayed equation to copy its TeX. Click a figure to zoom.</p></div>');
}

function seg(name, opts, cur) {
  return '<div class="row2" data-seg="' + name + '">' + opts.map(function (o) { return '<button class="btn sm" aria-pressed="' + (String(o[0]) === String(cur)) + '" data-v="' + o[0] + '">' + o[1] + '</button>'; }).join('') + '</div>';
}
function settings() {
  var d = dialog('set', '<div class="dlg"><h2>Settings ' + closeBtn() + '</h2>' +
    '<h3>Theme</h3>' + seg('theme', [['auto', 'Auto'], ['light', 'Light'], ['dark', 'Dark']], prefs.theme || 'auto') +
    '<h3>Text size</h3><div class="row2"><button class="btn sm" data-fs="-5" aria-label="Smaller text">A&minus;</button><b id="fsv">' + (prefs.fs || 100) + '%</b><button class="btn sm" data-fs="5" aria-label="Larger text">A+</button><button class="btn sm" data-fs="0">Reset</button></div>' +
    '<h3>Font</h3>' + seg('font', [['', 'Literata'], ['source', 'Source Serif'], ['newsreader', 'Newsreader'], ['lora', 'Lora'], ['fraunces', 'Fraunces'], ['inter', 'Inter'], ['system', 'System UI'], ['charter', 'Charter'], ['plex', 'IBM Plex Sans'], ['opensans', 'Open Sans']], prefs.font || '') +
    '<h3>Reading width</h3>' + seg('w', [['narrow', 'Narrow'], ['', 'Default'], ['wide', 'Wide']], prefs.w || '') +
    '<h3>Study</h3><label><input type="checkbox" id="tfc"' + (prefs.tf !== false ? ' checked' : '') + '> Try first: hide answers until I reveal them</label>' +
    '<h3>Progress <span class="mut">(kept in this browser; share to move it)</span></h3><div class="row2"><button class="btn sm" data-act="exp">Export</button><button class="btn sm" data-act="imp">Import</button><button class="btn sm" data-act="share">Share link / QR</button><button class="btn sm" data-act="reset">Reset</button><input type="file" accept="application/json" hidden id="impf"></div>' +
    (location.protocol.indexOf('http') === 0 && 'serviceWorker' in navigator ? '<h3>Offline</h3><div class="row2"><button class="btn sm" data-act="off">Save all pages for offline use</button></div>' : '') + '</div>');
  if (d.dataset.b) return; d.dataset.b = 1;
  d.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.fs !== undefined) { var v = +b.dataset.fs; setPref('fs', v ? Math.min(140, Math.max(80, (prefs.fs || 100) + v)) : 0); $('#fsv', d).textContent = (prefs.fs || 100) + '%'; }
    var s = b.closest('[data-seg]'); if (s && b.dataset.v !== undefined) { setPref(s.dataset.seg, b.dataset.v); $$('button', s).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); }
    var a = b.dataset.act;
    if (a === 'share') { d.close(); shareProg(); } if (a === 'exp') exportProg(); if (a === 'imp') $('#impf', d).click();
    if (a === 'reset' && confirm('Erase all understood / review / bookmark marks in this browser?')) { prog = {}; sv('itsf.prog', prog); sv('itsf.last', null); paint(); toast('Progress reset'); }
    if (a === 'off') offline();
  });
  d.addEventListener('change', function (e) {
    if (e.target.id === 'tfc') setPref('tf', e.target.checked);
    if (e.target.id === 'impf' && e.target.files[0]) { var f = new FileReader(); f.onload = function () { try { var o = JSON.parse(f.result); if (o.prog) { prog = o.prog; sv('itsf.prog', prog); if (o.last) lastSet(o.last); paint(); toast('Progress imported'); } else throw 0; } catch (x) { toast('Not a valid progress file'); } }; f.readAsText(e.target.files[0]); }
  });
}
function exportProg() {
  var a = D.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ v: 1, prog: prog, last: lastGet() }, null, 1)], { type: 'application/json' }));
  a.download = 'itsf-progress.json'; D.body.appendChild(a); a.click(); a.remove(); toast('Progress exported');
}
/* Minimal QR Code encoder: byte mode, error correction L, versions 1-40 (after Nayuki's reference algorithm). */
function qrEncode(text) {
  var EC = [7,10,15,20,26,18,20,24,30,18,20,24,26,30,22,24,28,30,28,28,28,28,30,30,26,28,30,30,30,30,30,30,30,30,30,30,30,30,30,30];
  var NB = [1,1,1,1,1,2,2,2,2,4,4,4,4,4,6,6,6,6,7,8,8,9,9,10,12,12,12,13,14,15,16,17,18,19,19,20,21,22,24,25];
  var data = Array.prototype.slice.call(new TextEncoder().encode(text));
  function rawMods(v) {
    var r = (16 * v + 128) * v + 64;
    if (v >= 2) { var n = Math.floor(v / 7) + 2; r -= (25 * n - 10) * n - 55; if (v >= 7) r -= 36; }
    return r;
  }
  function dataCw(v) { return Math.floor(rawMods(v) / 8) - EC[v - 1] * NB[v - 1]; }
  var ver, i, j;
  for (ver = 1; ; ver++) {
    if (ver > 40) return null;
    if (4 + (ver < 10 ? 8 : 16) + 8 * data.length <= dataCw(ver) * 8) break;
  }
  var bits = [];
  function put(val, len) { for (var k = len - 1; k >= 0; k--) bits.push((val >>> k) & 1); }
  put(4, 4); put(data.length, ver < 10 ? 8 : 16); data.forEach(function (b) { put(b, 8); });
  var cap = dataCw(ver) * 8;
  put(0, Math.min(4, cap - bits.length)); put(0, (8 - bits.length % 8) % 8);
  for (var pad = 0xEC; bits.length < cap; pad ^= 0xEC ^ 0x11) put(pad, 8);
  var cw = []; for (i = 0; i < bits.length; i += 8) { var x = 0; for (j = 0; j < 8; j++) x = x << 1 | bits[i + j]; cw.push(x); }
  /* Reed-Solomon over GF(256), polynomial 0x11D */
  function mul(a, b) { var z = 0; for (var k = 7; k >= 0; k--) { z = (z << 1) ^ ((z >>> 7) * 0x11D); z ^= ((b >>> k) & 1) * a; } return z; }
  function divisor(deg) { var r = []; for (var k = 0; k < deg - 1; k++) r.push(0); r.push(1); var root = 1; for (k = 0; k < deg; k++) { for (var m = 0; m < deg; m++) { r[m] = mul(r[m], root); if (m + 1 < deg) r[m] ^= r[m + 1]; } root = mul(root, 2); } return r; }
  function remainder(d, div) { var r = div.map(function () { return 0; }); d.forEach(function (b) { var f = b ^ r.shift(); r.push(0); div.forEach(function (c, k) { r[k] ^= mul(c, f); }); }); return r; }
  var nb = NB[ver - 1], eb = EC[ver - 1], raw = Math.floor(rawMods(ver) / 8), nshort = nb - raw % nb, sl = Math.floor(raw / nb), div = divisor(eb), blocks = [], k = 0;
  for (i = 0; i < nb; i++) { var dl = sl - eb + (i < nshort ? 0 : 1), dat = cw.slice(k, k + dl); k += dl; var ecc = remainder(dat, div); if (i < nshort) dat.push(0); blocks.push(dat.concat(ecc)); }
  var out = [];
  for (i = 0; i < blocks[0].length; i++) blocks.forEach(function (b, bi) { if (i !== sl - eb || bi >= nshort) out.push(b[i]); });
  /* matrix */
  var size = ver * 4 + 17, M = [], F = [];
  for (i = 0; i < size; i++) { M.push(new Array(size).fill(false)); F.push(new Array(size).fill(false)); }
  function setF(x, y, d) { M[y][x] = d; F[y][x] = true; }
  for (i = 0; i < size; i++) { setF(6, i, i % 2 === 0); setF(i, 6, i % 2 === 0); }
  function finder(cx, cy) { for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) { var d = Math.max(Math.abs(dx), Math.abs(dy)), x = cx + dx, y = cy + dy; if (x >= 0 && x < size && y >= 0 && y < size) setF(x, y, d !== 2 && d !== 4); } }
  finder(3, 3); finder(size - 4, 3); finder(3, size - 4);
  var al = []; if (ver > 1) { var na = Math.floor(ver / 7) + 2, step = ver === 32 ? 26 : Math.ceil((ver * 4 + 4) / (na * 2 - 2)) * 2; al = [6]; for (var pos = size - 7; al.length < na; pos -= step) al.splice(1, 0, pos); }
  al.forEach(function (ax, a) { al.forEach(function (ay, b) { if ((a === 0 && b === 0) || (a === 0 && b === al.length - 1) || (a === al.length - 1 && b === 0)) return; for (var dy = -2; dy <= 2; dy++) for (var dx = -2; dx <= 2; dx++) setF(ax + dx, ay + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1); }); });
  function drawFormat(mask) {
    var d = 1 << 3 | mask, r = d; for (var q = 0; q < 10; q++) r = (r << 1) ^ ((r >>> 9) * 0x537);
    var b = (d << 10 | r) ^ 0x5412, g = function (n) { return ((b >>> n) & 1) !== 0; }, q;
    for (q = 0; q <= 5; q++) setF(8, q, g(q)); setF(8, 7, g(6)); setF(8, 8, g(7)); setF(7, 8, g(8)); for (q = 9; q < 15; q++) setF(14 - q, 8, g(q));
    for (q = 0; q < 8; q++) setF(size - 1 - q, 8, g(q)); for (q = 8; q < 15; q++) setF(8, size - 15 + q, g(q)); setF(8, size - 8, true);
  }
  drawFormat(0);
  if (ver >= 7) { var rm = ver; for (i = 0; i < 12; i++) rm = (rm << 1) ^ ((rm >>> 11) * 0x1F25); var vb = ver << 12 | rm; for (i = 0; i < 18; i++) { var bt = ((vb >>> i) & 1) !== 0, a = size - 11 + i % 3, bb = Math.floor(i / 3); setF(a, bb, bt); setF(bb, a, bt); } }
  var idx = 0;
  for (var right = size - 1; right >= 1; right -= 2) { if (right === 6) right = 5; for (var v = 0; v < size; v++) for (j = 0; j < 2; j++) { var x2 = right - j, up = ((right + 1) & 2) === 0, y2 = up ? size - 1 - v : v; if (!F[y2][x2] && idx < out.length * 8) { M[y2][x2] = ((out[idx >>> 3] >>> (7 - (idx & 7))) & 1) !== 0; idx++; } } }
  function applyMask(m) { for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) { var inv; switch (m) { case 0: inv = (x + y) % 2 === 0; break; case 1: inv = y % 2 === 0; break; case 2: inv = x % 3 === 0; break; case 3: inv = (x + y) % 3 === 0; break; case 4: inv = (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0; break; case 5: inv = x * y % 2 + x * y % 3 === 0; break; case 6: inv = (x * y % 2 + x * y % 3) % 2 === 0; break; default: inv = ((x + y) % 2 + x * y % 3) % 2 === 0; } if (!F[y][x] && inv) M[y][x] = !M[y][x]; } }
  function penalty() {
    var p = 0, y, x, dark = 0;
    for (y = 0; y < size; y++) for (var t = 0; t < 2; t++) { var run = 1; for (x = 1; x < size; x++) { var c = t ? M[x][y] : M[y][x], pc = t ? M[x - 1][y] : M[y][x - 1]; if (c === pc) { run++; if (run === 5) p += 3; else if (run > 5) p++; } else run = 1; } }
    for (y = 0; y < size - 1; y++) for (x = 0; x < size - 1; x++) { var c0 = M[y][x]; if (c0 === M[y][x + 1] && c0 === M[y + 1][x] && c0 === M[y + 1][x + 1]) p += 3; }
    M.forEach(function (r) { r.forEach(function (c) { if (c) dark++; }); });
    p += (Math.ceil(Math.abs(dark * 20 - size * size * 10) / (size * size)) - 1) * 10; return p;
  }
  var best = 0, bp = 1e9; for (i = 0; i < 8; i++) { applyMask(i); drawFormat(i); var pp = penalty(); if (pp < bp) { bp = pp; best = i; } applyMask(i); }
  applyMask(best); drawFormat(best);
  return { size: size, version: ver, mask: best, get: function (x, y) { return M[y][x]; }, rows: M };
}
function qrSvg(q, px) {
  var b = 4, n = q.size + 2 * b, d = '';
  for (var y = 0; y < q.size; y++) for (var x = 0; x < q.size; x++) if (q.get(x, y)) d += 'M' + (x + b) + ',' + (y + b) + 'h1v1h-1z';
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + n + ' ' + n + '" width="' + (px || 240) + '" height="' + (px || 240) + '" shape-rendering="crispEdges" role="img" aria-label="QR code"><rect width="100%" height="100%" fill="#fff"/><path d="' + d + '" fill="#000"/></svg>';
}

/* Share progress: compact text -> deflate -> base64url, as a link and a QR code */
function p2(n) { return n < 10 ? '0' + n : '' + n; }
function pEnc() {
  var g = {};
  Object.keys(prog).forEach(function (id) {
    var m = /^ch(\d+)-q(\d+)$/.exec(id); if (!m) return; var p = prog[id];
    [p.s, p.b ? 'b' : ''].forEach(function (k) { if (k) { var key = +m[1] + k; (g[key] = g[key] || []).push(+m[2]); } });
  });
  return Object.keys(g).map(function (key) {
    var a = g[key].sort(function (x, y) { return x - y; }), r = [], i = 0;
    while (i < a.length) { var j = i; while (j + 1 < a.length && a[j + 1] === a[j] + 1) j++; r.push(j > i ? a[i] + '-' + a[j] : '' + a[i]); i = j + 1; }
    return key + ':' + r.join(',');
  }).join('~');
}
function pDec(t) {
  var o = {};
  t.split('~').forEach(function (s) {
    var m = /^(\d+)([urb]):([\d,\-]*)$/.exec(s); if (!m) return;
    m[3].split(',').forEach(function (r) {
      var ab = r.split('-').map(Number), lo = ab[0], hi = ab.length > 1 ? ab[1] : ab[0];
      if (!(lo >= 0 && hi >= lo && hi - lo < 100000)) return;
      for (var q = lo; q <= hi; q++) { var id = 'ch' + p2(+m[1]) + '-q' + p2(q), p = o[id] = o[id] || {}; if (m[2] === 'b') p.b = 1; else p.s = m[2]; }
    });
  });
  return o;
}
function pcount(o) { var u = 0, r = 0, b = 0; Object.keys(o).forEach(function (id) { var p = o[id]; if (p.s === 'u') u++; if (p.s === 'r') r++; if (p.b) b++; }); return { u: u, r: r, b: b }; }
function b64u(u8) { var s = ''; for (var i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
function unb64u(t) { var s = atob(t.replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; }
function bEnc() {
  var L = { u: [], r: [], b: [] }, out = [];
  Object.keys(prog).forEach(function (id) { var m = /^ch(\d+)-q(\d+)$/.exec(id); if (!m || +m[2] > 1023) return; var k = m[1] * 1024 + +m[2], p = prog[id]; if (p.s === 'u' || p.s === 'r') L[p.s].push(k); if (p.b) L.b.push(k); });
  function vi(n) { while (n >= 128) { out.push(n % 128 + 128); n = Math.floor(n / 128); } out.push(n); }
  ['u', 'r', 'b'].forEach(function (t) { var a = L[t].sort(function (x, y) { return x - y; }), prev = 0; vi(a.length); a.forEach(function (k) { vi(k - prev); prev = k; }); });
  return new Uint8Array(out);
}
function bDec(u8) {
  var o = {}, i = 0;
  function vi() { var n = 0, m = 1, b; do { b = u8[i++]; if (b === undefined) throw 0; n += (b & 127) * m; m *= 128; } while (b & 128); return n; }
  ['u', 'r', 'b'].forEach(function (t) { var c = vi(), k = 0; if (c > 100000) throw 0; for (var x = 0; x < c; x++) { k += vi(); var id = 'ch' + p2(Math.floor(k / 1024)) + '-q' + p2(k % 1024), p = o[id] = o[id] || {}; if (t === 'b') p.b = 1; else p.s = t; } });
  return o;
}
function defl(u8) { return new Response(new Blob([u8]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer().then(function (b) { return new Uint8Array(b); }); }
function pack() {
  var cands = [['p', new TextEncoder().encode(pEnc())], ['q', bEnc()]];
  if (!window.CompressionStream) return Promise.resolve(cands.map(function (c) { return c[0] + b64u(c[1]); }).sort(function (a, b) { return a.length - b.length; })[0]);
  return Promise.all(cands.map(function (c) { return defl(c[1]).then(function (z) { return z.length < c[1].length ? [c[0] === 'p' ? 'z' : 'y', z] : c; }); })).then(function (r) { return r.map(function (c) { return c[0] + b64u(c[1]); }).sort(function (a, b) { return a.length - b.length; })[0]; });
}
function unpack(tok) {
  var u = unb64u(tok.slice(1)), t = tok[0], z = t === 'z' || t === 'y';
  return (z ? new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer().then(function (b) { return new Uint8Array(b); }) : Promise.resolve(u)).then(function (r) { return t === 'p' || t === 'z' ? pDec(new TextDecoder().decode(r)) : bDec(r); });
}
function shareLink(tok) { return new URL(ROOT + 'index.html', location.href).href + '#p=' + tok; }
function shareProg() {
  var n = Object.keys(prog).length;
  if (!n) { toast('No progress marks to share yet'); return; }
  pack().then(function (tok) {
    var url = shareLink(tok), q = qrEncode(url), c = pcount(prog);
    var d = dialog('share', '<div class="dlg"><h2>Share progress ' + closeBtn() + '</h2>' +
      '<p class="mut">' + c.u + ' understood, ' + c.r + ' review, ' + c.b + ' bookmarked. Open this link, or scan the code, on another device and choose Merge. Nothing is sent to a server: the progress is inside the link itself.</p>' +
      (q ? '<div class="qrbox">' + qrSvg(q, 260) + '</div>' : '<p class="mut">Too much progress to fit in a QR code. Use the link below, or Export a file in Settings.</p>') +
      '<textarea readonly rows="3" class="plink" id="plink"></textarea><div class="row2"><button class="btn sm" data-act="copylink">Copy link</button></div></div>');
    $('#plink', d).value = url;
    if (!d.dataset.b) { d.dataset.b = 1; d.addEventListener('click', function (e) { var b = e.target.closest('[data-act="copylink"]'); if (!b) return; var t = $('#plink', d); t.select(); (navigator.clipboard ? navigator.clipboard.writeText(t.value) : Promise.reject()).then(function () { toast('Link copied'); }, function () { try { D.execCommand('copy'); toast('Link copied'); } catch (x) { toast('Select and copy the link'); } }); }); }
  });
}
function importLink() {
  var m = /^#p=([pzqy][A-Za-z0-9_\-]*)$/.exec(location.hash); if (!m) return;
  history.replaceState(null, '', location.pathname + location.search);
  unpack(m[1]).then(function (inc) {
    var ids = Object.keys(inc), c = pcount(inc);
    if (!ids.length) throw 0;
    var d = dialog('imp', '<div class="dlg"><h2>Progress in this link ' + closeBtn() + '</h2><p>' + c.u + ' understood, ' + c.r + ' review, ' + c.b + ' bookmarked.</p>' +
      '<p class="mut"><b>Merge</b> keeps what you already marked here and adds these. <b>Replace</b> discards this browser\u2019s marks first.</p>' +
      '<div class="row2"><button class="btn sm" data-m="merge">Merge</button><button class="btn sm" data-m="replace">Replace</button><button class="btn sm" data-close>Cancel</button></div></div>');
    d.onclick = function (e) {
      var b = e.target.closest('[data-m]'); if (!b) return;
      if (b.dataset.m === 'replace') prog = {};
      ids.forEach(function (id) { var p = Object.assign({}, prog[id]); if (inc[id].b) p.b = 1; if (inc[id].s && (b.dataset.m === 'replace' || !p.s)) p.s = inc[id].s; prog[id] = p; });
      sv('itsf.prog', prog); paint(); d.close(); toast('Progress loaded');
    };
  }).catch(function () { toast('This progress link could not be read'); });
}
function offline() {
  navigator.serviceWorker.ready.then(function (r) {
    var urls = DATA.order.map(qurl).concat(DATA.chapters.map(function (c) { return ROOT + 'chapters/' + c.slug + '.html'; }), ['questions.html', 'corrections.html', 'about.html', 'cheatsheets/it.html', 'cheatsheets/tsf.html'].map(function (u) { return ROOT + u; }));
    navigator.serviceWorker.onmessage = function (e) { if (e.data && e.data.done) toast('Saved ' + e.data.done + ' pages for offline use'); };
    r.active.postMessage({ precache: urls }); toast('Saving pages in the background…');
  });
}

/* quiz */
function pool(chs, onlyReview, skipDone) {
  var ids = [];
  DATA.chapters.forEach(function (c) { if (!chs || chs.indexOf(c.n) >= 0) ids = ids.concat(c.q); });
  return ids.filter(function (id) { var s = (prog[id] || {}).s; return onlyReview ? s === 'r' : !(skipDone && s === 'u'); });
}
function quizGo(ids) {
  if (!ids.length) { toast('No questions match that selection'); return; }
  var z = ss('itsf.quiz') || {}, seen = z.seen || [];
  var left = ids.filter(function (i) { return seen.indexOf(i) < 0 && i !== z.cur; });
  if (!left.length) { seen = []; left = ids.filter(function (i) { return i !== z.cur; }); if (!left.length) left = ids; }
  var id = left[Math.floor(Math.random() * left.length)];
  seen.push(id); ss('itsf.quiz', { pool: ids, cur: id, seen: seen });
  location.href = qurl(id);
}
function quizNext() { var z = ss('itsf.quiz'); if (z) quizGo(z.pool); }
function quizDialog(pre) {
  var c = counts(), html = '<div class="dlg"><h2>Quiz me ' + closeBtn() + '</h2><p class="mut">A random question, answer hidden. Think first, then reveal.</p><h3>Chapters</h3><div class="chk">' +
    DATA.chapters.map(function (ch) { return '<label><input type="checkbox" value="' + ch.n + '"' + (!pre || pre.indexOf(ch.n) >= 0 ? ' checked' : '') + '> Ch ' + ch.n + '</label>'; }).join('') + '</div>' +
    '<div class="row2"><button class="btn sm" data-all="1">All</button><button class="btn sm" data-all="0">None</button></div><h3>Options</h3>' +
    '<label><input type="checkbox" id="qd" checked> Skip questions marked understood</label><label><input type="checkbox" id="qr"> Only my review-later pile (' + c.r + ')</label>' +
    '<p><button class="btn pri" data-go>Start quiz</button></p></div>';
  var d = dialog('quiz', html);
  if (d.dataset.b) return; d.dataset.b = 1;
  d.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.all) $$('.chk input', d).forEach(function (i) { i.checked = b.dataset.all === '1'; });
    if (b.hasAttribute('data-go')) quizGo(pool($$('.chk input:checked', d).map(function (i) { return +i.value; }), $('#qr', d).checked, $('#qd', d).checked));
  });
}

/* lightbox with zoom/pan */
function lightbox(img) {
  var fig = img.closest('figure'), cap = fig && $('figcaption', fig), s = 1, x = 0, y = 0, pts = {}, d0 = 0;
  var d = dialog('lb', '<div class="lb-stage"><img src="' + esc(img.currentSrc || img.src) + '" alt="' + esc(img.alt) + '" draggable="false"></div><button class="ib lb-x" data-close aria-label="Close">' + X + '</button><div class="lb-bar"><span>' + (cap ? esc(cap.textContent) : esc(img.alt)) + '</span><button class="ib" data-z="-1" aria-label="Zoom out"><b>&minus;</b></button><button class="ib" data-z="0" aria-label="Reset zoom"><b>1:1</b></button><button class="ib" data-z="1" aria-label="Zoom in"><b>+</b></button></div>', 'lb');
  var im = $('img', d), st = $('.lb-stage', d);
  function ap() { im.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')'; }
  function zoom(f) { s = Math.min(8, Math.max(1, s * f)); if (s === 1) x = y = 0; ap(); }
  d.onclick = function (e) {
    var z = e.target.closest('[data-z]');
    if (z) { z.dataset.z === '0' ? (s = 1, x = y = 0, ap()) : zoom(z.dataset.z === '1' ? 1.4 : 1 / 1.4); return; }
    if (e.target === d || e.target.closest('[data-close]') || (e.target === st && s === 1)) d.close();
  };
  st.onwheel = function (e) { e.preventDefault(); zoom(e.deltaY < 0 ? 1.15 : 1 / 1.15); };
  st.ondblclick = function () { s > 1 ? (s = 1, x = y = 0) : (s = 2.5); ap(); };
  st.onpointerdown = function (e) { st.setPointerCapture(e.pointerId); pts[e.pointerId] = [e.clientX, e.clientY]; d0 = 0; st.style.cursor = 'grabbing'; };
  st.onpointermove = function (e) {
    var p = pts[e.pointerId]; if (!p) return;
    var ids = Object.keys(pts);
    if (ids.length === 2) { var o = pts[ids[0] == e.pointerId ? ids[1] : ids[0]], n = Math.hypot(e.clientX - o[0], e.clientY - o[1]); if (d0) zoom(n / d0); d0 = n; }
    else if (s > 1) { x += e.clientX - p[0]; y += e.clientY - p[1]; ap(); }
    pts[e.pointerId] = [e.clientX, e.clientY];
  };
  st.onpointerup = st.onpointercancel = function (e) { delete pts[e.pointerId]; d0 = 0; st.style.cursor = ''; };
  d.onkeydown = function (e) { if (e.key === '+' || e.key === '=') zoom(1.4); if (e.key === '-') zoom(1 / 1.4); if (e.key === '0') { s = 1; x = y = 0; ap(); } };
}

/* copy equation TeX */
function copyText(t) {
  var done = function () { toast('TeX copied'); };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(done, fb); else fb();
  function fb() { var a = D.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;opacity:0'; D.body.appendChild(a); a.select(); try { D.execCommand('copy'); done(); } catch (e) {} a.remove(); }
}

/* keyboard */
var keys = {};
function key(k, fn) { keys[k] = fn; }
D.addEventListener('keydown', function (e) {
  if (e.ctrlKey || e.metaKey || e.altKey || D.querySelector('dialog[open]')) return;
  var t = e.target, tag = t.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || t.isContentEditable) return;
  if (e.key === ' ' && (tag === 'BUTTON' || tag === 'A')) return;
  var f = keys[e.key]; if (f && f(e) !== false) e.preventDefault();
});
key('?', help); key('s', settings); key('q', function () { quizDialog(); });
key('d', function () { setPref('theme', resolveTheme() === 'dark' ? 'light' : 'dark'); });
key('t', function () { setPref('tf', prefs.tf === false); toast('Try first: ' + (prefs.tf !== false ? 'on' : 'off')); });
key('/', function () { var i = $('#search'); if (i) i.focus(); else location.href = ROOT + 'questions.html#focus'; });

/* global clicks */
D.addEventListener('click', function (e) {
  var t = e.target, a = t.closest('[data-act]'), im = t.closest('.fig img'), m = t.closest('.math.display');
  if (im) { lightbox(im); return; }
  if (m && m.dataset.tex && !String(getSelection()).length) { copyText(m.dataset.tex); m.classList.add('copied'); setTimeout(function () { m.classList.remove('copied'); }, 500); return; }
  if (t.closest('#b-theme')) setPref('theme', resolveTheme() === 'dark' ? 'light' : 'dark');
  if (t.closest('#b-set')) settings();
  if (t.closest('#b-help')) help();
  if (t.closest('#b-quiz') || (a && a.dataset.act === 'quiz')) quizDialog(a && a.dataset.ch ? [+a.dataset.ch] : null);
  if (a && a.dataset.act === 'quiz-review') quizGo(pool(null, true));
  if (t.closest('#b-menu')) { var n = $('#nav'); var o = n.classList.toggle('open'); t.closest('#b-menu').setAttribute('aria-expanded', o); }
});
D.querySelectorAll('.math.display[data-tex]').forEach(function (m) { m.title = 'Click to copy TeX'; });

if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) navigator.serviceWorker.register(ROOT + 'sw.js').catch(function () {});

window.ITSF = { D: D, ROOT: ROOT, DATA: DATA, Q: Q, CH: CH, $: $, $$: $$, esc: esc, qurl: qurl, prefs: prefs, ld: ld, sv: sv, ss: ss, pget: pget, pset: pset, counts: counts, paint: paint, last: { get: lastGet, set: lastSet }, toast: toast, key: key, quizGo: quizGo, quizNext: quizNext, pool: pool, dialog: dialog, help: help, setPref: setPref };
applyPrefs(); paint();
D.addEventListener('DOMContentLoaded', function () { paint(); importLink(); });
})();
