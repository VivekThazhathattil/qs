# Contract: converter (web/convert/*, written by the lead) -> renderer + front-end (web/render.py, static, templates; written by the front-end agent)

The converter writes `web/cache/site_model.json`. `web/render.py` reads it and writes the complete static site into `site/` (relative links only, explicit `.html`, works from file://). Fixture for development: `web/cache/site_model.fixture.json` (hand-made, 2 chapters, 4 questions; real model has 15 chapters, 699 questions, 2 cheatsheets, corrections).

## site_model.json schema
```
{ "parts":[{"id":"it","title":"Information Theory","subtitle":"...","chapters":[1,2,..7]}, {"id":"ps","title":"Information Theory: Problem Sets","chapters":[8,9]}, {"id":"tsf","title":"Turbulent Shear Flows","chapters":[10..15]}],
  "chapters":[{"n":1,"slug":"ch01","title":"Source Coding, Entropy and Typicality","part":"it","glance_html":"<ul>..</ul>",
      "sections":[{"id":"s01","title":"The source coding problem","number":"1.1","questions":["ch01-q01","ch01-q02"]}],
      "questions":["ch01-q01",...]}],
  "questions":{"ch01-q01":{"id":"ch01-q01","chapter":1,"index":1,"label":"Q1.1","section":"s01","tag":"20250102#1",
      "title_html":"What is information theory about?","body_html":"...","plain":"plain text of question+answer for search (no tex)",
      "flags":{"figure":true,"proof":false,"example":true,"correction":false,"problem":false,"key":true},
      "words":412,"refs_out":["ch01-q07"],"refs_in":["ch02-q03"]}},
  "order":["ch01-q01",...],                      // book order = prev/next order
  "cheatsheets":[{"id":"it","title":"Information Theory Cheatsheet","html":"<section class='cs-card'>..."}],
  "corrections":[{"chapter":1,"items":[{"tag":"20250102#9","html":"phi''(t) = ..."}]}],
  "pdf":"ITTSF_notes.pdf" }
```
`flags.problem` = chapters 8-9 (assignments). Question `title_html` is inline HTML only.

## URLs / placeholders in HTML strings
Every URL inside `body_html`, `glance_html`, `cheatsheets[].html` starts with the literal token `{{ROOT}}` (e.g. `{{ROOT}}assets/fig/ch10_strain.svg`, `{{ROOT}}q/ch10-q05.html#fig-ch10-strain`, `{{ROOT}}chapters/ch10.html#s03`). The renderer replaces `{{ROOT}}` by `""` (root pages), `"../"` (pages in q/, chapters/, cheatsheets/). Assets (svg/png) are produced by the converter into `site/assets/fig/` and `site/assets/tikz/`; renderer must NOT delete `site/assets/fig|tikz` (it may wipe everything else it generates).

## HTML vocabulary inside body_html (the CSS must style these)
- Paragraphs `<p>`, lists `<ul>/<ol>/<dl>`, `<strong>`, `<em>`, `<code>`, `<small>`, `<sup>/<sub>`, `<br>`, `<hr>`.
- Inline math `<span class="math"><span class="katex">..</span></span>`; display math `<div class="math display" data-tex="raw tex"><span class="katex-display">..</span></div>` (KaTeX HTML is pre-rendered; page must load `assets/katex/katex.min.css` + fonts, which you copy from `web/node_modules/katex/dist` into `site/assets/katex/`). Equation numbers (labelled equations) appear inside the KaTeX output as `\tag`. Display math can be wider than the screen: make it scroll horizontally, never overflow the page.
- Callouts: `<div class="callout KIND" id="..."><div class="callout-title">Theorem (name)</div><div class="callout-body">...</div></div>` with KIND in: definition, theorem, lemma, example, intuition, corr (correction to original notes), pitfall, key (key result; may be revealed first in staged reveal), proof (`<div class="proof"><span class="proof-label">Proof.</span> ...</div>` instead).
- Figures: `<figure class="fig" id="fig-..."><img src="{{ROOT}}assets/fig/x.svg" alt="short caption" loading="lazy" width="W" height="H"><figcaption><span class="fig-no">Figure 10.3.</span> caption html</figcaption></figure>`; a figure may hold several `<img>`. Figures are black-on-transparent plots: show them on a white card in dark mode.
- Tables `<table class="tbl">`; code `<pre>` rare.
- Cross links are plain `<a href="{{ROOT}}...">`.
- The renderer must not alter body_html except `{{ROOT}}`.

## Pages the renderer must create (site/)
- `index.html` landing; `chapters/chNN.html` (15); `q/chNN-qMM.html` (one per question, MM = zero-padded index); `questions.html` (big list + search + filters); `cheatsheets/it.html`, `cheatsheets/tsf.html` (from model html); `corrections.html`; `about.html` (how to use, conventions, keyboard shortcuts, link to PDF); `404`-less. Also `assets/` (css/js/fonts/katex), `manifest.webmanifest`, `sw.js` (offline), `search-index.json` (MiniSearch, built at build time; `web/node_modules/minisearch` available; or a hand-rolled index) and `sitemap`-free.
Question page: breadcrumb (Part > Chapter > Section), tag (original note id), question title, answer region (collapsed behind "Reveal answer" by default; switch to turn try-first off, stored in localStorage; staged reveal: first the first `.callout.key` if one exists), status buttons (understood / review later / bookmark), prev/next (book order) + "next in section", related questions (same section), "referenced by" (`refs_in`), reading time from `words`, link to chapter page and original PDF.
Landing/chapter pages: chapter list with progress rings from localStorage, continue-where-you-left-off, Quiz me (random question from selected chapters or review-later pile, answer hidden), cheatsheet links.
`questions.html`: all 699 questions, instant full-text search (MiniSearch), filter chips (part, chapter, status, has figure, proof/example/problem), sticky toolbar, lazy/virtualised rendering, shareable filters in the URL hash.
Global: dark/light (system + toggle), font-size and reading-width control, keyboard (j/k, arrows, space reveal, / search, u understood, r review, ? help), figure lightbox with zoom, click equation to copy its TeX (`data-tex`), print stylesheet, `prefers-reduced-motion`, skip link, semantic HTML, AA contrast, tap targets >= 44px, responsive at 360/768/1280, no CDN, no tracking, export/import of progress as JSON.
Design: minimalist; single self-hosted font family (e.g. `npm install @fontsource-variable/source-serif-4 @fontsource-variable/inter` inside web/) or a good system stack if fonts are too heavy; one accent (blue ~ #1f4e8c); thin rules; callouts as quiet left-border blocks; ~68ch reading measure. CSS ~10-15 KB, JS vanilla ES modules, no frameworks/build tools.

## Files you own
`web/render.py`, `web/templates/*`, `web/static/*` (css, js, icons, sw), `web/check_site.py`. Do not touch `web/convert/*`, `chapters/`, `preamble.tex`.
Run: `python web/render.py [--model web/cache/site_model.json]`. Must be deterministic, fast (< 20 s for 700 pages), print counts, and exit non-zero on missing assets/model errors.
