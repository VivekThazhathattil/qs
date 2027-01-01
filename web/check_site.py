#!/usr/bin/env python3
"""Sanity-check site/: links, anchors, tag balance, page budgets, question pages vs. model. Exit 1 on errors."""
import argparse, html, json, re, sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

WEB = Path(__file__).resolve().parent
SITE = WEB.parent / 'site'
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
LOOSE = set('p li tr td th thead tbody tfoot dt dd option colgroup'.split())
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)((?:"[^"]*"|\'[^\']*\'|[^>"\'])*)>')
ATTR = re.compile(r'\b(href|src)\s*=\s*"([^"]*)"')
IDS = re.compile(r'\bid\s*=\s*"([^"]*)"')
PAGE_BUDGET, CSS_BUDGET, JS_BUDGET = 450_000, 24_000, 40_000


def scan(path):
    t = path.read_text(encoding='utf-8')
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    t = re.sub(r'(<(script|style)\b[^>]*>).*?(</\2>)', r'\1\3', t, flags=re.S)
    return t


def balance(text):
    st, errs = [], []
    for m in TAG.finditer(text):
        close, name = m.group(1), m.group(2).lower()
        if name in VOID or name in LOOSE or m.group(3).rstrip().endswith('/'):
            continue
        if not close:
            st.append(name)
        elif st and st[-1] == name:
            st.pop()
        elif name in st:
            errs.append(f'</{name}> closes over <{st[-1]}>')
            while st.pop() != name:
                pass
        else:
            errs.append(f'stray </{name}>')
    errs += [f'unclosed <{n}>' for n in st]
    return errs[:5]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default=str(WEB / 'cache' / 'site_model.json'))
    a = ap.parse_args()
    errors, warns = [], []
    pages = sorted(SITE.rglob('*.html'))
    ids, refs, texts = {}, [], {}
    for p in pages:
        t = scan(p)
        texts[p] = t
        ids[p] = set(IDS.findall(t))
        for k, v in ATTR.findall(t):
            refs.append((p, k, html.unescape(v)))
        for e in balance(t):
            errors.append(f'{p.relative_to(SITE)}: markup {e}')
        if (n := p.stat().st_size) > PAGE_BUDGET:
            warns.append(f'{p.relative_to(SITE)}: {n // 1000} KB exceeds page budget')
    bad = 0
    for p, k, v in refs:
        if re.match(r'(https?:|mailto:|data:|javascript:|#?$)', v) and not v.startswith('#'):
            continue
        u = urlsplit(v)
        if u.scheme or (u.netloc and not u.path):
            continue
        tgt = p if not u.path else (p.parent / unquote(u.path)).resolve()
        if not tgt.exists() or not tgt.is_file():
            bad += 1
            errors.append(f'{p.relative_to(SITE)}: broken {k} -> {v}')
            continue
        if u.fragment and u.fragment != 'focus' and not u.fragment.startswith(('q=', 'ch=', 'part=', 'st=', 'has=')) and tgt.suffix == '.html':
            if tgt not in ids:
                ids[tgt] = set(IDS.findall(scan(tgt)))
            if unquote(u.fragment) not in ids[tgt]:
                errors.append(f'{p.relative_to(SITE)}: missing anchor {v}')
    for f, lim in (('assets/css/site.css', CSS_BUDGET),):
        if (SITE / f).stat().st_size > lim:
            warns.append(f'{f}: {(SITE / f).stat().st_size} bytes > {lim}')
    js = sum((SITE / 'assets/js' / f).stat().st_size for f in ('core.js', 'pages.js'))
    if js > JS_BUDGET:
        warns.append(f'core+pages JS {js} bytes > {JS_BUDGET}')
    mp = Path(a.model)
    if mp.exists():
        m = json.loads(mp.read_text(encoding='utf-8'))
        qs = m['questions']
        nq = len(list((SITE / 'q').glob('*.html')))
        if nq != len(qs):
            errors.append(f'question pages {nq} != model {len(qs)}')
        for i, q in qs.items():
            f = SITE / 'q' / f'{i}.html'
            if not f.exists():
                continue
            raw = f.read_text(encoding='utf-8')
            if q['title_html'] not in raw:
                errors.append(f'q/{i}.html: title missing')
            b = q['body_html'].replace('{{ROOT}}', '../')
            if b not in raw:
                errors.append(f'q/{i}.html: body missing or altered')
        for c in m['chapters']:
            if not (SITE / 'chapters' / f'{c["slug"]}.html').exists():
                errors.append(f'chapter page {c["slug"]} missing')
        for c in m['cheatsheets']:
            if not (SITE / 'cheatsheets' / f'{c["id"]}.html').exists():
                errors.append(f'cheatsheet {c["id"]} missing')
    else:
        warns.append(f'model {mp} not found; skipped content checks')
    sizes = sorted(((p.stat().st_size, p) for p in (SITE / 'q').glob('*.html')), reverse=True)
    print(f'{len(pages)} html pages, {len(refs)} links checked; largest question page: ' + (f'{sizes[0][0] // 1000} KB ({sizes[0][1].name})' if sizes else 'none'))
    for w in warns:
        print('warning:', w)
    for e in errors[:60]:
        print('ERROR:', e)
    if len(errors) > 60:
        print(f'... {len(errors) - 60} more errors')
    print('FAILED' if errors else 'OK')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
