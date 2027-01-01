// usage: node mathcheck.js in.json out.json   in: {macros:{}, items:[{tex,display}]}  out: {errors:[[i,msg]]}  (parse-only validation; the browser renders)
const katex = require('../node_modules/katex'), fs = require('fs');
const { macros, items } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const errors = [];
items.forEach((it, i) => {
  try { katex.__parse(it.tex, { displayMode: it.display, throwOnError: true, strict: 'ignore', trust: false, macros: { ...macros }, maxExpand: 2000 }); }
  catch (e) { errors.push([i, String(e.message).slice(0, 300)]); }
});
fs.writeFileSync(process.argv[3], JSON.stringify({ errors }));
