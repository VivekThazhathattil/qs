#!/usr/bin/env python3
"""Render the static site (site/) from the converter's JSON model (web/cache/site_model.json)."""
import argparse, hashlib, html, json, math, re, shutil, sys, time
from pathlib import Path

WEB = Path(__file__).resolve().parent
REPO = WEB.parent
SITE = REPO / 'site'
TPL = WEB / 'templates'
STATIC = WEB / 'static'
NM = WEB / 'node_modules'
FLAGS = [('figure', 1, 'figure'), ('proof', 2, 'proof'), ('example', 4, 'example'), ('correction', 8, 'fix'), ('problem', 16, 'problem'), ('key', 32, 'key'), ('interview', 64, 'interview')]
SHORT = {'it': 'Information theory', 'ps': 'Problem sets', 'tsf': 'Turbulent flows'}
esc = lambda s: html.escape(str(s), quote=True)
npages = 0
pending = []


def die(msg):
    print('render.py: ' + msg, file=sys.stderr)
    sys.exit(2)


def write(rel, text):
    global npages
    pending.append((SITE / rel, text))
    if rel.endswith('.html'):
        npages += 1


def flush():
    from concurrent.futures import ThreadPoolExecutor
    for d in {p.parent for p, _ in pending}:
        d.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(24) as ex:
        list(ex.map(lambda x: x[0].write_text(x[1], encoding='utf-8', newline='\n'), pending))
    pending.clear()


def plain(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


WM = ('<svg class="%s" viewBox="0 -2 176 72" overflow="visible" role="img" aria-label="inflo" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="wmg" x1="0" x2="1"><stop offset="0" stop-color="#1d4ed8"/><stop offset=".25" stop-color="#0891b2"/><stop offset=".5" stop-color="#16a34a"/><stop offset=".75" stop-color="#ca8a04"/><stop offset="1" stop-color="#dc2626"/></linearGradient></defs>'
      '<g fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
      '<path d="M10 26V46"/><path d="M10 10V10.1"/><path d="M28 46V27M28 35C28 24 48 22 48 35V46"/>'
      '<path d="M66 46V20C66 9 77 6 86 11"/><path d="M56 28C66 22 74 34 88 28"/><path d="M104 7V37C104 47 114 49 120 41"/>'
      '<circle cx="142" cy="36" r="11.5"/></g>'
      '<path class="wv" d="M4 59C16 53 24 65 36 59S56 53 68 59 88 65 100 59 120 53 132 59 152 65 172 57" fill="none" stroke="var(--acc)" stroke-width="3.2" stroke-linecap="round"/></svg>')


def fill(tpl, **kw):
    return re.sub(r'\[\[(\w+)\]\]', lambda m: str(kw.get(m.group(1), '')), tpl)


def load_model(path):
    if not path.exists():
        die(f'model not found: {path}')
    m = json.loads(path.read_text(encoding='utf-8'))
    for k in ('parts', 'chapters', 'questions', 'order', 'cheatsheets', 'corrections'):
        if k not in m:
            die(f'model missing key {k!r}')
    qs = m['questions']
    for i in m['order']:
        if i not in qs:
            die(f'order references unknown question {i}')
    for c in m['chapters']:
        for i in c['questions']:
            if i not in qs:
                die(f'chapter {c["n"]} references unknown question {i}')
    if set(m['order']) != set(qs):
        die('order and questions differ')
    return m


class Site:
    def __init__(self, m, ver):
        self.m, self.ver = m, ver
        self.qs = m['questions']
        self.chs = {c['n']: c for c in m['chapters']}
        self.parts = {p['id']: p for p in m['parts']}
        self.base = (TPL / 'base.html').read_text(encoding='utf-8')
        self.sprite = (TPL / 'sprite.svg').read_text(encoding='utf-8')
        self.pos = {i: k for k, i in enumerate(m['order'])}
        self.sec_of = {}
        for c in m['chapters']:
            for s in c['sections']:
                for i in s['questions']:
                    self.sec_of[i] = (c, s)

    def fl(self, q):
        return sum(b for k, b, _ in FLAGS if q['flags'].get(k))

    def R(self, s, root):
        return s.replace('{{ROOT}}', root)

    def page(self, rel, title, body, page, desc='', nav='', scripts=(), extra=''):
        depth = rel.count('/')
        root = '../' * depth
        sc = ''.join(f'<script src="{root}assets/js/{s}?v={self.ver}"></script>\n' for s in scripts)
        nav_kw = {f'n_{nav}': ' aria-current="page"'} if nav else {}
        out = fill(self.base, root=root, page=page, title=esc(title), desc=esc(desc), v=self.ver, sprite=self.sprite, wm=WM % 'wm',
                   body=self.R(body, root), scripts=sc, **nav_kw)
        write(rel, out)

    # ---------- shared fragments
    def ring(self, n, big=False, row=False):
        return (f'<span class="ring{" big" if big else ""}{" row" if row else ""}" data-ring="{n}" role="img"><span class="trk"><i></i></span><span>0%</span></span>')

    def pills(self, q):
        return ''.join(f'<em>{lab}</em>' for k, b, lab in FLAGS if q['flags'].get(k) and k != 'key')

    def row(self, qid, root):
        q = self.qs[qid]
        return (f'<li data-qid="{qid}"><a href="{root}q/{qid}.html"><span class="lbl">{esc(q["label"])}</span>'
                f'<span class="ttl">{q["title_html"]}</span><span class="fl">{self.pills(q)}<i class="dot"></i></span></a></li>')

    # ---------- index
    def index(self):
        m, first = self.m, self.m['order'][0]
        parts = ''
        for pi, p in enumerate(m['parts']):
            cards = ''.join(
                f'<li><a class="chrow" href="chapters/{self.chs[n]["slug"]}.html"><span class="cn">{n}</span><span class="ct">{self.chs[n]["title"]}</span>'
                f'<span class="cq">{len(self.chs[n]["questions"])} questions</span>{self.ring(n, row=True)}</a></li>' for n in p['chapters'] if n in self.chs)
            parts += (f'<section class="part" id="part-{p["id"]}" style="--pc:var(--c{(pi % 8) + 1})"><h2>{esc(p["title"])}</h2>'
                      f'{"<p>" + esc(p.get("subtitle", "")) + "</p>" if p["id"] != "papers" else ""}<ol class="chlist">{cards}</ol></section>')
        cs = ''.join(f'<a class="btn" href="cheatsheets/{c["id"]}.html">{esc(c["title"])}</a>' for c in m['cheatsheets'])
        body = f'''<div class="wide"><section class="hero">
<h1 class="wmh">{WM % "wm"}</h1>
<div id="resume" class="resume"></div>
<div class="btns"><a class="btn pri" href="q/{first}.html">Start at the beginning</a><button class="btn" data-act="quiz">Quiz me</button><a class="btn" href="questions.html">Browse all questions</a></div>
<div class="stats"><div>{self.ring("all", True)}</div><div><b>{len(self.qs)}</b>questions</div><div><b data-count="u">0</b>understood</div><div><b data-count="r">0</b>to review</div><div><b data-count="b">0</b>bookmarked</div></div>
</section>
<div id="chapters">{parts}</div>
<section class="part"><h2>Quick reference</h2><p>One-page summaries of the main formulas.</p><div class="cs-links">{cs}<button class="btn" data-act="quiz-review">Quiz my review pile</button></div></section></div>'''
        self.page('index.html', 'inflo · Information theory and turbulent shear flows', body, 'home',
                  'Question-and-answer study notes on information theory and turbulent shear flows.', 'chapters', ['pages.js'])

    # ---------- chapters
    def chapter_pages(self):
        chl = self.m['chapters']
        for k, c in enumerate(chl):
            n, part = c['n'], self.parts.get(c['part'], {})
            seen, secs = set(), ''
            for s in c['sections']:
                seen.update(s['questions'])
                intro = f'<div class="sec-intro answer">{s["intro_html"]}</div>' if s.get('intro_html') else ''
                secs += (f'<section class="sec lv{s.get("level", 1)}" id="{s["id"]}"><h2><span>{esc(s.get("number", ""))}</span>{s["title"]}</h2>{intro}'
                         f'<ul class="qlist">{"".join(self.row(i, "../") for i in s["questions"])}</ul></section>')
            rest = [i for i in c['questions'] if i not in seen]
            if rest:
                secs += f'<section class="sec"><h2>More</h2><ul class="qlist">{"".join(self.row(i, "../") for i in rest)}</ul></section>'
            glance = f'<aside class="glance"><p class="eyebrow">At a glance</p>{c["glance_html"]}</aside>' if c.get('glance_html') else ''
            intro_c = f'<div class="ch-intro answer">{c["intro_html"]}</div>' if c.get('intro_html') else ''
            pn = ''
            if k > 0:
                p = chl[k - 1]
                pn += f'<a class="pv" href="{p["slug"]}.html" rel="prev"><small>&larr; Previous chapter</small><span class="ttl">{p["n"]}. {p["title"]}</span></a>'
            if k + 1 < len(chl):
                x = chl[k + 1]
                pn += f'<a class="nx" href="{x["slug"]}.html" rel="next"><small>Next chapter &rarr;</small><span class="ttl">{x["n"]}. {x["title"]}</span></a>'
            body = f'''<div class="wrap" data-chapter="{n}">
<nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html#part-{c["part"]}">{esc(part.get("title", ""))}</a><span>Chapter {n}</span></nav>
<div class="ch-head">{self.ring(n, True)}<div><h1>{n}. {c["title"]}</h1>
<p class="qmeta"><span>{len(c["questions"])} questions</span><span><b data-count="u" data-ch="{n}">0</b> understood</span><span><b data-count="r" data-ch="{n}">0</b> to review</span></p></div></div>
<div class="btns"><a class="btn pri" id="cont" href="../q/{c["questions"][0]}.html">Start chapter</a><button class="btn" data-act="quiz" data-ch="{n}">Quiz this chapter</button></div>
{glance}{intro_c}{secs}
<nav class="pn" aria-label="Chapters">{pn}</nav></div>'''
            self.page(f'chapters/{c["slug"]}.html', f'Chapter {n}: {plain(c["title"])} · inflo', body, 'chapter',
                      f'Chapter {n}: {plain(c["title"])}. {len(c["questions"])} questions.', 'chapters', ['pages.js'])

    # ---------- questions
    def question_pages(self):
        order = self.m['order']
        for k, qid in enumerate(order):
            q, (c, s) = self.qs[qid], self.sec_of.get(qid, (self.chs[self.qs[qid]['chapter']], None))
            part = self.parts.get(c['part'], {})
            mins = max(1, round(q.get('words', 0) / 180))
            crumbs = f'<a href="../index.html#part-{c["part"]}">{esc(part.get("title", ""))}</a><a href="../chapters/{c["slug"]}.html">Ch {c["n"]}. {c["title"]}</a>'
            if s:
                crumbs += f'<a href="../chapters/{c["slug"]}.html#{s["id"]}">{s["title"]}</a>'
            tag = f'<span title="Identifier in the original notes">{esc(q["tag"])}</span>' if q.get('tag') else ''
            btn = lambda w, ic, t: f'<button class="btn {w}" data-set="{w}" aria-pressed="false" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#{ic}"/></svg>{t}</button>'
            side, nxt_sec = '', ''
            if s:
                ids = s['questions']
                side = ''.join(f'<li data-qid="{i}"{" class=cur" if i == qid else ""}><a href="{i}.html"{" aria-current=page" if i == qid else ""}><span class="lbl">{esc(self.qs[i]["label"])}</span><span class="ttl">{self.qs[i]["title_html"]}</span><i class="dot"></i></a></li>' for i in ids)
                side = f'<h2>In this section</h2><ol>{side}</ol>'
                j = ids.index(qid) if qid in ids else -1
                if 0 <= j < len(ids) - 1:
                    nxt_sec = f'<a id="nav-sec" href="{ids[j + 1]}.html">Next in section &rarr;</a>'
            cnav = ''
            if k > 0:
                p = self.qs[order[k - 1]]
                cnav += f'<a class="pv" id="nav-prev" href="{p["id"]}.html" rel="prev"><small>&larr; {esc(p["label"])}</small><span class="ttl">{p["title_html"]}</span></a>'
            if k + 1 < len(order):
                x = self.qs[order[k + 1]]
                cnav += f'<a class="nx" id="nav-next" href="{x["id"]}.html" rel="next"><small>{esc(x["label"])} &rarr;</small><span class="ttl">{x["title_html"]}</span></a>'
            links = lambda ids: ' '.join(f'<a href="{i}.html" title="{esc(plain(self.qs[i]["title_html"]))}">{esc(self.qs[i]["label"])}</a>' for i in ids if i in self.qs)
            also = ''
            if q.get('refs_out'):
                also += f'<p class="also"><b>See also</b> {links(q["refs_out"])}</p>'
            if q.get('refs_in'):
                also += f'<p class="also"><b>Referenced by</b> {links(q["refs_in"])}</p>'
            body = f'''<div class="qlayout"><article class="wrap q" data-id="{qid}" data-ch="{c["n"]}" data-label="{esc(q["label"])}">
<nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>
<p class="qmeta"><b>{esc(q["label"])}</b>{'<span class="ivb">Interview question</span>' if q['flags'].get('interview') else ''}{tag}<span>{mins} min read</span></p>
<h1 class="qt">{q["title_html"]}</h1>
<div class="qbar">{btn("u", "i-check", "Understood")}{btn("r", "i-clock", "Review later")}{btn("b", "i-bm", "Bookmark")}</div>
<div class="quiz" id="quizbar"><b>Quiz mode &middot; question <span id="qn">0</span></b><button class="btn sm" data-q="next" type="button">Another question</button><button class="btn sm" data-q="exit" type="button">Exit quiz</button></div>
<div class="revbar" id="revbar"><p id="hint"></p><button class="btn pri" id="reveal" type="button">Reveal answer</button></div>
<div class="answer" id="answer">{q["body_html"]}</div>
<div class="grade" id="grade"><span>How did that go?</span><button class="btn sm u" data-g="u" type="button">Got it</button><button class="btn sm r" data-g="r" type="button">Review later</button><button class="btn sm" data-g="skip" type="button">Next random</button></div>
<nav class="pn" aria-label="Neighbouring questions">{cnav}</nav>
<p class="also">{nxt_sec} <a href="../chapters/{c["slug"]}.html">Chapter page</a></p>{also}
</article>
<aside class="side" aria-label="In this section">{side}</aside></div>'''
            t = plain(q['title_html'])
            body_plain = q.get('plain', '')
            desc = body_plain[len(t):].strip()[:155] if body_plain.startswith(t) else body_plain[:155]
            self.page(f'q/{qid}.html', f'{q["label"]} · {t} · inflo', body, 'question', desc or t, '', ['pages.js'])

    # ---------- list, cheatsheets, corrections, about
    def questions_page(self):
        noscript = ''.join(f'<li><a href="chapters/{c["slug"]}.html">{c["n"]}. {c["title"]}</a></li>' for c in self.m['chapters'])
        body = f'''<div class="tb"><div class="in"><div class="sb"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-search"/></svg><input id="search" type="search" placeholder="Search {len(self.qs)} questions and answers" autocomplete="off" spellcheck="false" aria-label="Search questions"></div><button class="btn" id="fbtn" aria-expanded="false" aria-controls="fp" type="button">Filters</button></div><div class="fp" id="fp"></div></div>
<div class="wide"><div class="rc" id="count" aria-live="polite"></div><div id="res"></div><div id="more"></div>
<noscript><p>Search needs JavaScript. Browse by chapter instead:</p><ul>{noscript}</ul></noscript></div>'''
        self.page('questions.html', 'All questions · inflo', body, 'list', 'Search and filter every question.', 'questions', [*LIST_FILES, 'list.js'])

    def cheatsheets(self):
        for c in self.m['cheatsheets']:
            tabs = ''.join(f'<a class="btn"{" aria-current=page" if d["id"] == c["id"] else ""} href="{d["id"]}.html">{esc(d["title"])}</a>' for d in self.m['cheatsheets'])
            nav = '<nav class="cs-nav" aria-label="Sections">' + ''.join(f'<a href="#s{i}">{t}</a>' for i, t in enumerate(re.findall(r'<h3>(.*?)</h3>', c['html']), 1)) + '</nav>'
            body = f'''<div class="wide"><p class="eyebrow" style="margin-top:2.5rem">Cheatsheet</p><h1>{esc(c["title"])}</h1>
<div class="tabs">{tabs}<button class="btn" onclick="print()" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-print"/></svg>Print</button></div>
{nav}<div class="cs-grid">{c["html"]}</div></div>'''
            self.page(f'cheatsheets/{c["id"]}.html', c['title'] + ' · inflo', body, 'cheat', c['title'], 'cheatsheets')

    def corrections(self):
        tagmap = {}
        for i in self.m['order']:
            t = self.qs[i].get('tag')
            if t:
                tagmap.setdefault(t, i)
        out = ''
        for g in self.m['corrections']:
            c = self.chs.get(g['chapter'])
            items = ''
            for it in g['items']:
                t = it.get('tag', '')
                lab = f'<a href="q/{tagmap[t]}.html">{esc(t)}</a>' if t in tagmap else esc(t)
                items += f'<div class="corr-item"><small>{lab}</small><div>{it["html"]}</div></div>'
            out += f'<h2>Chapter {g["chapter"]}{": " + c["title"] if c else ""}</h2>{items}'
        n = sum(len(g['items']) for g in self.m['corrections'])
        body = f'<div class="wrap"><p class="eyebrow" style="margin-top:2.5rem">Errata</p><h1>Corrections to the original notes</h1><p class="mut">{n} places where the lecture notes were wrong or unclear and these pages say something different. Each is flagged on its question page as a correction.</p>{out}</div>'
        self.page('corrections.html', 'Corrections · inflo', body, 'corr', 'Corrections to the original lecture notes.', 'corrections')

    def about(self):
        self.page('about.html', 'About · inflo', (TPL / 'about.html').read_text(encoding='utf-8').replace('[[root]]', '{{ROOT}}'), 'about', 'How to use these notes.', 'about')


def copy_assets(m, ver):
    for d in ('css', 'js', 'fonts', 'katex'):
        shutil.rmtree(SITE / 'assets' / d, ignore_errors=True)
    for f in ('css/site.css', 'js/core.js', 'js/pages.js', 'js/list.js', 'js/math.js'):
        (SITE / 'assets' / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(STATIC / f, SITE / 'assets' / f)
    fd = SITE / 'assets' / 'fonts'
    fd.mkdir(parents=True, exist_ok=True)
    fs = NM / '@fontsource-variable'
    for src, dst in (('literata/files/literata-latin-wght-normal.woff2', 'serif.woff2'),
                     ('literata/files/literata-latin-wght-italic.woff2', 'serif-italic.woff2'),
                     ('inter/files/inter-latin-wght-normal.woff2', 'inter.woff2'),
                     ('source-serif-4/files/source-serif-4-latin-wght-normal.woff2', 'ss4.woff2'),
                     ('source-serif-4/files/source-serif-4-latin-wght-italic.woff2', 'ss4-italic.woff2'),
                     ('newsreader/files/newsreader-latin-wght-normal.woff2', 'newsreader.woff2'),
                     ('newsreader/files/newsreader-latin-wght-italic.woff2', 'newsreader-italic.woff2'),
                     ('lora/files/lora-latin-wght-normal.woff2', 'lora.woff2'),
                     ('lora/files/lora-latin-wght-italic.woff2', 'lora-italic.woff2'),
                     ('fraunces/files/fraunces-latin-wght-normal.woff2', 'fraunces.woff2'),
                     ('fraunces/files/fraunces-latin-wght-italic.woff2', 'fraunces-italic.woff2'),
                     ('open-sans/files/open-sans-latin-wght-normal.woff2', 'opensans.woff2'),
                     ('open-sans/files/open-sans-latin-wght-italic.woff2', 'opensans-italic.woff2')):
        if not (fs / src).exists():
            die(f'missing font {src}; run npm install in web/')
        shutil.copyfile(fs / src, fd / dst)
    for w in ('400', '600', '700'):
        shutil.copyfile(NM / '@fontsource' / 'ibm-plex-sans' / 'files' / f'ibm-plex-sans-latin-{w}-normal.woff2', fd / f'plex-{w}.woff2')
    shutil.copyfile(NM / '@fontsource' / 'ibm-plex-sans' / 'files' / 'ibm-plex-sans-latin-400-italic.woff2', fd / 'plex-400-italic.woff2')
    shutil.copyfile(STATIC / 'fonts' / 'anek-malayalam.woff2', fd / 'anek-malayalam.woff2')
    shutil.copyfile(STATIC / 'fonts' / 'AnekMalayalam-OFL.txt', fd / 'AnekMalayalam-OFL.txt')
    kd = NM / 'katex' / 'dist'
    if not (kd / 'katex.min.css').exists():
        die('katex not installed; run npm install in web/')
    css = (kd / 'katex.min.css').read_text(encoding='utf-8')
    css = re.sub(r',url\(fonts/[^)]+\.woff\) format\("woff"\),url\(fonts/[^)]+\.ttf\) format\("truetype"\)', '', css)
    (SITE / 'assets' / 'katex' / 'fonts').mkdir(parents=True, exist_ok=True)
    (SITE / 'assets' / 'katex' / 'katex.min.css').write_text(css, encoding='utf-8')
    shutil.copyfile(kd / 'katex.min.js', SITE / 'assets' / 'katex' / 'katex.min.js')
    (SITE / 'assets' / 'js' / 'macros.js').write_text('window.ITSF_MACROS=' + json.dumps(m.get('macros', {}), ensure_ascii=False) + ';', encoding='utf-8')
    for f in sorted((kd / 'fonts').glob('*.woff2')):
        shutil.copyfile(f, SITE / 'assets' / 'katex' / 'fonts' / f.name)
    write('assets/icon.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#1f4e8c"/><path d="M14 44c8 0 8-24 18-24s10 24 18 24" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>')


LIST_CHUNK = 6_000_000
LIST_FILES = []


def data_files(s, m):
    ch = [{'n': c['n'], 'slug': c['slug'], 'title': plain(c['title']), 'part': c['part'], 'q': c['questions']} for c in m['chapters']]
    parts = [{'id': p['id'], 'title': p['title'], 'short': SHORT.get(p['id'], p['title']), 'ch': p['chapters']} for p in m['parts']]
    q = {i: [x['label'], x['chapter'], x['section'], s.fl(x), x.get('words', 0)] for i, x in m['questions'].items()}
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    write('assets/js/data.js', 'window.ITSF_DATA=' + dump({'parts': parts, 'chapters': ch, 'q': q, 'order': m['order']}) + ';\n')
    titles = {i: x['title_html'].replace('{{ROOT}}', '') for i, x in m['questions'].items()}
    docs = [[i, plain(m['questions'][i]['title_html']), m['questions'][i].get('plain', '')] for i in m['order']]
    chunks, cur, sz = [], [], 0
    for d in docs:
        n = len(dump(d)) + len(titles[d[0]]) + 12
        if cur and sz + n > LIST_CHUNK:
            chunks.append(cur); cur, sz = [], 0
        cur.append(d); sz += n
    if cur: chunks.append(cur)
    for k, c in enumerate(chunks):
        write(f'assets/js/list-data-{k}.js', '(window.ITSF_LISTC=window.ITSF_LISTC||[]).push(' + dump({'t': {d[0]: titles[d[0]] for d in c}, 'd': c}) + ');\n')
    LIST_FILES[:] = [f'list-data-{k}.js' for k in range(len(chunks))]
    write('search-index.json', dump({'docs': docs}))


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default=str(WEB / 'cache' / 'site_model.json'))
    a = ap.parse_args()
    mp = Path(a.model)
    m = load_model(mp)
    h = hashlib.sha1(mp.read_bytes())
    for f in ('css/site.css', 'js/core.js', 'js/pages.js', 'js/list.js', 'sw.js'):
        h.update((STATIC / f).read_bytes())
    for f in sorted(TPL.glob('*')):
        h.update(f.read_bytes())
    ver = h.hexdigest()[:8]
    for n in ('index.html', 'questions.html', 'corrections.html', 'about.html', 'manifest.webmanifest', 'sw.js', 'search-index.json'):
        (SITE / n).unlink(missing_ok=True)
    for d in ('chapters', 'q', 'cheatsheets'):
        shutil.rmtree(SITE / d, ignore_errors=True)
    SITE.mkdir(exist_ok=True)
    copy_assets(m, ver)
    s = Site(m, ver)
    data_files(s, m)
    s.index(); s.chapter_pages(); s.question_pages(); s.questions_page(); s.cheatsheets(); s.corrections(); s.about()
    write('manifest.webmanifest', json.dumps({'name': 'inflo', 'short_name': 'inflo', 'start_url': 'index.html', 'display': 'standalone',
                                              'background_color': '#fdfdfb', 'theme_color': '#1f4e8c', 'icons': [{'src': 'assets/icon.svg', 'sizes': 'any', 'type': 'image/svg+xml', 'purpose': 'any'}]}, indent=1))
    shell = ['index.html', 'questions.html', 'about.html', f'assets/css/site.css?v={ver}', f'assets/js/data.js?v={ver}', f'assets/js/core.js?v={ver}', f'assets/js/math.js?v={ver}', f'assets/js/macros.js?v={ver}', f'assets/katex/katex.min.js?v={ver}', f'assets/js/pages.js?v={ver}',
             f'assets/js/list.js?v={ver}', *[f'assets/js/{f}?v={ver}' for f in LIST_FILES], 'assets/katex/katex.min.css', 'assets/icon.svg'] + [f'assets/fonts/{f}' for f in ('serif.woff2', 'serif-italic.woff2', 'inter.woff2', 'anek-malayalam.woff2')]
    write('sw.js', (STATIC / 'sw.js').read_text(encoding='utf-8').replace('__VERSION__', ver).replace('__SHELL__', json.dumps(shell)))
    flush()
    print(f'rendered {npages} pages ({len(s.qs)} questions, {len(s.chs)} chapters, {len(m["cheatsheets"])} cheatsheets) in {time.time() - t0:.1f}s, version {ver}')


if __name__ == '__main__':
    main()
