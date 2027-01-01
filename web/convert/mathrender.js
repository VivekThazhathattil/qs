// usage: node mathrender.js in.json out.json   in: {macros:{}, items:[{tex,display}]}  out: {html:[...], errors:[[i,msg]]}
const katex = require('../node_modules/katex'), fs = require('fs');
const { macros, items } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const html = [], errors = [];
items.forEach((it, i) => {
  try {
    html.push(katex.renderToString(it.tex, { displayMode: it.display, throwOnError: true, output: 'html', strict: 'ignore', trust: false, macros: { ...macros }, maxExpand: 2000 }));
  } catch (e) { errors.push([i, String(e.message).slice(0, 300)]); html.push('<span class="math-error">' + it.tex.replace(/</g, '&lt;') + '</span>'); }
});
fs.writeFileSync(process.argv[3], JSON.stringify({ html, errors }));
