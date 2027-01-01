"""Merge staged OneNote Q&A (notes/onenote/*.tex, blocks preceded by '%%CH NN') into chapters/chNN_*.tex after the last existing \\end{qa}.
Idempotent: a block whose label already exists in the chapter is skipped. Usage: python web/convert/merge_onenote.py [--dry]"""
import re, glob, sys, os
dry = '--dry' in sys.argv; root = os.path.join(os.path.dirname(__file__), '..', '..')
blocks = {}
for f in sorted(glob.glob(os.path.join(root, 'notes', 'onenote', '*.tex'))):
    if os.environ.get('SKIP9') and 'nb9' in f: continue
    if os.environ.get('ONLY') and not re.search(os.environ['ONLY'], os.path.basename(f)): continue
    t = open(f, encoding='utf-8').read()
    parts = re.split(r'^%%CH\s+(\d+)[^\n]*\n', t, flags=re.M)
    for k in range(1, len(parts), 2):
        for b in re.findall(r'\\begin\{qa\}.*?\\end\{qa\}', parts[k + 1], re.S):
            blocks.setdefault(int(parts[k]), []).append(b)
tot = 0
for n, bl in sorted(blocks.items()):
    fs = glob.glob(os.path.join(root, 'chapters', 'ch%02d_*.tex' % n))
    if len(fs) != 1: print('no chapter file for', n); continue
    s = open(fs[0], encoding='utf-8').read(); add = []
    for b in bl:
        lab = re.search(r'\\label\{([^}]+)\}', b)
        if lab and ('\\label{%s}' % lab.group(1)) in s: continue
        add.append(b)
    if not add: continue
    i = s.rfind('\\end{qa}'); i = i + 8 if i >= 0 else len(s.rstrip())
    s2 = s[:i] + '\n\n' + '\n\n'.join(add) + s[i:]
    print('ch%02d: +%d' % (n, len(add))); tot += len(add)
    if not dry: open(fs[0], 'w', encoding='utf-8', newline='').write(s2)
print('total', tot)
