/* Page behaviours: question (reveal, status, quiz, keys), chapter, home. */
(function () {
'use strict';
var I = window.ITSF, D = I.D, $ = I.$, $$ = I.$$, H = D.documentElement, page = H.dataset.page;

function go(sel) { var a = $(sel); if (a) location.href = a.href; return !!a; }

function question() {
  var art = $('article.q'); if (!art) return;
  var id = art.dataset.id, ans = $('#answer'), rb = $('#revbar'), btn = $('#reveal'), hint = $('#hint'), grade = $('#grade'), qb = $('#quizbar');
  I.last.set({ id: id, label: art.dataset.label, title: $('h1', art).textContent, ch: +art.dataset.ch, t: Date.now() });

  function sync() { var p = I.pget(id); $$('[data-set]', art).forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.set === 'b' ? !!p.b : p.s === b.dataset.set); }); }
  function mark(w) {
    var p = I.pget(id);
    if (w === 'b') { I.pset(id, { b: p.b ? 0 : 1 }); I.toast(p.b ? 'Bookmark removed' : 'Bookmarked'); }
    else { I.pset(id, { s: p.s === w ? '' : w }); I.toast(p.s === w ? 'Mark cleared' : w === 'u' ? 'Marked understood' : 'Added to review pile'); }
  }
  $$('[data-set]', art).forEach(function (b) { b.addEventListener('click', function () { mark(b.dataset.set); }); });
  D.addEventListener('itsf:prog', sync); sync();

  var z = I.ss('itsf.quiz'), quiz = !!(z && z.cur === id);
  if (quiz) H.classList.add('tf');
  var kc = $('.callout.key', ans), first = null;
  if (kc) { first = kc; while (first.parentElement !== ans) first = first.parentElement; first.classList.add('is-first-key'); }
  var stage = 2;
  function set(n) {
    stage = n; ans.dataset.stage = n; rb.classList.toggle('done', n === 2);
    btn.textContent = n === 0 ? (first ? 'Reveal key result' : 'Reveal answer') : n === 1 ? 'Reveal full answer' : 'Hide answer';
    btn.className = n === 2 ? 'btn sm' : 'btn pri';
    hint.textContent = n === 1 ? 'Key result shown. Can you reconstruct the argument before revealing the rest?' : 'Take a minute to answer it yourself first. Writing a rough outline helps retention.';
    if (grade) grade.classList.toggle('on', quiz && n === 2);
  }
  function advance() { if (!H.classList.contains('tf')) return false; set(stage === 0 ? (first ? 1 : 2) : stage === 1 ? 2 : 0); return true; }
  btn.addEventListener('click', advance);
  if (H.classList.contains('tf')) set(0); else ans.removeAttribute('data-stage');
  function hashReveal() {
    var h = decodeURIComponent(location.hash.slice(1)), t = h && D.getElementById(h);
    if (t && ans.contains(t) && ans.dataset.stage !== undefined) { set(2); t.scrollIntoView(); }
  }
  hashReveal(); addEventListener('hashchange', hashReveal);

  if (quiz) {
    qb.classList.add('on'); $('#qn', qb).textContent = z.seen.length;
    qb.addEventListener('click', function (e) {
      var a = e.target.closest('[data-q]'); if (!a) return;
      if (a.dataset.q === 'next') I.quizNext(); else { sessionStorage.removeItem('itsf.quiz'); qb.classList.remove('on'); if (grade) grade.classList.remove('on'); }
    });
    grade.addEventListener('click', function (e) {
      var a = e.target.closest('[data-g]'); if (!a) return;
      if (a.dataset.g !== 'skip') I.pset(id, { s: a.dataset.g });
      I.quizNext();
    });
  }

  I.key(' ', function () { return stage < 2 && advance(); });
  I.key('j', function () { go('#nav-next'); }); I.key('ArrowRight', function () { return go('#nav-next') || false; });
  I.key('k', function () { go('#nav-prev'); }); I.key('ArrowLeft', function () { return go('#nav-prev') || false; });
  I.key('n', function () { go('#nav-sec'); });
  I.key('u', function () { mark('u'); }); I.key('r', function () { mark('r'); }); I.key('b', function () { mark('b'); });
}

function chapter() {
  var c = $('[data-chapter]'); if (!c) return;
  var n = +c.dataset.chapter, ids = I.CH[n].q, cont = $('#cont');
  function upd() {
    var ct = I.counts(n), nxt = ids.filter(function (i) { return I.pget(i).s !== 'u'; })[0];
    if (!cont) return;
    if (!nxt) { cont.textContent = 'All understood'; cont.removeAttribute('href'); return; }
    cont.href = I.qurl(nxt); cont.textContent = ct.u || ct.r ? 'Continue' : 'Start chapter';
  }
  upd(); D.addEventListener('itsf:prog', upd);
}

function home() {
  var r = $('#resume'), l = I.last.get(); if (!r || !l || !I.Q[l.id]) return;
  r.classList.add('on'); r.innerHTML = '<span class="mut">Continue where you left off</span><br><a href="' + I.qurl(l.id) + '"></a>';
  $('a', r).textContent = l.label + '  ' + l.title;
}

var gpop = null, gtimer = 0, ghover = matchMedia('(hover: hover)').matches;
function gclose() { clearTimeout(gtimer); if (gpop) { gpop.remove(); gpop = null; } }
function glater(f, ms) { clearTimeout(gtimer); gtimer = setTimeout(f, ms); }
function gopen(g) {
  var body = g.nextElementSibling; if (!body || !body.classList.contains('gloss-body')) return;
  if (gpop && gpop._g === g) return; gclose();
  var p = D.createElement('div'); p.className = 'gloss-pop' + (g.classList.contains('ga') ? ' ga' : ''); p.setAttribute('role', 'tooltip'); p._g = g;
  p.innerHTML = body.innerHTML; D.body.appendChild(p); gpop = p;
  var r = g.getBoundingClientRect(), w = Math.min(380, innerWidth - 16);
  p.style.width = w + 'px'; p.style.left = Math.max(8, Math.min(r.left + scrollX, scrollX + innerWidth - w - 8)) + 'px';
  var top = r.bottom + scrollY + 6; if (r.bottom + p.offsetHeight + 16 > innerHeight && r.top > p.offsetHeight + 16) top = r.top + scrollY - p.offsetHeight - 6;
  p.style.top = top + 'px';
  p.addEventListener('mouseenter', function () { clearTimeout(gtimer); });
  p.addEventListener('mouseleave', function () { glater(gclose, 250); });
}
function gof(e) { return e.target.closest && e.target.closest('.gloss'); }
D.addEventListener('mouseover', function (e) { var g = gof(e); if (g && ghover) glater(function () { gopen(g); }, 180); });
D.addEventListener('mouseout', function (e) { if (gof(e) && ghover) glater(gclose, 250); });
D.addEventListener('focusin', function (e) { var g = gof(e); if (g) gopen(g); });
D.addEventListener('focusout', function (e) { if (gof(e)) glater(gclose, 150); });
D.addEventListener('click', function (e) {
  var g = gof(e);
  if (g) { e.preventDefault(); if (gpop && gpop._g === g && !ghover) gclose(); else gopen(g); }
  else if (gpop && !gpop.contains(e.target)) gclose();
});
D.addEventListener('keydown', function (e) { if (e.key === 'Escape') gclose(); });

if (page === 'question') question(); else if (page === 'chapter') chapter(); else if (page === 'home') home();
})();
