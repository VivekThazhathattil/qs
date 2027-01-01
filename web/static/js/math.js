/* Browser-side math: formulas are stored as <span|div class="math" data-tex> and drawn by KaTeX when they approach the viewport (lazy). */
(function () {
  var D = document, K = window.katex; if (!K) return;
  var MAC = window.ITSF_MACROS || {};
  function draw(el) {
    if (el._k) return; el._k = 1;
    var t = el.getAttribute('data-tex');
    try { el.insertAdjacentHTML('beforeend', K.renderToString(t, { displayMode: el.classList.contains('display'), throwOnError: false, output: 'html', strict: 'ignore', trust: false, macros: Object.assign({}, MAC), maxExpand: 2000 })); }
    catch (e) { el.appendChild(D.createTextNode(t)); }
    el.classList.add('kx');
  }
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); draw(e.target); } }); }, { rootMargin: '700px 0px' }) : null;
  function add(el) { if (el._k || el._o) return; el._o = 1; io ? io.observe(el) : draw(el); }
  function scan(root) { if (root.matches && root.matches('.math[data-tex]')) add(root); if (root.querySelectorAll) root.querySelectorAll('.math[data-tex]').forEach(add); }
  scan(D);
  new MutationObserver(function (ms) {
    ms.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType === 1 && !(n.classList.contains('katex') || n.classList.contains('katex-display'))) scan(n); }); });
  }).observe(D.body, { childList: true, subtree: true });
  window.ITSF_MATH = { scan: scan, draw: draw };
})();
