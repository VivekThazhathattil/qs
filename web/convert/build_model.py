"""Chapters (.tex) -> web/cache/site_model.json + assets (figure SVGs, TikZ SVGs). Run from anywhere: python web/convert/build_model.py [--only 10,11] [--no-assets]."""
import os, re, sys, json, glob, html, hashlib, subprocess, shutil, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex2html import *

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
W = os.path.join(R, 'web'); CACHE = os.path.join(W, 'cache'); SITE = os.path.join(R, 'site')
PARTS = [dict(id='it', title='Information Theory', subtitle='Source coding, hypothesis testing, channels, Gaussian channels, rate\u2013distortion', chapters=list(range(1, 8))),
         dict(id='ps', title='Information Theory: Problem Sets', subtitle='Assignments with worked solutions', chapters=[8, 9]),
         dict(id='tsf', title='Turbulent Shear Flows', subtitle='RANS, free shear and wall-bounded flows, closures, DNS and LES', chapters=list(range(10, 16))),
         dict(id='nit', title='Network Information Theory', subtitle='Multiple access, broadcast, relay, interference, distributed compression, wireless and security', chapters=list(range(16, 20))),
         dict(id='it2', title='Information Theory: Further Topics', subtitle='Foundations, practical codes, statistics and learning, information in physics and turbulence', chapters=list(range(20, 24))),
         dict(id='fm', title='Fluid Mechanics Foundations', subtitle='Conservation laws, vorticity, boundary layers, stability and transition, compressible, stratified and rotating flows', chapters=list(range(24, 29))),
         dict(id='tsf2', title='Turbulent Shear Flows: Advanced Topics', subtitle='Isotropic turbulence, coherent structures, scalars and mixing, experiments and data-driven methods', chapters=list(range(29, 33))),
         dict(id='ml', title='Artificial Intelligence and Machine Learning', subtitle='Learning theory, classical methods, neural networks, generative models, information-theoretic learning and machine learning for fluids', chapters=[33, 34]),
         dict(id='cn', title='Complex Network Analysis and Graph Theory', subtitle='Graphs, spectra, random walks, centrality, communities, scale-free and small-world networks, networks from flow data', chapters=[35, 36]),
         dict(id='misc', title='Miscellaneous', subtitle='Computing, software and networking; mathematics, physics and engineering odds and ends', chapters=[37, 38]),
         dict(id='math', title='Mathematics for Fluids and Information', subtitle='Ordinary and partial differential equations, finite-difference methods and their stability', chapters=[39, 40, 41]),
         dict(id='papers', title='Papers', subtitle='Ten key questions from each must-read paper: bluff-body flows, hydrodynamic stability, information theory in turbulence, complex networks', chapters=[42, 43, 44, 45])]
PARTS = [dict(p, chapters=[c for c in p['chapters'] if c <= int(os.environ.get('BUILD_MAXCH', 99))]) for p in PARTS]; PARTS = [p for p in PARTS if p['chapters']]
rd = lambda p: open(p, encoding='utf8').read()


def collect_macros():
    pre = rd(os.path.join(R, 'preamble.tex')); a = pre.index('% ---------- notation'); b = pre.index('% ---------- colours')
    m = parse_macros(strip_comments(pre[a:b]))
    chs = sorted(f for f in glob.glob(os.path.join(R, 'chapters', 'ch[0-9][0-9]_*.tex')) if int(os.path.basename(f)[2:4]) <= int(os.environ.get('BUILD_MAXCH', 99)))
    for f in chs:
        for k, v in parse_macros(strip_comments(rd(f))).items(): m.setdefault(k, v)
    for k in ('qref',): m.pop(k, None)
    return m


def katex_macros(m):
    return {'\\' + k: b for k, (n, b) in m.items() if k not in ('1',) or True}


def plain_of(h, math):
    h = re.sub(MPH[0] + r'(\d+)' + MPH[1], lambda x: ' ' + re.sub(r'\\[A-Za-z]+|[\\{}^_]', ' ', math[int(x.group(1))][0]) + ' ', h)
    h = re.sub(RPH[0] + r'[^' + RPH[1] + r']*' + RPH[1], ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


TIKZSET = []


def parse_chapter(cv, f, n, order):
    """returns dict(chapter), appends question dicts to cv-level list."""
    txt = strip_comments(rd(f))
    while True:
        mt = re.search(r'\\tikzset\s*\{', txt)
        if not mt: break
        body, e = grab(txt, mt.end() - 1); TIKZSET.append('\\tikzset{%s}' % body); txt = txt[:mt.start()] + txt[e:]
    cv.ctx.update(chapter=n, eq=0, fig=0, tab=0, qid=None)
    m = re.search(r'\\qchapter\{', txt); title, pos = grab(txt, m.end() - 1)
    ch = dict(n=n, slug='ch%02d' % n, title=cv.inline_only(re.sub(r'\\texorpdfstring\{([^{}]*)\}\{([^{}]*)\}', r'\2', title)), part=next(p['id'] for p in PARTS if n in p['chapters']),
              glance_html='', intro_html='', sections=[], questions=[])
    sec = None; qs = {}; qidx = 0; secn = 0; subn = 0; seen_sec = False
    tok = re.compile(r'\\section\*?\s*\{|\\subsection\s*\{|\\begin\{qa\}|\\begin\{keybox\}')
    prose = []; last_q = None

    def flush():
        nonlocal prose
        t = ''.join(prose); prose = []
        if not t.strip(): return
        if re.sub(r'\\providecommand(\{[^}]*\})+|\s', '', t) == '' : return
        a0 = len(cv.anch); cv.ctx['qid'] = last_q['id'] if (last_q is not None and sec is not None and last_q['sec'] is sec) else None
        h = cv.finish(cv.conv(t))
        for a in cv.anch[a0:]:
            if a not in cv.labels: cv.set_anchor(a, 'q' if cv.ctx['qid'] else 'chapter', None)
        if cv.ctx['qid']: last_q['body_html'] += '\n' + h
        elif sec is not None: sec['intro_html'] += h
        else: ch['intro_html'] += h
    i = pos
    while True:
        mt = tok.search(txt, i)
        prose.append(txt[i:mt.start() if mt else len(txt)])
        if not mt: break
        k = mt.group(0)
        if k.startswith('\\section') or k.startswith('\\subsection'):
            flush(); seen_sec = True
            t, e = grab(txt, mt.end() - 1)
            if k.startswith('\\subsection'): subn += 1; num = '%d.%d.%d' % (n, secn, subn); lvl = 2
            else:
                secn += 1; subn = 0; lvl = 1; num = '%d.%d' % (n, secn) if '*' not in k else ''
            sec = dict(id='s%02d' % (len(ch['sections']) + 1), title=cv.inline_only(re.sub(r'\\texorpdfstring\{([^{}]*)\}\{([^{}]*)\}', r'\2', t)), number=num, level=lvl, intro_html='', questions=[])
            ch['sections'].append(sec)
            lm = re.compile(r'\s*\\label\{([^}]*)\}').match(txt, e)
            if lm: cv.set_anchor(lm.group(1), 'sec', num, anchor=sec['id'], qid=None); e = lm.end()
            i = e
        elif k.startswith('\\begin{keybox}') and not seen_sec and not ch['glance_html']:
            s0 = mt.end(); k0, e = find_end(txt, s0, 'keybox'); body = txt[s0:k0]
            opt, jj = cv.optarg(body, 0); ch['glance_html'] = cv.finish(cv.conv(body[jj:])); i = e
        elif k.startswith('\\begin{qa}'):
            flush()
            s0 = mt.end(); k0, e = find_end(txt, s0, 'qa'); body = txt[s0:k0]
            tag, jj = cv.optarg(body, 0); tag = (tag or '').replace('\\#', '#').strip(); iv = tag.lower().startswith('interview'); tag = tag[9:].strip(' ;,') if iv else tag; q, jj = cv.reqarg(body, jj); body = body[jj:]
            qidx += 1; qid = 'ch%02d-q%02d' % (n, qidx); cv.ctx['qid'] = qid
            a0 = len(cv.anch); th = cv.inline_only(q); bh = cv.finish(cv.conv(body))
            for a in cv.anch[a0:]:
                if a not in cv.labels: cv.set_anchor(a, 'q', None)
            if sec is None:
                sec = dict(id='s01', title='Questions', number='', level=1, intro_html='', questions=[]); ch['sections'].append(sec)
            qd = dict(id=qid, chapter=n, index=qidx, label='Q%d.%d' % (n, qidx), section=sec['id'], tag=tag, interview=iv, title_html=th, body_html=bh, sec=sec, problem=n in (8, 9))
            sec['questions'].append(qid); ch['questions'].append(qid); order.append(qid); qs[qid] = qd; last_q = qd; i = e
        else:
            prose.append(k); i = mt.end()   # keybox after first section etc: treated as prose
    flush()
    return ch, qs


def run_node(items, macros):
    """Validate every formula by parsing it with KaTeX (the browser renders them); a hash of each passing formula is cached."""
    os.makedirs(CACHE, exist_ok=True)
    cf = os.path.join(CACHE, 'math_ok.json'); ok = set(json.load(open(cf, encoding='utf8'))) if os.path.exists(cf) else set()
    mh = hashlib.sha1(json.dumps(macros, sort_keys=True).encode()).hexdigest()[:8]
    keys = [hashlib.sha1((mh + ('D' if d else 'I') + t).encode()).hexdigest() for t, d in items]
    todo = [i for i, k in enumerate(keys) if k not in ok]; errs = []
    if todo:
        fin, fout = os.path.join(CACHE, 'math_in.json'), os.path.join(CACHE, 'math_out.json')
        json.dump(dict(macros=macros, items=[dict(tex=items[i][0], display=items[i][1]) for i in todo]), open(fin, 'w', encoding='utf8'))
        subprocess.run(['node', os.path.join(W, 'convert', 'mathcheck.js'), fin, fout], check=True)
        bad = {todo[i]: m for i, m in json.load(open(fout, encoding='utf8'))['errors']}
        errs = [(items[i][0], m) for i, m in bad.items()]
        ok.update(keys[i] for i in todo if i not in bad)
        json.dump(sorted(ok), open(cf, 'w', encoding='utf8'))
    return errs


def resolve_refs(h, cv, qmap, chap_of_q, errs):
    def sub(m):
        kind, names, qid0 = m.group(1).split('|')[0], m.group(1).split('|')[1], m.group(1).split('|')[2]
        outs = []
        for nm in [x.strip() for x in names.split(',')]:
            L = cv.labels.get(nm)
            if not L: errs.append('undefined label %s (kind %s) in %s' % (nm, kind, qid0)); outs.append('??'); continue
            k, num = L['kind'], L.get('num'); q = L.get('qid')
            if k in ('q', 'callout') and q and q in qmap: txt = qmap[q]['label']; num = qmap[q]['label'][1:]
            elif k == 'sec': txt = 'Section ' + num
            elif k == 'fig': txt = 'Figure ' + num
            elif k == 'tab': txt = 'Table ' + num
            elif k == 'eq': txt = '(' + num + ')'
            else: txt = 'Section' if k == 'chapter' else '??'
            if kind == 'cref' and k == 'eq': txt = 'equation ' + txt
            if kind == 'Cref' and k == 'eq': txt = 'Equation ' + txt
            if kind == 'qref': txt = qmap[q]['label'] if q in qmap else '??'
            if kind == 'ref': txt = num if num else txt
            if kind == 'eqref' and k == 'eq': txt = '(' + num + ')'
            if kind == 'cref' and k in ('fig', 'sec', 'tab'): txt = txt[0].lower() + txt[1:]
            if kind == 'cref' and k in ('q', 'callout'): pass
            anchor = L.get('anchor')
            if q and q in qmap: href = '{{ROOT}}q/%s.html%s' % (q, '#' + anchor if anchor and k in ('fig', 'eq', 'tab') else '')
            else: href = '{{ROOT}}chapters/ch%02d.html%s' % (L['chapter'], '#' + anchor if anchor else '')
            outs.append('<a class="xref" href="%s">%s</a>' % (href, txt))
        return ', '.join(outs)
    return re.sub(RPH[0] + r'(.*?)' + RPH[1], sub, h)


def svgo(p):
    subprocess.run([os.path.join(W, 'node_modules', '.bin', 'svgo.cmd' if os.name == 'nt' else 'svgo'), p, '--precision', '2', '-q'], check=False, capture_output=True)


def svgo_many(ps):
    subprocess.run([os.path.join(W, 'node_modules', '.bin', 'svgo.cmd' if os.name == 'nt' else 'svgo'), *ps, '--precision', '2', '-q'], check=False, capture_output=True)


def build_assets(cv, macros, used_figs, tikz, no_assets):
    figdir, tkdir = os.path.join(SITE, 'assets', 'fig'), os.path.join(SITE, 'assets', 'tikz'); os.makedirs(figdir, exist_ok=True); os.makedirs(tkdir, exist_ok=True)
    dims, fails = {}, []
    fcf = os.path.join(CACHE, 'figs.json'); fhash = json.load(open(fcf)) if os.path.exists(fcf) else {}
    def svgdim(p):
        t = open(p, encoding='utf8', errors='ignore').read(600); mm = re.search(r'width="([\d.]+)(?:pt)?"\s+height="([\d.]+)(?:pt)?"', t)
        return (round(float(mm.group(1)) * 4 / 3), round(float(mm.group(2)) * 4 / 3)) if mm else None
    todo = []
    for nme in sorted(used_figs):
        src = os.path.join(R, 'figures', nme + '.pdf'); dst = os.path.join(figdir, nme + '.svg')
        if not os.path.exists(src): fails.append('missing figure ' + nme); continue
        if not no_assets:
            fh = hashlib.sha1(open(src, 'rb').read()).hexdigest()
            if not os.path.exists(dst) or fhash.get(nme) != fh: todo.append((nme, src, dst, fh))
    if todo:
        with ThreadPoolExecutor(os.cpu_count() or 4) as ex: list(ex.map(lambda t: subprocess.run(['pdftocairo', '-svg', t[1], t[2]], check=True), todo))
        for i in range(0, len(todo), 150): svgo_many([t[2] for t in todo[i:i + 150]])
        for t in todo: fhash[t[0]] = t[3]
    for nme in sorted(used_figs):
        dst = os.path.join(figdir, nme + '.svg')
        if os.path.exists(dst): dims['fig/' + nme] = svgdim(dst)
    pre = rd(os.path.join(R, 'preamble.tex')); a = pre.index('% ---------- notation'); b = pre.index('% ---------- colours')
    head = pre[:a]
    keep = [l for l in head.split('\n') if not re.search(r'geometry|hyperref|fancyhdr|cleveref|captionsetup|setlist|parindent|graphicspath|pdflscape|multicol|upgreek', l)]
    pre_t = '\n'.join(keep) + pre[a:b] + ''.join(re.findall(r'\\definecolor\{[^}]*\}\{[^}]*\}\{[^}]*\}', pre)) + '\n' + '\n'.join('\\providecommand{\\%s}%s{%s}' % (k, '[%d]' % n if n else '', bd) for k, (n, bd) in macros.items() if k not in ('Re', 'Pr'))
    pre_t = '\\documentclass[border=3pt]{standalone}\n' + pre_t + ''.join('\n\\usetikzlibrary{%s}' % l for l in sorted(cv.tikzlibs)) + '\n' + '\n'.join(TIKZSET) + '\n\\begin{document}\n'
    def one(h):
        dst = os.path.join(tkdir, h + '.svg')
        if os.path.exists(dst) or no_assets: return h, None
        pre = os.path.join(W, 'prebuilt', 'tikz', h + '.svg')
        if os.path.exists(pre): shutil.copyfile(pre, dst); return h, None
        wd = os.path.join(CACHE, 'tikz', h); os.makedirs(wd, exist_ok=True)
        open(os.path.join(wd, 't.tex'), 'w', encoding='utf8').write(pre_t + tikz[h] + '\n\\end{document}\n')
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory', wd, os.path.join(wd, 't.tex')], capture_output=True, text=True, cwd=R)
        if not os.path.exists(os.path.join(wd, 't.pdf')): return h, 'tikz %s failed: %s' % (h, ' '.join(re.findall(r'^!.*', r.stdout, re.M)[:2]))
        subprocess.run(['pdftocairo', '-svg', os.path.join(wd, 't.pdf'), dst], check=True); svgo(dst); os.makedirs(os.path.dirname(pre), exist_ok=True); shutil.copyfile(dst, pre); return h, None
    with ThreadPoolExecutor(6) as ex:
        for h, e in ex.map(one, list(tikz)):
            if e: fails.append(e)
            p = os.path.join(tkdir, h + '.svg')
            if os.path.exists(p): dims['tikz/' + h] = svgdim(p)
    json.dump(fhash, open(fcf, 'w'))
    return dims, fails


def cheatsheets(macros):
    out = []
    for cid, f, title in (('it', 'cs_it.tex', 'Information Theory Cheatsheet'), ('tsf', 'cs_tsf.tex', 'Turbulent Shear Flow Cheatsheet')):
        out.append((cid, title, strip_comments(rd(os.path.join(R, 'chapters', f)))))
    return out


def corrections_html():
    out = []
    for f in sorted(glob.glob(os.path.join(R, 'notes', 'corrections_ch[0-9][0-9].md'))):
        n = int(re.search(r'ch(\d\d)', f).group(1)); items = []
        for l in rd(f).split('\n'):
            l = l.strip()
            if not l.startswith(('-', '*')): continue
            l = l[1:].strip(); mt = re.match(r'\[([^\]]+)\]\s*(.*)', l); tag, t = (mt.group(1), mt.group(2)) if mt else ('', l)
            t = html.escape(t)
            for a, b in (('-&gt;', '\u2192'), ('=&gt;', '\u21d2'), ('&gt;=', '\u2265'), ('&lt;=', '\u2264'), ('!=', '\u2260'), ('&lt;&lt;', '\u226a')): t = t.replace(a, b)
            items.append(dict(tag=tag, html=t))
        if items: out.append(dict(chapter=n, items=items))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--no-assets', action='store_true'); a = ap.parse_args()
    only = [int(x) for x in a.only.split(',') if x]
    macros = collect_macros(); cv = Conv(macros); order = []; chapters = []; qd_all = {}
    files = sorted(f for f in glob.glob(os.path.join(R, 'chapters', 'ch[0-9][0-9]_*.tex')) if int(os.path.basename(f)[2:4]) <= int(os.environ.get('BUILD_MAXCH', 99)))
    for f in files:
        n = int(re.search(r'ch(\d\d)_', os.path.basename(f)).group(1))
        if only and n not in only: continue
        ch, qs = parse_chapter(cv, f, n, order); chapters.append(ch); qd_all.update(qs)
    errs = list(cv.errors)
    # cheatsheets (share conv/math)
    cs = []
    for cid, title, t in cheatsheets(macros):
        m0 = t.index('\\begin{cs}') + len('\\begin{cs}'); m1 = t.rindex('\\end{cs}'); cv.ctx.update(qid=None, chapter=0)
        h = cv.conv(t[m0:m1]); cs.append((cid, title, h))
    # math rendering
    kmac = {'\\' + k: b for k, (n_, b) in macros.items()}
    kmac.update({'\\ne': '\\mathrel{\\mathrlap{\\,/}{=}}', '\\neq': '\\mathrel{\\mathrlap{\\,/}{=}}', '\\@not': '\\mathord{\\,/}'})  # KaTeX's PUA slash glyph shows as tofu in some browsers
    qlab = {q: qd_all[q]['label'] for q in qd_all}
    def mref(m):
        L = cv.labels.get(m.group(2).strip()); 
        if not L: errs.append('undefined label in math: ' + m.group(2)); return '??'
        k = L['kind']; q = L.get('qid')
        return {'fig': 'Figure ' + str(L.get('num')), 'tab': 'Table ' + str(L.get('num')), 'sec': 'Section ' + str(L.get('num')), 'eq': '(' + str(L.get('num')) + ')'}.get(k, qlab.get(q, '??'))
    cv.math = [(re.sub(r'\\(cref|Cref|ref|eqref|qref)\{([^}]*)\}', mref, t), d, ids) for t, d, ids in cv.math]
    merrs = run_node([(t, d) for t, d, _ in cv.math], kmac)
    for t, m in merrs: errs.append('KaTeX: %s :: %s' % (t[:80].replace('\n', ' '), m))
    def fill(h):
        def sm(m):
            i = int(m.group(1)); tex, disp, ids = cv.math[i]; dt = html.escape(tex, quote=True)
            if disp: return '<div class="math display"%s data-tex="%s">%s</div>' % (''.join(' id="%s"' % ids[:1]) if ids else '', dt, ''.join('<span id="%s"></span>' % x for x in ids[1:]))
            return '<span class="math" data-tex="%s"></span>' % dt
        return re.sub(MPH[0] + r'(\d+)' + MPH[1], sm, h)
    qmap = {q: qd_all[q] for q in qd_all}
    dims, afails = build_assets(cv, macros, Conv.used_figs, cv.tikz, a.no_assets)
    def imgdims(h):
        def sm(m):
            key = m.group(2) + '/' + m.group(3); d = dims.get(key)
            return m.group(1) + (' width="%d" height="%d"' % d if d else '') + m.group(4)
        return re.sub(r'(<img [^>]*?src="\{\{ROOT\}\}assets/(fig|tikz)/([^".]+)\.svg")([^>]*>)', sm, h)
    fin = lambda h: imgdims(fill(resolve_refs(h, cv, qmap, None, errs)))
    questions = {}; secq = {}
    for qid, q in qd_all.items():
        pl = plain_of(q['title_html'] + ' ' + q['body_html'], cv.math); bh = q['body_html']
        fl = dict(figure='<figure' in bh or 'class="tikz"' in bh, proof='class="proof"' in bh, example='callout example' in bh, correction='callout corr' in bh, problem=q['problem'], key='callout key' in bh, interview=q.get('interview', False))
        refs_out = sorted(set(re.findall(r'href="\{\{ROOT\}\}q/(ch\d\d-q\d\d)\.html', resolve_refs(bh, cv, qmap, None, []))) - {qid})
        questions[qid] = dict(id=qid, chapter=q['chapter'], index=q['index'], label=q['label'], section=q['section'], tag=q['tag'], title_html=fin(q['title_html']), body_html=fin(bh), plain=pl,
                              flags=fl, words=len(re.sub(MPH[0] + r'\d+' + MPH[1], '', re.sub(r'<[^>]+>', ' ', bh)).split()), refs_out=refs_out, refs_in=[])
    for qid, q in questions.items():
        for r in q['refs_out']:
            if r in questions: questions[r]['refs_in'].append(qid)
    for ch in chapters:
        ch['glance_html'] = fin(ch['glance_html']); ch['intro_html'] = fin(ch['intro_html'])
        ch['title'] = fin(ch['title'])
        for s in ch['sections']: s['intro_html'] = fin(s['intro_html']); s['title'] = fin(s['title']); s.pop('sec', None)
    cheat = []
    for cid, title, h in cs:
        cards = []
        for k, part in enumerate(h.split('\x05')[1:], 1):
            t, body = part.split('\x06', 1)
            def item(m):
                ls = re.split(r'(?<=[;.]) (?=[A-Z\ue000])', m.group(2).strip())
                return '<div class="cs-i"><div class="cs-t">%s</div><div class="cs-b">%s</div></div>' % (m.group(1), ''.join('<span class="cs-l">%s</span>' % x.strip() for x in ls if x.strip()))
            b = re.sub(r'<p><strong>(.*?)</strong>\s+(.*?)</p>', item, cv.finish(body), flags=re.S)
            cards.append('<section class="cs-card" id="s%d"><h3>%s</h3>%s</section>' % (k, t, b))
        cheat.append(dict(id=cid, title=title, html=fin('\n'.join(cards))))
    model = dict(macros=kmac, parts=PARTS, chapters=chapters, questions=questions, order=order, cheatsheets=cheat, corrections=corrections_html())
    model = json.loads(json.dumps(model))
    os.makedirs(CACHE, exist_ok=True)
    json.dump(model, open(os.path.join(CACHE, 'site_model.json' if not only else 'site_model.partial.json'), 'w', encoding='utf8'), ensure_ascii=False)
    errs += afails
    print('chapters', len(chapters), 'questions', len(questions), 'math', len(cv.math), 'tikz', len(cv.tikz), 'figs', len(Conv.used_figs), 'errors', len(errs))
    seen = set()
    for e in errs:
        if e not in seen: print('ERR', e[:260]); seen.add(e)
    sys.exit(1 if errs else 0)


if __name__ == '__main__': main()
