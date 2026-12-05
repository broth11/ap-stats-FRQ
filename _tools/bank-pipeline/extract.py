"""Extract structured blocks (text with LaTeX math, tables, figure crops, bullets) from the AP Classroom FRQ bank PDF.
Usage: from extract import Page; Page(doc, pno).blocks()"""
import re, html, collections
import wordninja
import pymupdf as fitz

HDR_Y = 62.0
FTR_Y = 765.0
TABLE_RGB = (0.0, 0.3412, 0.4863)
GREEN = (0.8902, 1.0, 0.8706)

GREEK = {'μ': r'\mu', 'σ': r'\sigma', 'α': r'\alpha', 'β': r'\beta', 'χ': r'\chi', 'π': r'\pi', 'ρ': r'\rho',
         'λ': r'\lambda', 'θ': r'\theta', 'Σ': r'\Sigma', 'δ': r'\delta', 'Δ': r'\Delta'}
SYM = {'−': '-', '≤': r'\le ', '≥': r'\ge ', '≠': r'\ne ', '±': r'\pm ', '≈': r'\approx ', '⋅': r'\cdot ',
       '×': r'\times ', '∗': r'\ast ', '′': "'", '∑': r'\sum ', '·': r'\cdot ', '→': r'\to ', '%': r'\%', '$': r'\$',
       '#': r'\#', '&': r'\&', '_': r'\_', '{': r'\{', '}': r'\}'}


class Node:
    """A piece of a line: kind 'text' or 'math'. x0,x1 extent, base = baseline y."""
    def __init__(self, kind, x0, x1, base, size, text='', tex='', bold=False, italic=False, y0=None, y1=None, upright=False):
        self.kind, self.x0, self.x1, self.base, self.size = kind, x0, x1, base, size
        self.text, self.tex, self.bold, self.italic = text, tex, bold, italic
        self.y0 = y0 if y0 is not None else base - size
        self.y1 = y1 if y1 is not None else base + size * .25
        self.upright = upright


def esc(t):
    return html.escape(t, quote=False)


def tex_chars(t, upright):
    t = re.sub(r'([A-Za-z])\s*[\u2217*]', lambda m: m.group(1) + chr(3), t)
    if upright:
        t = re.sub(r'[A-Za-z]{2,}', lambda m: '\u0001' + m.group(0) + '\u0002', t)
    out = []
    for c in t:
        if c == '\xa0' or c == ' ':
            out.append(' ')
        elif c in GREEK:
            out.append(GREEK[c] + ' ')
        elif c in SYM:
            out.append(SYM[c])
        else:
            out.append(c)
    s = ''.join(out)
    s = re.sub('\u0001([A-Za-z]+)\u0002', lambda m: '\\text{' + m.group(1) + '}', s)
    s = s.replace(chr(3), '^{*}')
    s = re.sub(r'(?<=[0-9%)\s])\\text\{', r'\\,\\text{', s)
    s = re.sub(r'(\\text\{[A-Za-z]+\})(?=[0-9(\s])', r'\1\\,', s)
    s = re.sub(r'√\s*([0-9][0-9.,]*)', r'\\sqrt{\1}', s)
    return s


class Page:
    def __init__(self, doc, pno):
        self.doc = doc
        self.pno = pno  # 0-based
        self.p = doc[pno]
        self.spans = []
        self.figs = []
        self._load()

    # ---------------- loading ----------------
    def _load(self):
        p = self.p
        raw = p.get_text('rawdict')
        for b in raw['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                for s in l['spans']:
                    chars = s['chars']
                    if not chars:
                        continue
                    x0, y0, x1, y1 = s['bbox']
                    font = s['font']
                    size = s['size']
                    math = font.startswith('Type3')
                    # rebuild text, inserting spaces at gaps
                    txt = ''
                    prev = None
                    for ch in chars:
                        c = ch['c']
                        bb = ch['bbox']
                        if prev is not None and math and c != ' ' and prev['c'] != ' ':
                            gap = bb[0] - prev['bbox'][2]
                            if gap > size * 0.22:
                                txt += ' '
                        txt += c
                        prev = ch
                    base = s['origin'][1]
                    self.spans.append(dict(x0=x0, y0=y0, x1=x1, y1=y1, size=size, font=font, text=txt, math=math,
                                           base=base, bold='Bold' in font, italic='Italic' in font,
                                           fid=(font.split('(')[1].split()[0] if '(' in font else ''), rawchars=chars))
        # drop header/footer
        self.spans = [s for s in self.spans if s['y0'] >= HDR_Y and s['y0'] < FTR_Y and s['text'].strip() not in ('FRQ (ALL)','Scoring Guide','AP STATISTICS')]
        self.drawings = p.get_drawings()

    # ---------------- drawings ----------------
    def classify_drawings(self):
        bars, bullets, tables, score, rest = [], [], [], [], []
        for d in self.drawings:
            r = d['rect']
            fill = d.get('fill')
            col = d.get('color')
            if r.y1 < HDR_Y or r.y0 > FTR_Y:
                continue
            def near(c, ref):
                return c is not None and all(abs(a - b) < 0.02 for a, b in zip(c, ref))
            if near(fill, TABLE_RGB) or near(col, TABLE_RGB):
                tables.append(r)
            elif near(fill, GREEN) or (col is not None and near(col, (0.2275, 0.5686, 0.2471))) or \
                    (col is not None and near(col, (0.851, 0.851, 0.851))):
                score.append(r)
            elif r.height < 1.6 and 3 < r.width < 300 and fill is not None and near(fill, (0, 0, 0)):
                bars.append(r)
            elif r.width < 6 and r.height < 6 and fill is not None and near(fill, (0, 0, 0)) and r.x0 < 100 and \
                    all(i[0] == 'c' for i in d['items']):
                bullets.append(('disc', r))
            elif r.width < 6 and r.height < 6 and r.x0 < 100 and all(i[0] in ('c', 'l') for i in d['items']) and fill is None:
                bullets.append(('ring', r))
            elif r.width < 6 and r.height < 6 and r.x0 < 100 and fill is not None and near(fill, (0, 0, 0)):
                bullets.append(('sq', r))
            else:
                rest.append(d)
        return bars, bullets, tables, score, rest

    # ---------------- main ----------------
    def blocks(self, img_dir=None, img_prefix=''):
        bars, bullets, tables, score, rest = self.classify_drawings()
        spans = list(self.spans)
        out = []

        # --- score boxes: remove spans inside / above them
        score_rects = [r for r in score if r.width > 40]
        score_ys = []
        if score_rects:
            # group by y
            ys = sorted({round(r.y0) for r in score_rects})
            for y in ys:
                rr = [r for r in score_rects if abs(r.y0 - y) < 3]
                y0 = min(r.y0 for r in rr)
                y1 = max(r.y1 for r in rr)
                score_ys.append((y0, y1))
        def in_score(s):
            for y0, y1 in score_ys:
                if y0 - 28 <= s['y0'] and s['y1'] <= y1 + 1 and s['text'].strip() in ('0', '1', '2', '3', ''):
                    return True
            return False
        spans = [s for s in spans if not in_score(s)]
        # check-mark drawings sit just above the score box: they are in `rest`; drop those within 30pt above a score box
        keep_rest = []
        for d in rest:
            r = d['rect']
            if any(y0 - 32 <= r.y0 and r.y1 <= y0 + 1 and r.height < 16 for y0, _ in score_ys):
                continue
            keep_rest.append(d)
        rest = keep_rest
        for y0, y1 in score_ys:
            out.append(dict(t='score', y0=y0, y1=y1))

        # --- tables
        tbls = self._tables(tables, spans)
        used_ids = set()
        for t in tbls:
            out.append(dict(t='table', y0=t['y0'], y1=t['y1'], html=t['html']))
            for i in t['used']:
                used_ids.add(i)
        spans_idx = [(i, s) for i, s in enumerate(spans)]
        spans = [s for i, s in spans_idx if i not in used_ids]

        # --- figures: cluster remaining drawings
        figs = self._figures(rest)
        for f in figs:
            out.append(dict(t='fig', y0=f['y0'], y1=f['y1'], bbox=f['bbox'], x0=f['bbox'][0]))
            spans = [s for s in spans if not self._inside((s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2, f['bbox'])]

        # raster images
        for im in self.p.get_image_info():
            bb = im['bbox']
            if bb[1] < HDR_Y or bb[1] > FTR_Y or (bb[2] - bb[0]) < 30 or bb[3] - bb[1] < 15:
                continue
            if any(abs(bb[1] - f['y0']) < 5 for f in figs):
                continue
            out.append(dict(t='fig', y0=bb[1], y1=bb[3], bbox=[bb[0], bb[1], bb[2], bb[3]], x0=bb[0], raster=True))
            spans = [s for s in spans if not self._inside((s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2, bb)]
        # --- math structure + lines
        lines = self._lines(spans, bars)
        # bullets: map by y
        bl = [(k, r) for k, r in bullets]
        for ln in lines:
            ln['bullet'] = None
            for k, r in bl:
                cy = (r.y0 + r.y1) / 2
                if abs(cy - (ln['base'] - 3.5)) < 5 and r.x1 <= ln['x0'] + 1 and ln['x0'] - r.x1 < 14:
                    ln['bullet'] = (k, r.x0)
                    break
        for ln in lines:
            out.append(dict(t='line', y0=ln['base'] - 9, y1=ln['base'] + 3, **ln))
        out.sort(key=lambda b: (b['y0'], b.get('x0', 0)))
        return out

    @staticmethod
    def _inside(x, y, bb):
        return bb[0] - 1 <= x <= bb[2] + 1 and bb[1] - 1 <= y <= bb[3] + 1

    # ---------------- figures ----------------
    def _figures(self, rest):
        rects = []
        for d in rest:
            r = d['rect']
            fill = d.get('fill')
            if r.width > 520:
                continue
            if fill is not None and all(abs(a - 1.0) < 0.01 for a in fill) and d.get('color') is None:
                continue  # white background boxes
            if fill is not None and abs(fill[0] - 0.2275) < 0.02 and abs(fill[1] - 0.5686) < 0.02:
                continue  # green check marks
            rects.append([r.x0, r.y0, r.x1, r.y1])
        if not rects:
            return []
        def near(a, b, g=14):
            return not (a[2] + g < b[0] or b[2] + g < a[0] or a[3] + g < b[1] or b[3] + g < a[1])
        clusters = [dict(r=list(r), n=1) for r in rects]
        changed = True
        while changed:
            changed = False
            for i in range(len(clusters)):
                for j in range(i + 1, len(clusters)):
                    if near(clusters[i]['r'], clusters[j]['r']):
                        a, b = clusters[i]['r'], clusters[j]['r']
                        clusters[i]['r'] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                        clusters[i]['n'] += clusters[j]['n']
                        del clusters[j]
                        changed = True
                        break
                if changed:
                    break
        figs = []
        for c in clusters:
            r = c['r']
            if c['n'] < 4 or (r[2] - r[0]) < 40 or (r[3] - r[1]) < 25:
                continue
            bb = [r[0] - 5, r[1] - 5, r[2] + 5, r[3] + 5]
            figs.append(dict(bbox=bb, y0=bb[1], y1=bb[3]))
        return figs

    # ---------------- tables ----------------
    def _tables(self, rects, spans):
        if not rects:
            return []
        # cluster table rects into tables by proximity
        clusters = []
        for r in rects:
            placed = False
            for c in clusters:
                cc = fitz.Rect(c['r'].x0 - 3, c['r'].y0 - 3, c['r'].x1 + 3, c['r'].y1 + 3)
                if cc.intersects(r):
                    c['r'] |= r
                    c['rects'].append(r)
                    placed = True
                    break
            if not placed:
                clusters.append(dict(r=fitz.Rect(r), rects=[r]))
        res = []
        for c in clusters:
            xs, ys = set(), set()
            for r in c['rects']:
                if r.width <= 2.2 and r.height > 3:  # vertical line
                    xs.add(round((r.x0 + r.x1) / 2, 0))
                elif r.height <= 2.2 and r.width > 3:  # horizontal line
                    ys.add(round((r.y0 + r.y1) / 2, 0))
            xs = self._dedupe(sorted(xs))
            ys = self._dedupe(sorted(ys))
            if len(xs) < 2 or len(ys) < 2:
                continue
            bb = c['r']
            cells = [[[] for _ in range(len(xs) - 1)] for _ in range(len(ys) - 1)]
            used = []
            for i, s in enumerate(spans):
                cx, cy = (s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2
                if not (bb.x0 - 2 <= cx <= bb.x1 + 2 and bb.y0 - 2 <= cy <= bb.y1 + 2):
                    continue
                ci = max([k for k in range(len(xs) - 1) if xs[k] <= cx] or [0])
                ri = max([k for k in range(len(ys) - 1) if ys[k] <= cy] or [0])
                if ci >= len(xs) - 1 or ri >= len(ys) - 1:
                    continue
                cells[ri][ci].append(s)
                used.append(i)
            rows_html = []
            for ri, row in enumerate(cells):
                tds = []
                for ci, sp in enumerate(row):
                    ls = self._lines(sp, [])
                    inner = '<br>'.join(self.line_html(l) for l in ls)
                    tag = 'th' if ri == 0 else 'td'
                    tds.append(f'<{tag}>{inner}</{tag}>')
                rows_html.append('<tr>' + ''.join(tds) + '</tr>')
            res.append(dict(y0=bb.y0, y1=bb.y1, html='<table>' + ''.join(rows_html) + '</table>', used=used))
        return res

    @staticmethod
    def _dedupe(vals, tol=3):
        out = []
        for v in vals:
            if not out or v - out[-1] > tol:
                out.append(v)
        return out

    # ---------------- math + lines ----------------
    def _lines(self, spans, bars):
        # convert spans -> nodes
        nodes = []
        macrons = []
        for s in spans:
            t = s['text']
            if not t.strip() and not s['math']:
                continue
            if s['math'] and s['size'] > 100:  # macron glyph
                macrons.append(s)
                continue
            if s['math']:
                letters = re.findall(r'[A-Za-z]+', t)
                if any(len(w) >= 3 for w in letters) or (len(letters) and re.search(r'[A-Za-z]{2,} [A-Za-z]{2,}', t)):
                    parts = re.split(r'((?:[A-Za-z\']{3,}|[A-Za-z]{2}(?= [A-Za-z]{2,}))(?: [A-Za-z\']{2,})*[.,)]*)', t)
                    if len([x for x in parts if x.strip()]) > 1 and any(re.search(r'[0-9=+\-−⋅×≤≥<>≈]', x) for x in parts if x.strip() and not re.fullmatch(r'[A-Za-z\' .,)]+', x)):
                        L = max(1, len(t))
                        pos = 0
                        for seg in parts:
                            if not seg:
                                continue
                            sx0 = s['x0'] + (s['x1'] - s['x0']) * pos / L
                            pos += len(seg)
                            sx1 = s['x0'] + (s['x1'] - s['x0']) * pos / L
                            if re.fullmatch(r'[A-Za-z\' .,)]+', seg) and re.search(r'[A-Za-z]{2}', seg):
                                nodes.append(Node('text', sx0, sx1, s['base'], s['size'], text=seg, italic=(s['fid'] == '18'), y0=s['y0'], y1=s['y1']))
                            elif seg.strip():
                                nodes.append(Node('math', sx0, sx1, s['base'], s['size'], text=seg, tex=tex_chars(seg, s['fid'] == '17'), upright=(s['fid'] == '17'), y0=s['y0'], y1=s['y1']))
                        continue
                    tt = t
                    for run in re.findall(r'[A-Za-z]{12,}', t):
                        tt = tt.replace(run, ' '.join(wordninja.split(run)))
                    nodes.append(Node('text', s['x0'], s['x1'], s['base'], s['size'], text=tt, italic=(s['fid'] == '18'), y0=s['y0'], y1=s['y1']))
                else:
                    nodes.append(Node('math', s['x0'], s['x1'], s['base'], s['size'], text=t,
                                      tex=tex_chars(t, s['fid'] == '17'), upright=(s['fid'] == '17'), y0=s['y0'], y1=s['y1']))
            else:
                nodes.append(Node('text', s['x0'], s['x1'], s['base'], s['size'], text=t, bold=s['bold'], italic=s['italic'], y0=s['y0'], y1=s['y1']))
        # hats: a lone 'ˆ' node placed before its letter
        nodes = self._attach_hats(nodes)
        nodes = self._attach_macrons(nodes, macrons)
        # radicals & fractions (inner first)
        nodes = self._reduce_bars(nodes, bars)
        # scripts
        nodes = self._attach_scripts(nodes)
        # group into lines
        base = [n for n in nodes]
        base.sort(key=lambda n: n.base)
        lines = []
        for n in base:
            for ln in lines:
                if abs(ln['base'] - n.base) <= 3.6:
                    ln['nodes'].append(n)
                    ln['base'] = (ln['base'] * (len(ln['nodes']) - 1) + n.base) / len(ln['nodes'])
                    break
            else:
                lines.append(dict(base=n.base, nodes=[n]))
        res = []
        for ln in sorted(lines, key=lambda l: l['base']):
            ln['nodes'].sort(key=lambda n: n.x0)
            ln['x0'] = min(n.x0 for n in ln['nodes'])
            ln['x1'] = max(n.x1 for n in ln['nodes'])
            res.append(ln)
        return res

    def _attach_hats(self, nodes):
        out = []
        i = 0
        nodes = sorted(nodes, key=lambda n: (round(n.base), n.x0))
        hats = [n for n in nodes if n.kind == 'math' and n.text.strip() in ('ˆ', '^') ]
        rest = [n for n in nodes if n not in hats]
        for h in hats:
            # the letter that the hat sits on: nearest math letter whose x-range contains hat centre, same-ish baseline
            hc = (h.x0 + h.x1) / 2
            best = None
            for n in rest:
                if n.kind == 'math' and re.fullmatch(r'\s*[A-Za-z]\s*', n.text) and abs(n.base - h.base) < 6 and n.x0 - 3 <= hc <= n.x1 + 3:
                    best = n
                    break
            if best is None:
                for n in rest:
                    if n.kind == 'math' and re.fullmatch(r'\s*[A-Za-z]\s*', n.text) and abs(n.base - h.base) < 6 and abs(n.x0 - h.x1) < 4:
                        best = n
                        break
            if best is not None:
                best.tex = r'\hat{' + best.tex.strip() + '}'
                best.hatted = True
            else:
                rest.append(h)
        return rest

    def _attach_macrons(self, nodes, macrons):
        if not macrons:
            return nodes
        # macron has unreliable x; match by y (baseline origin) to math letter nodes without hat, left-to-right by order
        ms = sorted(macrons, key=lambda m: m['rawchars'][0]['origin'][0] if 'origin' in m['rawchars'][0] else m['x0'])
        used = set()
        for m in ms:
            cy = m['base']
            cand = [n for n in nodes if n.kind == 'math' and re.fullmatch(r'\s*[A-Za-z]\s*', n.text) and abs(n.base - cy) < 14 and id(n) not in used and not getattr(n, 'hatted', False)]
            cand.sort(key=lambda n: n.x0)
            if cand:
                # prefer x / d / y letters (sample means) first
                pref = [n for n in cand if n.text.strip() in 'xydz'] or cand
                n = pref[0]
                n.tex = r'\bar{' + n.tex.strip() + '}'
                used.add(id(n))
        return nodes

    def _reduce_bars(self, nodes, bars):
        if not bars:
            return nodes
        bs = sorted([b for b in bars], key=lambda r: (round(r.width), -r.y0))
        for b in bs:
            bx0, bx1, by = b.x0, b.x1, (b.y0 + b.y1) / 2
            rad = [n for n in nodes if n.kind == 'math' and '√' in n.text and abs(n.x1 - bx0) < 7 and abs(n.y0 - by) < 2.8]
            if rad:
                r0 = rad[0]
                inner = [n for n in nodes if n is not r0 and bx0 - 1 <= (n.x0 + n.x1) / 2 <= bx1 + 1 and by + 1.5 <= n.base <= by + 30 and n.kind in ('math', 'frac')]
                if not inner:
                    continue
                inner.sort(key=lambda n: n.x0)
                tex = self._join_math(inner)
                for n in inner:
                    nodes.remove(n)
                nodes.remove(r0)
                nodes.append(Node('math', r0.x0, bx1, sorted(n.base for n in inner)[len(inner) // 2], 11.5, tex=r'\sqrt{' + tex + '}', y0=by - 1, y1=max(n.y1 for n in inner)))
                continue
            above = [n for n in nodes if n.kind in ('math', 'frac') and bx0 - 2 <= (n.x0 + n.x1) / 2 <= bx1 + 2 and by - 14 <= n.base < by + 0.5]
            below = [n for n in nodes if n.kind in ('math', 'frac') and bx0 - 2 <= (n.x0 + n.x1) / 2 <= bx1 + 2 and by + 0.5 <= n.base <= by + 27]
            if above and below:
                above.sort(key=lambda n: n.x0)
                below.sort(key=lambda n: n.x0)
                num = self._join_math(above)
                den = self._join_math(below)
                for n in above + below:
                    nodes.remove(n)
                nodes.append(Node('math', min(bx0, *(n.x0 for n in above + below)), bx1, by + 3.3, 11.5, tex=r'\frac{' + num + '}{' + den + '}', y0=by - 10, y1=by + 10))
        return nodes

    def _join_math(self, ns):
        ns = sorted(ns, key=lambda n: (n.x0))
        s = ''
        # attach scripts inside
        ns = self._attach_scripts(list(ns))
        ns.sort(key=lambda n: n.x0)
        for n in ns:
            s += n.tex if n.kind == 'math' else n.text
        return s.strip()

    def _attach_scripts(self, nodes):
        math = [n for n in nodes if n.kind == 'math']
        others = [n for n in nodes if n.kind != 'math']
        math.sort(key=lambda n: n.x0)
        out = []
        for n in math:
            if out and len(n.text.strip()) <= 12 and n.size < 11:
                base = None
                for b in reversed(out):
                    if abs(b.x1 - n.x0) < 3.5 and abs(b.base - n.base) < 8:
                        base = b
                        break
                if base is not None:
                    dy = n.base - base.base
                    small = n.size <= 8.6 and base.size > 8.6
                    same = abs(n.size - base.size) < 0.6 and n.size < 8.6 and 1.4 < abs(dy) < 6 and len(n.text.strip()) <= 3
                    if small or same:
                        kind = '_' if dy > 1.2 else '^'
                        inner = n.tex.strip().replace(' ', '')
                        base.tex = base.tex.rstrip() + kind + '{' + inner + '}'
                        base.x1 = max(base.x1, n.x1)
                        base.script_x0 = n.x0
                        continue
            # second script stacked on the same base (e.g. s_1^2)
            if out and len(n.text.strip()) <= 12 and n.size < 11:
                for b in reversed(out):
                    sx = getattr(b, 'script_x0', None)
                    if sx is not None and abs(n.x0 - sx) < 2.5 and abs(b.base - n.base) < 9:
                        dy = n.base - b.base
                        kind = '_' if dy > 1.2 else '^'
                        b.tex = b.tex + kind + '{' + n.tex.strip().replace(' ', '') + '}'
                        n = None
                        break
                if n is None:
                    continue
            out.append(n)
        return others + out

    # ---------------- line to html ----------------
    def line_html(self, ln):
        parts = []
        nodes = ln['nodes']
        for i, n in enumerate(nodes):
            gap = 0 if i == 0 else n.x0 - nodes[i - 1].x1
            if n.kind == 'text':
                t = n.text.replace('\xa0', ' ')
                if i > 0 and nodes[i - 1].kind == 'math' and t[:1].isalpha():
                    t = ' ' + t
                s = esc(t)
                if n.bold and t.strip():
                    s = '<b>' + s + '</b>'
                elif n.italic and t.strip():
                    s = '<i>' + s + '</i>'
                parts.append(('t', s, gap, t))
            else:
                parts.append(('m', n.tex, gap, n.text))
        # merge math runs
        out = ''
        i = 0
        while i < len(parts):
            k, s, gap, raw = parts[i]
            if k == 't':
                if out and gap > 1.6 and not out.endswith(' ') and not raw.startswith(' '):
                    out += ' '
                out += s
                i += 1
            else:
                run = s
                j = i + 1
                while j < len(parts) and parts[j][0] == 'm':
                    # spaces between math spans: use small space if gap big
                    run += parts[j][1]
                    j += 1
                lead = ''
                if out and (gap > 1.6 or (i > 0 and parts[i - 1][0] == 't' and parts[i - 1][3][-1:].isalnum())) and not out.endswith(' '):
                    lead = ' '
                run = re.sub(r'\s+', ' ', run).strip()
                run = re.sub(r'(?<![A-Za-z{\\])x_\{([12])\}', r'\\bar{x}_{\1}', run)
                out += lead + (f'\\({run}\\)' if run else '')
                i = j
        return re.sub(r'  +', ' ', out)
