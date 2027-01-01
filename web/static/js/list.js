/* Question list: instant full-text search (small inverted index), filters, URL-hash state, lazy rendering. */
(function () {
'use strict';
var I = window.ITSF, D = I.D, $ = I.$, $$ = I.$$, esc = I.esc, L = (function (c) { var o = {t: {}, d: []}; c.forEach(function (x) { Object.assign(o.t, x.t); x.d.forEach(function (d) { o.d.push(d); }); }); return o; })(window.ITSF_LISTC || []), DATA = I.DATA;
var res = $('#res'), inp = $('#search'), cnt = $('#count'), more = $('#more'), fp = $('#fp'), fbtn = $('#fbtn');
var HAS = [['fig', 1, 'Figure'], ['proof', 2, 'Proof'], ['ex', 4, 'Example'], ['corr', 8, 'Correction'], ['prob', 16, 'Problem set'], ['key', 32, 'Key result'], ['int', 64, 'Interview']];
var ST = [['n', 'New'], ['u', 'Understood'], ['r', 'Review'], ['b', 'Bookmarked']];
var S = { q: '', part: [], ch: [], st: [], has: [] };

/* ---- index ---- */
var docs = L.d, pos = {}, post = {}, tpost = {}, vocab, N = docs.length, tlen = [];
function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
function toks(s) { return norm(s).match(/[a-z0-9]{2,}/g) || []; }
function build() {
  docs.forEach(function (d, i) {
    pos[d[0]] = i; tlen[i] = d[1].length;
    toks(d[1]).forEach(function (t) { (tpost[t] = tpost[t] || {})[i] = 1; });
    toks(d[1] + ' ' + d[2]).forEach(function (t) { var p = post[t] || (post[t] = {}); p[i] = (p[i] || 0) + 1; });
  });
  vocab = Object.keys(post).sort();
}
function lower(t) { var a = 0, b = vocab.length; while (a < b) { var m = (a + b) >> 1; if (vocab[m] < t) a = m + 1; else b = m; } return a; }
function lev1(a, b) {
  if (Math.abs(a.length - b.length) > 1) return false;
  var i = 0; while (i < a.length && a[i] === b[i]) i++;
  if (a.length === b.length && a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2)) return true;
  var x = a.slice(i + 1), y = b.slice(i + 1);
  return a.length === b.length ? x === y : a.length > b.length ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
}
function search(q) {
  var ts = toks(q); if (!ts.length) return null;
  var acc = null;
  ts.forEach(function (t, k) {
    var m = {}, i = lower(t), terms = [];
    for (; i < vocab.length && vocab[i].indexOf(t) === 0 && terms.length < 300; i++) terms.push(vocab[i]);
    if (!terms.length && t.length >= 4) terms = vocab.filter(function (v) { return lev1(t, v); });
    terms.forEach(function (v) {
      var w = v === t ? 1 : .6, idf = Math.log(1 + N / Object.keys(post[v]).length), p = post[v];
      for (var d in p) { var s = w * idf * (1 + Math.log(p[d])) + (tpost[v] && tpost[v][d] ? 4 * w * idf : 0); if (!m[d] || m[d] < s) m[d] = s; }
    });
    if (!acc) acc = m; else { var n = {}; for (var d in m) if (acc[d] !== undefined) n[d] = acc[d] + m[d]; acc = n; }
  });
  return Object.keys(acc).map(function (d) { return [+d, acc[d]]; }).sort(function (a, b) { return b[1] - a[1] || a[0] - b[0]; }).map(function (x) { return docs[x[0]][0]; });
}

/* ---- state <-> hash ---- */
function fromHash() {
  S = { q: '', part: [], ch: [], st: [], has: [] };
  location.hash.slice(1).split('&').forEach(function (kv) {
    var p = kv.split('='), k = p[0], v = decodeURIComponent(p[1] || '');
    if (k === 'q') S.q = v; else if (S[k] && v) S[k] = v.split(',');
  });
}
function toHash() {
  var a = []; if (S.q) a.push('q=' + encodeURIComponent(S.q));
  ['part', 'ch', 'st', 'has'].forEach(function (k) { if (S[k].length) a.push(k + '=' + S[k].join(',')); });
  history.replaceState(null, '', location.pathname + location.search + (a.length ? '#' + a.join('&') : ''));
}

/* ---- toolbar ---- */
function chips(name, items) {
  return '<div class="fg"><span>' + name[1] + '</span><div data-g="' + name[0] + '">' + items.map(function (x) { return '<button class="chip" data-v="' + x[0] + '" aria-pressed="false">' + x[1] + '</button>'; }).join('') + '</div></div>';
}
fp.innerHTML = chips(['part', 'Part'], DATA.parts.map(function (p) { return [p.id, I.esc(p.short || p.title)]; })) +
  chips(['ch', 'Chapter'], DATA.chapters.map(function (c) { return [c.n, c.n]; })) +
  chips(['st', 'Status'], ST) + chips(['has', 'Contains'], HAS.map(function (h) { return [h[0], h[2]]; }));
function syncUI() {
  inp.value = S.q;
  $$('[data-g]', fp).forEach(function (g) { $$('button', g).forEach(function (b) { b.setAttribute('aria-pressed', S[g.dataset.g].indexOf(b.dataset.v) >= 0); }); });
  var n = S.part.length + S.ch.length + S.st.length + S.has.length;
  fbtn.textContent = n ? 'Filters (' + n + ')' : 'Filters';
}
fp.addEventListener('click', function (e) {
  var b = e.target.closest('.chip'); if (!b) return;
  var a = S[b.parentNode.dataset.g], i = a.indexOf(b.dataset.v); if (i < 0) a.push(b.dataset.v); else a.splice(i, 1);
  syncUI(); toHash(); run();
});
fbtn.addEventListener('click', function () { var o = fp.classList.toggle('open'); fbtn.setAttribute('aria-expanded', o); });
var tm; inp.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(function () { S.q = inp.value.trim(); toHash(); run(); }, 90); });
inp.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') { inp.value = ''; S.q = ''; toHash(); run(); }
  if (e.key === 'ArrowDown') { var r = $('.row', res); if (r) { r.focus(); e.preventDefault(); } }
});
cnt.addEventListener('click', function (e) { if (e.target.closest('button')) { S = { q: '', part: [], ch: [], st: [], has: [] }; syncUI(); toHash(); run(); } });
addEventListener('hashchange', function () { fromHash(); syncUI(); run(); });
I.key('j', function () { var a = D.activeElement, n = a && a.classList.contains('row') ? a.nextElementSibling : $('.row', res); while (n && !n.classList.contains('row')) n = n.nextElementSibling; if (n) n.focus(); });
I.key('k', function () { var a = D.activeElement, n = a && a.classList.contains('row') ? a.previousElementSibling : null; while (n && !n.classList.contains('row')) n = n.previousElementSibling; if (n) n.focus(); else inp.focus(); });

/* ---- results ---- */
var list = [], shown = 0, lastCh = 0, re = null, io;
var partOf = {}; DATA.chapters.forEach(function (c) { partOf[c.n] = c.part; });
function filt(ids) {
  var hm = 0; S.has.forEach(function (h) { HAS.forEach(function (x) { if (x[0] === h) hm |= x[1]; }); });
  return ids.filter(function (id) {
    var q = I.Q[id];
    if (S.part.length && S.part.indexOf(partOf[q.ch]) < 0) return false;
    if (S.ch.length && S.ch.indexOf(String(q.ch)) < 0) return false;
    if (hm && !(q.f & hm)) return false;
    if (S.st.length) {
      var p = I.pget(id), ok = S.st.some(function (s) { return s === 'n' ? !p.s : s === 'b' ? !!p.b : p.s === s; });
      if (!ok) return false;
    }
    return true;
  });
}
function run() {
  var r = S.q ? search(S.q) : null;
  list = filt(r || DATA.order);
  re = null;
  if (S.q) { var ts = toks(S.q).map(function (t) { return t.replace(/[^a-z0-9]/g, ''); }); if (ts.length) re = new RegExp('(' + ts.join('|') + ')[a-z0-9]*', 'i'); }
  res.innerHTML = ''; shown = 0; lastCh = 0;
  cnt.innerHTML = '<span>' + list.length + ' of ' + DATA.order.length + ' questions</span>' + (S.q || S.part.length || S.ch.length || S.st.length || S.has.length ? '<button>Clear all</button>' : '');
  if (!list.length) res.innerHTML = '<p class="empty">No questions match. Try fewer words or clear a filter.</p>';
  chunk(); sentinel();
}
function snippet(id) {
  var t = docs[pos[id]], tx = t[2], m = re && re.exec(tx); if (!m) return '';
  var a = Math.max(0, m.index - 60), b = Math.min(tx.length, m.index + 110);
  var s = esc((a ? '… ' : '') + tx.slice(a, b) + (b < tx.length ? ' …' : ''));
  return '<span class="sn">' + s.replace(new RegExp('(' + toks(S.q).join('|') + ')[a-z0-9]*', 'ig'), '<mark>$&</mark>') + '</span>';
}
function chunk() {
  var html = '', end = Math.min(list.length, shown + 60);
  for (; shown < end; shown++) {
    var id = list[shown], q = I.Q[id], f = [];
    if (!S.q && q.ch !== lastCh) { lastCh = q.ch; var c = I.CH[q.ch]; html += '<h2 class="chh">Chapter ' + c.n + ' &middot; ' + esc(c.title) + '</h2>'; }
    HAS.forEach(function (h) { if (q.f & h[1] && h[1] !== 32) f.push('<em>' + h[2].split(' ')[0].toLowerCase() + '</em>'); });
    html += '<a class="row" href="' + I.qurl(id) + '" data-qid="' + id + '"><span class="lbl">' + q.label + '</span><span class="ttl">' + L.t[id] + '</span><span class="fl">' + f.join('') + '<i class="dot"></i></span>' + (re ? snippet(id) : '') + '</a>';
  }
  var t = D.createElement('div'); t.innerHTML = html;
  while (t.firstChild) res.appendChild(t.firstChild);
  I.paint(res);
}
function sentinel() {
  if (io) io.disconnect();
  if (shown >= list.length) return;
  if (!('IntersectionObserver' in window)) { while (shown < list.length) chunk(); return; }
  io = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { chunk(); if (shown >= list.length) io.disconnect(); else { io.unobserve(more); io.observe(more); } } }, { rootMargin: '800px' });
  io.observe(more);
}

fromHash(); var focus = /(^|&)focus/.test(location.hash.slice(1)); if (focus) { S = { q: '', part: [], ch: [], st: [], has: [] }; }
build(); syncUI(); run();
if (focus) { inp.focus(); history.replaceState(null, '', location.pathname); }
})();
