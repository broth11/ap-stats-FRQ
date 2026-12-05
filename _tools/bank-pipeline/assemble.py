"""Assemble per-question JSON from the extractor's blocks."""
import sys, re, json, os, html
sys.path.insert(0, os.path.dirname(__file__))
import pymupdf as fitz
from extract import Page

STARTS = [1, 10, 18, 28, 38, 47, 56, 64, 74, 79, 85, 93, 101, 108, 117, 125, 135, 144, 153, 160, 171, 180, 187, 192, 197, 202,
          213, 219, 226, 230]
ENDS = {1: 9, 10: 17, 18: 27, 28: 37, 38: 46, 47: 55, 56: 63, 64: 73, 74: 78, 79: 84, 85: 92, 93: 100, 101: 107, 108: 116,
        117: 124, 125: 134, 135: 143, 144: 152, 153: 159, 160: 170, 171: 179, 180: 186, 187: 191, 192: 196, 197: 201,
        202: 207, 213: 218, 219: 225, 226: 229, 230: 234}
FORMAT2 = {74, 79, 197, 202, 213}

BOILER = [
    r'^To earn this point, responses must demonstrate the following:?$',
    r'^Except where otherwise noted, each point of these scoring guidelines is earned independently\.?$',
    r'^The scoring criteria identify the specific components of the model solution that are used to determine the score\.?$',
]
POINT_RE = re.compile(r'^Part ([A-F])(?: \(([ivx]+)\))?(?: -)? Point (\d+)$')
PART_RE = re.compile(r'^Part ([A-F])$')
ITEM_RE = re.compile(r'^(\d+)\.\s*(Respond to parts.*)?$')


def plain(h):
    t = re.sub(r'<[^>]+>', '', h)
    t = re.sub(r'\\\(.*?\\\)', 'M', t)
    return html.unescape(t).strip()


def style(ln):
    ts = [n for n in ln['nodes'] if n.kind == 'text' and n.text.strip()]
    if not ts:
        return ''
    if all(n.bold for n in ts) and not any(n.kind == 'math' for n in ln['nodes']):
        return 'b'
    if all(n.italic for n in ts):
        return 'i'
    return ''


class Assembler:
    def __init__(self, doc, figdir, figprefix='fig'):
        self.doc = doc
        self.figdir = figdir
        os.makedirs(figdir, exist_ok=True)
        self.figprefix = figprefix
        self.figcount = 0

    def crop(self, pn, bbox, raster=False):
        self.figcount += 1
        name = f'{self.figprefix}-p{pn}-{self.figcount}.png'
        page = self.doc[pn - 1]
        clip = fitz.Rect(*bbox) & page.rect
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=clip, alpha=False)
        pix.save(os.path.join(self.figdir, name))
        return name

    # ---- convert raw page blocks into flow items
    def flow(self, pages):
        items = []
        for pn in pages:
            pg = Page(self.doc, pn - 1)
            for b in pg.blocks():
                b['page'] = pn
                b['pg'] = pg
                items.append(b)
        return items

    def to_blocks(self, items):
        """items -> list of content blocks: dict(t=p|li|table|fig|label|heading, html=...)"""
        out = []
        cur = None
        last_y = None
        last_page = None
        def flush():
            nonlocal cur
            if cur is not None:
                out.append(cur)
            cur = None
        for it in items:
            t = it['t']
            if t == 'score':
                flush()
                out.append(dict(t='score'))
                continue
            if t == 'table':
                flush()
                out.append(dict(t='table', html=it['html'], page=it['page']))
                last_y = None
                continue
            if t == 'fig':
                flush()
                name = self.crop(it['page'], it['bbox'], it.get('raster'))
                out.append(dict(t='fig', src=name, page=it['page']))
                last_y = None
                continue
            ln = it
            pg = it['pg']
            h = pg.line_html(ln)
            if not h.strip():
                continue
            pl = plain(h)
            st = style(ln)
            bullet = ln.get('bullet')
            x0 = ln['x0']
            gap = None if last_y is None or last_page != it['page'] else ln['base'] - last_y
            last_y = ln['base']
            last_page = it['page']
            # headings / labels
            if any(re.match(b, pl) for b in BOILER):
                flush()
                last_y = None
                continue
            is_label = (st in ('b', 'i') and x0 < 45 and len(pl) < 70 and not bullet) or bool(re.match(r'^(Responses|Examples) that (do not )?earn this point:?$|^Sample Solution:?$|^Notes?:?$|^Additional Notes:?$', pl))
            is_head = POINT_RE.match(pl) or PART_RE.match(pl) or ITEM_RE.match(pl) or re.match(r'^\d+\. Respond to parts', pl)
            if bullet or is_label or is_head:
                flush()
            if is_head or is_label:
                out.append(dict(t='label', html=h, plain=pl, style=st, x0=x0, page=it['page']))
                continue
            ext = (min(n.y0 for n in ln['nodes']), max(n.y1 for n in ln['nodes']))
            if bullet:
                lvl = 1 if bullet[1] < 70 else 2
                cur = dict(t='li', html=h, lvl=lvl, x0=x0, page=it['page'], y0=ext[0], y1=ext[1])
                continue
            # continuation or new paragraph
            tall = ('frac' in h or 'frac' in cur['html'] or 'sqrt' in h or 'sqrt' in cur['html']) if cur is not None else False
            if cur is not None and cur['t'] in ('li', 'p') and gap is not None and gap < (36 if tall else 19) and abs(x0 - cur['x0']) < 3:
                cur['html'] += ' ' + h
                cur['y1'] = max(cur['y1'], ext[1])
                continue
            # paragraph continued across a page break?
            if cur is not None and cur['t'] in ('li', 'p') and cur.get('page') != it['page'] and abs(x0 - cur['x0']) < 3 \
                    and ln['base'] < 130 and not re.search(r'[.?!:)\u201d"]$', plain(cur['html'])):
                cur['html'] += ' ' + h
                cur['merged_break'] = True
                continue
            flush()
            cur = dict(t='p', html=h, x0=x0, page=it['page'], y0=ext[0], y1=ext[1])
        flush()
        return out

    @staticmethod
    def merge_wraps(blocks):
        out = []
        for b in blocks:
            if out and b['t'] == 'p' and out[-1]['t'] == 'p':
                prev = plain(out[-1]['html'])
                cur = plain(b['html'])
                if prev and not re.search(r'[.?!:\u201d"]$', prev) and re.match(r'^[a-z(]', cur) and len(prev) > 40:
                    out[-1]['html'] += ' ' + b['html']
                    continue
            out.append(b)
        return out

    # ---- question assembly
    def question(self, start):
        end = ENDS[start]
        pages = list(range(start, end + 1))
        items = self.flow(pages)
        blocks = self.to_blocks(items)
        fmt2 = start in FORMAT2
        stem, parts_order, parts = [], [], {}
        mode = 'stem'
        cur_part = None
        cur_point = None
        for b in blocks:
            if b['t'] == 'score':
                continue
            if b['t'] == 'label':
                pl = b['plain']
                m = POINT_RE.match(pl)
                if m:
                    L, sub, n = m.group(1), m.group(2), int(m.group(3))
                    part = parts.setdefault(L, dict(label=L, prompt=[], points=[]))
                    cur_part = part
                    cur_point = dict(n=n, sub=sub or '', blocks=[])
                    part['points'].append(cur_point)
                    mode = 'point'
                    continue
                m = PART_RE.match(pl)
                if m and not fmt2:
                    L = m.group(1)
                    part = parts.setdefault(L, dict(label=L, prompt=[], points=[]))
                    cur_part = part
                    mode = 'prompt'
                    continue
                if ITEM_RE.match(pl) or re.match(r'^\d+\. Respond to parts', pl):
                    # item header: ends stem (format 1); format 2 just carries a question number
                    if mode == 'stem' and not fmt2:
                        mode = 'between'
                    continue
            target = None
            if mode == 'stem':
                target = stem
            elif mode == 'between':
                continue
            elif mode == 'prompt':
                target = cur_part['prompt']
            elif mode == 'point':
                target = cur_point['blocks']
            if target is not None:
                target.append(b)
        stem = self.merge_wraps(stem)
        for L in parts:
            parts[L]['prompt'] = self.merge_wraps(parts[L]['prompt'])
            for pt in parts[L]['points']:
                pt['blocks'] = self.merge_wraps(pt['blocks'])
        order = sorted(parts)
        q = dict(start=start, end=end, stem=stem, parts=[parts[k] for k in order], fmt=2 if fmt2 else 1)
        return q


if __name__ == '__main__':
    doc = fitz.open(sys.argv[1])
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    allq = []
    for i, s in enumerate(STARTS, 1):
        a = Assembler(doc, os.path.join(out, 'figs'), f'q{i:02d}')
        q = a.question(s)
        q['id'] = f'q{i:02d}'
        for blk in q['stem']:
            blk.pop('pg', None)
        allq.append(q)
    json.dump(allq, open(os.path.join(out, 'questions_raw.json'), 'w'), indent=1, default=lambda o: None)
    print('questions', len(allq))
