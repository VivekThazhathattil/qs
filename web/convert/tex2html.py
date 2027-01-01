"""LaTeX (closed subset used by this book) -> HTML. Math is passed through as placeholders for KaTeX; unknown constructs are collected as errors."""
import re, html, unicodedata, hashlib

PB = '\x01'                      # paragraph/block break marker
MPH = ('\ue000', '\ue001')       # math placeholder delimiters
RPH = ('\ue002', '\ue003')       # reference placeholder delimiters
CALL = {'definition': ('definition', 'Definition'), 'theorem': ('theorem', 'Theorem'), 'lemma': ('lemma', 'Lemma'), 'example': ('example', 'Example'),
        'intuition': ('intuition', 'Intuition'), 'corrnote': ('corr', 'Correction to the original notes'), 'pitfall': ('pitfall', 'Common pitfall'), 'keybox': ('key', 'Key result')}
MATHENV = {'equation': (True, 'equation'), 'equation*': (False, 'equation'), 'align': (True, 'align'), 'align*': (False, 'align'), 'gather': (True, 'gather'), 'gather*': (False, 'gather'), 'multline': (True, 'equation'), 'multline*': (False, 'equation')}
ACC = {"'": '\u0301', '`': '\u0300', '^': '\u0302', '"': '\u0308', '~': '\u0303', '=': '\u0304', '.': '\u0307', 'H': '\u030b', 'v': '\u030c', 'c': '\u0327', 'u': '\u0306', 'r': '\u030a'}
IGN0 = set('relax noindent centering raggedright raggedleft bfseries itshape normalfont small footnotesize scriptsize large Large LARGE normalsize tiny huge Huge hfill vfill medskip smallskip bigskip newpage clearpage par nopagebreak pagebreak linebreak sloppy fussy rm bf it sf tt sc sl upshape mdseries rmfamily sffamily ttfamily protect strut ignorespaces displaystyle'.split())
IGN1 = set('vspace hspace vspace* hspace* Needspace Needspace* phantom hphantom vphantom pagebreak nopagebreak addcontentsline'.split())
SPC = {',': '\u2009', ';': '\u2004', ':': '\u2005', ' ': ' ', 'quad': '\u2003', 'qquad': '\u2003\u2003', '!': '', '-': '', '@': '', '/': ''}
SYM = {'&': '&amp;', '%': '%', '#': '#', '$': '$', '_': '_', '{': '{', '}': '}', 'textbackslash': '\\', 'textasciitilde': '~', 'textasciicircum': '^', 'ldots': '\u2026', 'dots': '\u2026', 'S': '\u00a7', 'P': '\u00b6',
       'textdegree': '\u00b0', 'degree': '\u00b0', 'copyright': '\u00a9', 'ss': '\u00df', 'ae': '\u00e6', 'AE': '\u00c6', 'o': '\u00f8', 'O': '\u00d8', 'aa': '\u00e5', 'AA': '\u00c5', 'l': '\u0142', 'L': '\u0141', 'i': '\u0131', 'j': '\u0237',
       'textbullet': '\u2022', 'textrightarrow': '\u2192', 'textless': '<', 'textgreater': '>', 'textbar': '|', 'LaTeX': 'LaTeX', 'TeX': 'TeX', 'textmu': '\u03bc', 'times': '\u00d7', 'textminus': '\u2212', 'checkmark': '\u2713', 'textellipsis': '\u2026', 'S ': '\u00a7'}


class TexError(Exception): pass


def grab(s, i, o='{', c='}'):
    """s[i]==o -> (content, index after matching c); skips escaped braces."""
    assert s[i] == o, (s[i:i + 30], i)
    d, j = 0, i
    while j < len(s):
        ch = s[j]
        if ch == '\\': j += 2; continue
        if ch == o: d += 1
        elif ch == c:
            d -= 1
            if d == 0: return s[i + 1:j], j + 1
        j += 1
    raise TexError('unbalanced ' + o + ' near ' + s[i:i + 40])


def skipws(s, i):
    while i < len(s) and s[i] in ' \t\n': i += 1
    return i


def find_end(s, i, env):
    """index of matching \\end{env} for a \\begin{env} whose body starts at i."""
    pat = re.compile(r'\\(begin|end)\{' + re.escape(env) + r'\}')
    d = 1
    for m in pat.finditer(s, i):
        d += 1 if m.group(1) == 'begin' else -1
        if d == 0: return m.start(), m.end()
    raise TexError('missing \\end{%s}' % env)


def strip_comments(s):
    parts = re.split(r'(\\begin\{verbatim\}.*?\\end\{verbatim\})', s, flags=re.S)
    return ''.join(x if i % 2 else re.sub(r'(?<!\\)((?:\\\\)*)%[^\n]*', r'\1', x) for i, x in enumerate(parts))


def parse_macros(text):
    """\\newcommand/\\renewcommand/\\providecommand/\\DeclareMathOperator -> {name: (nargs, body)}; first definition wins for provide."""
    out = {}
    for m in re.finditer(r'\\(newcommand|renewcommand|providecommand|DeclareMathOperator\*?)\s*\{?\\([A-Za-z0-9]+|.)\}?', text):
        kind, name = m.group(1), m.group(2)
        j = skipws(text, m.end()); n = 0
        if kind.startswith('Declare'):
            if text[j] != '{': continue
            body, _ = grab(text, j); star = '*' in kind
            out[name] = (0, ('\\operatorname*{' if star else '\\operatorname{') + body + '}'); continue
        if text[j] == '[':
            k = text.index(']', j); n = int(text[j + 1:k]); j = skipws(text, k + 1)
        if j >= len(text) or text[j] != '{': continue
        body, _ = grab(text, j)
        if kind == 'providecommand' and name in out: continue
        out[name] = (n, body)
    return out


class Conv:
    def __init__(self, macros, labels=None):
        self.macros = macros
        self.math = []              # [(tex, display)]
        self.errors = []
        self.tikz = {}              # hash -> source
        self.labels = {} if labels is None else labels   # name -> dict(kind, num, qid, anchor, title)
        self.ctx = dict(chapter=0, qid=None, eq=0, fig=0, tab=0)
        self.anch = []; self.tikzlibs = set()

    # ------------------------------------------------------------------ helpers
    def err(self, msg): self.errors.append('%s [q=%s]' % (msg, self.ctx.get('qid')))

    def mph(self, tex, display=False, env=None, ids=()):
        tex = tex.replace('\\begin{psmallmatrix}', '\\left(\\begin{smallmatrix}').replace('\\end{psmallmatrix}', '\\end{smallmatrix}\\right)')
        self.math.append((tex, display, tuple(ids))); return MPH[0] + str(len(self.math) - 1) + MPH[1]

    def inline(self, s):
        return self.finish(self.conv(s))

    def finish(self, t):
        """split on PB, wrap loose text into <p>; display-math-only segments stay unwrapped."""
        out = []
        for p in (x.strip() for x in t.split(PB)):
            if not p: continue
            m = re.fullmatch(MPH[0] + r'(\d+)' + MPH[1], p)
            if (m and self.math[int(m.group(1))][1]) or re.match(r'<(div|ul|ol|dl|figure|table|hr|h\d|p|section|pre)\b', p): out.append(p)
            else: out.append('<p>' + p + '</p>')
        return '\n'.join(out)

    def inline_only(self, s):
        return self.conv(s).replace(PB, ' ').strip()

    # ------------------------------------------------------------------ core
    def conv(self, s):
        out, i, n = [], 0, len(s)
        while i < n:
            c = s[i]
            if c == '\\':
                i = self.cmd(s, i, out)
            elif c == '$':
                if s.startswith('$$', i):
                    j = s.index('$$', i + 2); out.append(PB + self.mph(s[i + 2:j], True) + PB); i = j + 2
                else:
                    j = i + 1
                    d = 0
                    while j < n and not (s[j] == '$' and d == 0):
                        if s[j] == '\\': j += 2; continue
                        d += (s[j] == '{') - (s[j] == '}'); j += 1
                    if j >= n: self.err('unterminated $'); break
                    out.append(self.mph(s[i + 1:j])); i = j + 1
            elif c == '~': out.append('\u00a0'); i += 1
            elif c == '\n':
                j = i
                while j < n and s[j] in ' \t\n': j += 1
                out.append(PB if s.count('\n', i, j) >= 2 else ' '); i = j
            elif s.startswith('---', i): out.append('\u2014'); i += 3
            elif s.startswith('--', i): out.append('\u2013'); i += 2
            elif s.startswith('``', i): out.append('\u201c'); i += 2
            elif s.startswith("''", i): out.append('\u201d'); i += 2
            elif c == '`': out.append('\u2018'); i += 1
            elif c == "'": out.append('\u2019'); i += 1
            elif c in '{}': i += 1
            elif c == '&': out.append('&amp;'); i += 1
            elif c == '<': out.append('&lt;'); i += 1
            elif c == '>': out.append('&gt;'); i += 1
            else:
                j = i
                while j < n and s[j] not in '\\$~\n-`\'{}&<>': j += 1
                if j == i: j = i + 1
                out.append(s[i:j]); i = j
        return ''.join(out)

    def optarg(self, s, j):
        j2 = skipws(s, j)
        if j2 < len(s) and s[j2] == '[':
            v, k = grab(s, j2, '[', ']'); return v, k
        return None, j

    def reqarg(self, s, j):
        j = skipws(s, j)
        if j >= len(s): raise TexError('missing argument')
        if s[j] == '{': return grab(s, j)
        if s[j] == '\\':
            m = re.match(r'\\([A-Za-z]+|.)', s[j:]); return m.group(0), j + len(m.group(0))
        return s[j], j + 1

    def cmd(self, s, i, out):
        m = re.compile(r'\\([A-Za-z]+\*?|.)', re.S).match(s, i)
        name = m.group(1); j = m.end()
        if name.endswith('*') and name[:-1] in ('section', 'subsection', 'subsubsection', 'chapter', 'vspace', 'hspace', 'paragraph'): name = name[:-1]
        if name == 'begin':
            env, j = grab(s, j); return self.env(s, j, env, out)
        if name == '(':
            k = s.index('\\)', j); out.append(self.mph(s[j:k])); return k + 2
        if name == '[':
            k = s.index('\\]', j); out.append(PB + self.mph(s[j:k], True) + PB); return k + 2
        if name == '\\':
            self.optarg(s, j); out.append('<br>'); return j
        if name in SPC: out.append(SPC[name]); return j
        if name in SYM and name != 'i' and name != 'j' or name in ('i', 'j', 'l', 'o', 'L', 'O'):
            out.append(SYM[name]); return skipws(s, j) if name[-1].isalpha() else j
        if name in ACC:
            j2 = skipws(s, j)
            if j2 < len(s) and s[j2] == '{': arg, j3 = grab(s, j2)
            elif s[j2] == '\\':
                mm = re.match(r'\\([A-Za-z]+)', s[j2:]); arg = '\\' + mm.group(1) if mm else s[j2]; j3 = j2 + len(arg)
            else: arg, j3 = s[j2], j2 + 1
            base = {'\\i': '\u0131', '\\j': '\u0237'}.get(arg, arg)
            out.append(unicodedata.normalize('NFC', base + ACC[name]) if base else ACC[name]); return j3
        if name in IGN0: return skipws(s, j) if name[-1].isalpha() else j
        if name == 'setlength':
            _, j = self.reqarg(s, j); _, j = self.reqarg(s, j); return j
        if name in IGN1:
            self.optarg(s, j); a, j = self.reqarg(s, j); return j
        if name == 'qed': out.append('<span class="qed">\u220e</span>'); return j
        if name == 'resizebox':
            for _ in range(2): _, j = self.reqarg(s, j)
            a, j = self.reqarg(s, j); out.append(self.conv(a)); return j
        if name == 'captionof':
            k, j = self.reqarg(s, j); a, j = self.reqarg(s, j); self.ctx['fig'] += 1
            out.append(PB + '<p class="figcap"><span class="fig-no">Figure %d.%d.</span> %s</p>' % (self.ctx['chapter'], self.ctx['fig'], self.inline_only(a)) + PB); return j
        if name == 'usetikzlibrary':
            a, j = self.reqarg(s, j); self.tikzlibs.add(a); return j
        if name == 'csh':
            a, j = self.reqarg(s, j); out.append('\x05' + self.inline_only(a) + '\x06'); return j
        if name == 'css':
            a, j = self.reqarg(s, j); out.append(PB + '<strong>%s</strong> ' % self.inline_only(a)); return j
        if name == 'item': out.append('<!--item-->'); return j
        if name in ('gloss', 'glossa'):
            a, j = self.reqarg(s, j); b, j = self.reqarg(s, j)
            out.append('<span class="gloss%s" role="button" tabindex="0" title="Click for a plain explanation">%s</span><span class="gloss-body" hidden>%s</span>' % (' ga' if name == 'glossa' else '', self.inline_only(a), self.inline_only(b))); return j
        fm = {'textbf': 'strong', 'emph': 'em', 'textit': 'em', 'textsl': 'em', 'texttt': 'code', 'underline': 'u', 'textsuperscript': 'sup', 'textsubscript': 'sub', 'textsf': 'span', 'textmd': 'span'}
        if name in fm:
            a, j = self.reqarg(s, j); t = fm[name]; out.append('<%s>%s</%s>' % (t, self.inline_only(a), t)); return j
        if name == 'textsc':
            a, j = self.reqarg(s, j); out.append('<span class="sc">%s</span>' % self.inline_only(a)); return j
        if name in ('textrm', 'textnormal', 'mbox', 'text', 'ensuremath', 'hbox'):
            a, j = self.reqarg(s, j); out.append(self.inline_only(a) if name != 'ensuremath' else self.mph(a)); return j
        if name in ('textcolor', 'colorbox', 'fcolorbox'):
            a, j = self.reqarg(s, j)
            if name == 'fcolorbox': a, j = self.reqarg(s, j)
            b, j = self.reqarg(s, j); out.append(self.inline_only(b)); return j
        if name == 'color': a, j = self.reqarg(s, j); return j
        if name == 'footnote':
            a, j = self.reqarg(s, j); out.append('<span class="fn"> (%s)</span>' % self.inline_only(a)); return j
        if name == 'url':
            a, j = self.reqarg(s, j); out.append('<a href="%s">%s</a>' % (html.escape(a), html.escape(a))); return j
        if name == 'href':
            a, j = self.reqarg(s, j); b, j = self.reqarg(s, j); out.append('<a href="%s">%s</a>' % (html.escape(a), self.inline_only(b))); return j
        if name in ('cref', 'Cref', 'ref', 'eqref', 'qref', 'autoref', 'pageref', 'vref'):
            a, j = self.reqarg(s, j)
            out.append(RPH[0] + name + '|' + a + '|' + str(self.ctx.get('qid')) + RPH[1]); return j
        if name == 'label':
            a, j = self.reqarg(s, j); self.anch.append(a); return j
        if name == 'remark':
            a, j = self.reqarg(s, j); out.append(PB + '<p class="remark"><em>Remark.</em> ' + self.inline_only(a) + '</p>' + PB); return j
        if name in ('providecommand', 'newcommand', 'renewcommand', 'DeclareMathOperator'):
            return self.skip_def(s, j)
        if name == 'includegraphics':
            opt, j = self.optarg(s, j); a, j = self.reqarg(s, j); out.append(self.img(a, opt)); return j
        if name in ('hline', 'toprule', 'midrule', 'bottomrule'): return j
        if name == 'caption': a, j = self.reqarg(s, j); self.cap = a; return j
        if name in self.macros and name != 'qref':
            for _ in range(self.macros[name][0]): _, j = self.reqarg(s, j)
            out.append(self.mph(s[i:j])); return j
        if name == 'texorpdfstring':
            a, j = self.reqarg(s, j); b, j = self.reqarg(s, j); out.append(self.inline_only(b)); return j
        if name in ('subsection', 'subsubsection', 'paragraph'):
            a, j = self.reqarg(s, j); out.append(PB + '<h4>%s</h4>' % self.inline_only(a) + PB); return j
        self.err('unknown command \\' + name + ' near: ' + s[max(0, i - 40):i + 60].replace('\n', ' '))
        return j

    def skip_def(self, s, j):
        j = skipws(s, j)
        if s[j] == '{': _, j = grab(s, j)
        else: j = re.compile(r'\\[A-Za-z]+').match(s, j).end()
        j = skipws(s, j)
        if s[j] == '[': j = s.index(']', j) + 1; j = skipws(s, j)
        if j < len(s) and s[j] == '[': j = s.index(']', j) + 1; j = skipws(s, j)
        _, j = grab(s, j); return j

    # ------------------------------------------------------------------ images / tikz
    def img(self, name, opt):
        w = None
        if opt:
            mm = re.search(r'width\s*=\s*([0-9.]+)\\(?:textwidth|linewidth)', opt)
            if mm: w = float(mm.group(1))
        name = name.strip()
        self.used_figs.add(name)
        st = ' style="max-width:%d%%"' % round(w * 100) if w else ''
        return '<img src="{{ROOT}}assets/fig/%s.svg" alt="" loading="lazy"%s>' % (name, st)

    used_figs = set()

    def tikz_img(self, src):
        h = hashlib.sha1(src.encode()).hexdigest()[:12]; self.tikz[h] = src
        return '<img class="tikz" src="{{ROOT}}assets/tikz/%s.svg" alt="" loading="lazy" data-tikz="%s">' % (h, h)

    # ------------------------------------------------------------------ environments
    def env(self, s, j, env, out):
        j0 = j
        if env in MATHENV:
            k, e = find_end(s, j, env); body = s[j:k]; numbered, kind = MATHENV[env]
            out.append(PB + self.display(body, numbered, kind) + PB); return e
        k, e = find_end(s, j, env); body = s[j:k]
        if env == 'verbatim':
            out.append(PB + '<pre class="code"><code>' + html.escape(body.strip('\n')) + '</code></pre>' + PB); return e
        if env in CALL:
            cls, title = CALL[env]
            opt, jj = self.optarg(body, 0); body = body[jj:]
            if env == 'keybox' and opt is None: opt = None
            t = title
            if opt:
                o = self.inline_only(opt)
                t = o if env in ('keybox', 'intuition') else (title + ' (' + o + ')' if env != 'example' else title + ' \u2014 ' + o)
            anchors0 = len(self.anch); inner = self.finish(self.conv(body)); cid = None
            for a in self.anch[anchors0:]: self.set_anchor(a, 'callout', None)
            out.append(PB + '<div class="callout %s"><div class="callout-title">%s</div><div class="callout-body">%s</div></div>' % (cls, t, inner) + PB); return e
        if env == 'proof':
            opt, jj = self.optarg(body, 0); body = body[jj:]; lab = self.inline_only(opt) if opt else 'Proof'
            out.append(PB + '<div class="proof"><span class="proof-label">%s.</span> %s</div>' % (lab, self.finish(self.conv(body))) + PB); return e
        if env in ('itemize', 'enumerate', 'description'):
            out.append(PB + self.lst(body, env) + PB); return e
        if env == 'center':
            out.append(PB + '<div class="center">' + self.finish(self.conv(body)) + '</div>' + PB); return e
        if env in ('figure', 'figure*', 'table', 'table*'):
            out.append(PB + self.figure(body, env.startswith('table')) + PB); return e
        if env == 'tikzpicture':
            out.append(self.tikz_img('\\begin{tikzpicture}' + (s[j0:k]) + '\\end{tikzpicture}')); return e
        if env == 'tabular':
            out.append(PB + self.tabular(body) + PB); return e
        if env in ('small', 'footnotesize', 'scriptsize', 'quote', 'minipage', 'flushleft', 'flushright', 'samepage'):
            if env == 'minipage':
                a, jj = self.reqarg(body, skipws(body, 0)) if body.lstrip().startswith('[') is False else (None, 0)
                body = body[jj:] if a is not None else body
            out.append(PB + '<div class="%s">%s</div>' % ('quote' if env == 'quote' else 'block', self.finish(self.conv(body))) + PB); return e
        self.err('unknown environment ' + env); return e

    def set_anchor(self, name, kind, num, **kw):
        d = self.labels.setdefault(name, {}); d.update(dict(kind=kind, num=num, qid=self.ctx.get('qid'), chapter=self.ctx['chapter']), **kw)

    def display(self, body, numbered, kind):
        tags = []; ids = []
        if numbered:
            rows = re.split(r'(?<!\\)\\\\', body) if kind in ('align', 'gather') else [body]
            new = []
            for r in rows:
                if kind in ('align', 'gather') and not r.strip(): new.append(r); continue
                lab = re.findall(r'\\label\{([^}]*)\}', r); nonum = re.search(r'\\(nonumber|notag)', r)
                r2 = re.sub(r'\\(label\{[^}]*\}|nonumber|notag)', '', r)
                if not nonum:
                    self.ctx['eq'] += 1; num = '%d.%d' % (self.ctx['chapter'], self.ctx['eq'])
                    for l in lab: self.set_anchor(l, 'eq', num, anchor='eq-' + l.replace(':', '-')); ids.append('eq-' + l.replace(':', '-'))
                    r2 = r2.rstrip() + ' \\tag{%s}' % num
                new.append(r2)
            body = ('\\\\'.join(new))
        else:
            body = re.sub(r'\\(label\{[^}]*\}|nonumber|notag)', '', body)
        if kind == 'align': body = '\\begin{align*}' + body + '\\end{align*}'
        elif kind == 'gather': body = '\\begin{gather*}' + body + '\\end{gather*}'
        return self.mph(body.strip(), True, ids=ids)

    def lst(self, body, env):
        opt = None
        if env == 'enumerate':
            opt, jj = self.optarg(body, 0); body = body[jj:]
        body = self.conv(body)  # items marked by <!--item-->
        chunks = body.split('<!--item-->')
        pre, items = chunks[0], chunks[1:]
        if pre.strip(PB + ' \n'): self.err('text before first \\item in list')
        if env == 'description':
            lis = []
            for it in items:
                m = re.match(r'\s*\[(.*?)\]', it, re.S)
                lis.append('<dt>%s</dt><dd>%s</dd>' % (m.group(1) if m else '', self.finish(it[m.end():] if m else it)))
            return '<dl>' + ''.join(lis) + '</dl>'
        tag = 'ul' if env == 'itemize' else 'ol'; attr = ''
        if opt:
            ty = {'a': 'a', 'A': 'A', 'i': 'i', 'I': 'I', '1': '1'}
            for k, v in ty.items():
                if k in re.sub(r'[^aAiI1]', '', opt)[:1] and re.search(r'\w', opt): attr = ' type="%s"' % v; break
            pm = re.match(r'^(.*?)([aAiI1])(.*)$', opt)
            if pm and (pm.group(1) or pm.group(3)): attr += ' data-fmt="%s"' % html.escape(opt)
        lis = []
        for it in items:
            m = re.match(r'\s*\[(.*?)\]', it, re.S)
            lis.append('<li%s>%s</li>' % (' data-label="%s"' % html.escape(m.group(1)) if m else '', self.finish(it[m.end():] if m else it)))
        return '<%s%s>%s</%s>' % (tag, attr, ''.join(lis), tag)

    def tabular(self, body):
        _, jj = grab(body, skipws(body, 0)); body = body[jj:]
        body = re.sub(r'\\(toprule|midrule|bottomrule|hline)\b', '', body); body = re.sub(r'\\cmidrule(\([^)]*\))?\{[^}]*\}', '', body)
        rows = [r for r in re.split(r'(?<!\\)\\\\(?:\[[^\]]*\])?', body) if r.strip()]
        trs = []
        for ri, r in enumerate(rows):
            cells = re.split(r'(?<!\\)&', r); tds = []
            for c in cells:
                c = c.strip(); span = ''
                mm = re.match(r'\\multicolumn\{(\d+)\}\{[^}]*\}', c)
                if mm: span = ' colspan="%s"' % mm.group(1); a, jx = grab(c, c.index('{', mm.end() - 0 if False else mm.end())); c = a
                tds.append('<td%s>%s</td>' % (span, self.inline_only(c)))
            trs.append('<tr>%s</tr>' % ''.join(tds))
        return '<div class="tbl-wrap"><table class="tbl">%s</table></div>' % ''.join(trs)

    def figure(self, body, is_table):
        body = re.sub(r'^\s*\[[^\]]*\]', '', body)
        self.cap = None; self.anch_start = len(self.anch)
        key = 'tab' if is_table else 'fig'
        self.ctx[key] += 1; num = '%d.%d' % (self.ctx['chapter'], self.ctx[key]); fid = '%s-ch%d-%d' % (key, self.ctx['chapter'], self.ctx[key])
        a0 = len(self.anch)
        cap_m = re.search(r'\\caption\s*(\[[^\]]*\])?\s*\{', body)
        cap = None
        if cap_m:
            cs = cap_m.end() - 1; cap, ce = grab(body, cs); body = body[:cap_m.start()] + body[ce:]
        inner = self.finish(self.conv(body))
        for a in self.anch[a0:]: self.set_anchor(a, key, num, anchor=fid)
        capt = self.inline_only(cap) if cap else ''
        alt = html.escape(re.sub(r'<[^>]+>|' + MPH[0] + r'\d+' + MPH[1] + '|' + RPH[0] + '[^' + RPH[1] + ']*' + RPH[1], '', capt)[:140])
        inner = inner.replace('alt=""', 'alt="%s"' % alt)
        inner = re.sub(r'^<p>(.*)</p>$', r'\1', inner, flags=re.S) if inner.count('<p>') == 1 and '<p>' == inner[:3] else inner
        return '<figure class="fig" id="%s">%s<figcaption><span class="fig-no">%s %s.</span> %s</figcaption></figure>' % (fid, inner, 'Table' if is_table else 'Figure', num, capt)
