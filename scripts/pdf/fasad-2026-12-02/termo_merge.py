#!/usr/bin/env python3
# Termopanel merge for SPS facade PDF catalogs (2026-12-06).
#   usage: termo_merge.py <qolip|mahsulot> in.pdf out.pdf donor.pdf
# Merges the same design in several sizes (30x60 / 25x50 / 20x40) into ONE page per design:
#   title band «30×60 · 25×50 · TP-001 · TP-007», one spec row per size (largest first), sketch with nested to-scale
#   rectangles + dimensions. Deletes the extra pages, renumbers everything after them (printed page numbers, TOC,
#   section dividers (mahsulot), headline counts). Pages are found by CONTENT (TP-xxx codes), not by index.
# Works like fasad-2026-12-02/fix.py: Chromium Type3 glyph runs, glyphs from the page's own fonts + donor.pdf (Inter).
import sys, os, re, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pikepdf
from pikepdf import Name, Operator, ContentStreamInstruction as CSI
import ptxt, glyphs

# ----------------------------------------------------------------------------------------------- config
# design name (as printed) -> codes, largest size first. The FIRST code is the base page (its images/QR are kept).
DESIGNS = [('КИРПИЧ', ['TP-001', 'TP-007']),
           ('БИЛАЙН', ['TP-003', 'TP-010']),
           ('ГЛАДКИЙ', ['TP-002', 'TP-005', 'TP-011']),      # TP-005/TP-011 are printed as «ПРЯМАЯ»
           ('КУБА', ['TP-004']),
           ('КРУГЛАЯ', ['TP-006']),
           ('3D', ['TP-008']),
           ('БРИЛЛИАНТ', ['TP-009']),
           ('ЛАБИРИНТ', ['TP-012'])]
# designs that exist in 30x60 as well but have no separate catalog page/code: a 30x60 row is ADDED (values of TP-001's
# 30x60 row = ASSUMPTION: depth 30 mm, 5,5 pcs/m²). КУБА (30x60 only) is left untouched.
ADD_30X60 = ['TP-006', 'TP-008', 'TP-009', 'TP-012']
KIND_CFG = {   # spec metrics per catalog: label offset, label->value, row pitch, tail (last value -> next rule)
    'qolip':    dict(npages=72,  LB=13.0, V=16.5, P=15.0, T=11.0),
    'mahsulot': dict(npages=108, LB=12.5, V=15.5, P=14.0, T=10.0)}
DARK = (0.1098, 0.1059, 0.102)
RED = (0.8431, 0.149, 0.1804)
GREY2 = (0.30, 0.28, 0.27)       # inner dimensions
GREY = (0.4353, 0.4157, 0.3882)  # notes (as in the original)
SK_X0, SK_TOP = 46.0, 628.0      # sketch box left edge / top of the outer rectangle (px, absolute)
SK_W, SK_H = 100.0, 50.0         # outer 600x300 mm -> 100x50 px (0.1667 px/mm), all sizes to the same scale
LV = 16.0                        # dimension level pitch
UNIT = 3.125

log = []
def L(s): log.append(s); print(s)

# ----------------------------------------------------------------------------------------------- helpers
def Op(name, *a): return CSI(list(a), Operator(name))
def num(x): return float(x)
def fmt_size(sz):                 # '30×60' -> (300, 600) mm (h, w)
    a, b = re.split('×', sz); return int(a) * 10, int(b) * 10
def plural(n, one, few, many):
    n10, n100 = n % 10, n % 100
    if n10 == 1 and n100 != 11: return one
    if 2 <= n10 <= 4 and not 12 <= n100 <= 14: return few
    return many

def top_groups(ops):
    gs = []; depth = 0; st = None
    for i, o in enumerate(ops):
        s = str(o.operator)
        if s == 'q':
            if depth == 0: st = i
            depth += 1
        elif s == 'Q':
            depth -= 1
            if depth == 0: gs.append((st, i))
    return gs

def tracking(ops, blk, res):
    """median (Td dx - natural glyph width) of a glyph block"""
    items = glyphs.glyph_items(ops, blk['i0'], blk['i1'], res); fonts = res['/Font']; r = []
    for k in range(len(items) - 1):
        nx = items[k + 1]
        if nx['td'] is None: continue
        r.append(float(ops[nx['td']].operands[0]) - glyphs.width(fonts[items[k]['fk']], items[k]['code'], items[k]['fs']))
    r.sort(); return r[len(r) // 2] if r else 0.0

def right_edge(ops, b, res):
    items = glyphs.glyph_items(list(ops), b['i0'], b['i1'], res)
    x = b['tm'][4]
    for g in items[1:]: x += float(ops[g['td']].operands[0])
    last = items[-1]
    return x + glyphs.width(res['/Font'][last['fk']], last['code'], last['fs'])

def block_base(ops, b, res):
    items = glyphs.glyph_items(ops, b['i0'], b['i1'], res)
    return glyphs.basename(res['/Font'][items[0]['fk']]), items[0]['fk']

def tm_index(ops, b):
    for i in range(b['i0'], b['i1'] + 1):
        if str(ops[i].operator) == 'Tm': return i
    raise KeyError('no Tm')

def set_tm(ops, b, x=None, y=None, dx=0.0, dy=0.0):
    i = tm_index(ops, b); o = list(ops[i].operands)
    o[4] = (num(o[4]) + dx) if x is None else x
    o[5] = (num(o[5]) + dy) if y is None else y
    ops[i] = CSI(o, ops[i].operator)

class Builder:
    """one-pass rebuild of a content stream from index based edits (no index shifting while collecting)"""
    def __init__(self, ops): self.ops = list(ops); self.rng = {}; self.dele = set(); self.after = {}
    def replace(self, i0, i1, new): self.rng[i0] = (i1, list(new))
    def delete(self, i0, i1):
        for i in range(i0, i1 + 1): self.dele.add(i)
    def insert_after(self, i, new): self.after.setdefault(i, []).extend(new)
    def build(self):
        out = []; i = 0; n = len(self.ops)
        while i < n:
            if i in self.rng:
                i1, new = self.rng[i]; out += new
                for j in range(i, i1 + 1):
                    if j in self.after: out += self.after[j]
                i = i1 + 1; continue
            if i not in self.dele: out.append(self.ops[i])
            if i in self.after: out += self.after[i]
            i += 1
        return out

class Ctx:
    def __init__(self, pdf, lib): self.pdf = pdf; self.lib = lib

    # ---- text runs -------------------------------------------------------------------------------------------
    def advances(self, res, base, fs, text, tr, prefer=None):
        out = []
        for ch in text:
            f, code = self.lib.find(base, ch, prefer)
            if f is None: raise KeyError(f'glyph {ch!r} missing in {base}')
            out.append((f, code, glyphs.width(f, code, fs) + tr))
        return out
    def text_width(self, res, base, fs, text, tr):
        a = self.advances(res, base, fs, text, tr); return sum(x[2] for x in a) - tr
    def run(self, res, base, fs, text, x, y, tr=0.0):
        """BT..ET ops, glyph by glyph like Chromium's output"""
        ops = [Op('BT')]; cur = None; first = True; prev = 0.0
        for f, code, adv in self.advances(res, base, fs, text, tr):
            key = glyphs.res_font_key(res, f)
            if str(key) != cur: ops.append(Op('Tf', key, fs)); cur = str(key)
            if first: ops.append(Op('Tm', 1, 0, 0, -1, x, y)); first = False
            else: ops.append(Op('Td', round(prev, 4), 0))
            ops.append(Op('Tj', pikepdf.String(code))); prev = adv
        ops.append(Op('ET')); return ops
    def retext_ops(self, res, ops_slice, old, new):
        """replace the text of one BT..ET block (list of ops) keeping font/tracking/colour state"""
        tmp = list(ops_slice); b = {'i0': 0, 'i1': len(tmp) - 1}
        return glyphs.replace_in_block(tmp, b, res, self.lib, old, new)

    # ---- retext blocks inside a container (page or form), right/left aligned ----------------------------------
    def retext_blocks(self, obj, res, jobs):
        """jobs: list of (predicate(block)->new_text or None, align). Applies to every matching block, descending."""
        bl, ops = ptxt.blocks(obj, res); ops = list(ops); todo = []
        for b in bl:
            for pred, align in jobs:
                nt = pred(b)
                if nt is not None and nt != b['text']: todo.append((b, nt, align)); break
        shifts = {}
        for b, nt, align in sorted(todo, key=lambda t: -t[0]['i0']):
            ops, d = self._retext_one(ops, b, res, nt, align); shifts[b['i0']] = d
        if todo: glyphs.write_ops(self.pdf, obj, ops)
        return len(todo), shifts
    def _retext_one(self, ops, b, res, new, align):
        e0 = right_edge(ops, b, res)
        out = glyphs.replace_in_block(list(ops), b, res, self.lib, b['text'], new)
        i1n = b['i1'] + len(out) - len(ops)
        b2 = dict(b); b2['i1'] = i1n
        e1 = right_edge(out, b2, res)
        if align == 'right': set_tm(out, b2, dx=e0 - e1)
        return out, e1 - e0

# ----------------------------------------------------------------------------------------------- scan pages
RX_SUB = re.compile(r'^(\d+×\d+) · (TP-\d{3})$')
def scan(pdf):
    info = {}
    for pn, pg in enumerate(pdf.pages, 1):
        bl, ops = ptxt.blocks(pg, pg.Resources)
        sub = [b for b in bl if abs(b['fs'] - 9.24) < 0.3 and RX_SUB.match(b['text'].strip())]
        if not sub: continue
        m = RX_SUB.match(sub[0]['text'].strip())
        title = max(bl[:3], key=lambda b: b['fs'])
        info[m.group(2)] = dict(pn=pn, size=m.group(1), code=m.group(2), title=title['text'].strip(), sub=sub[0])
    return info

def read_row(pg):
    """first spec row values of a model page: (size text, depth text, per-m2 text)"""
    res = pg.Resources; bl, ops = ptxt.blocks(pg, res)
    lab = next(b for b in bl if b['text'].strip() == 'РАЗМЕР, ММ')
    vals = sorted([b for b in bl if abs(b['tm'][5] - lab['tm'][5]) < 30 and b['tm'][5] > lab['tm'][5] + 5 and b['tm'][4] > 215 and b['tm'][4] < 450], key=lambda b: b['tm'][4])
    return [v['text'] for v in vals[:3]]

# ----------------------------------------------------------------------------------------------- model page rewrite
def edit_model_page(cx, pdf, pg, cfg, rows):
    """rows: [(size label '30×60', size text '300600', depth text, per-m2 text)] largest first"""
    res = pg.Resources
    bl, ops = ptxt.blocks(pg, res); ops = list(ops)
    E = Builder(ops)
    # --- sketch group: top-level group that clips the 450x450 sketch box
    groups = top_groups(ops)
    sk = None
    for s, e in groups:
        for i in range(s, min(e, s + 8)):
            if str(ops[i].operator) == 're' and abs(num(ops[i].operands[2]) - 450) < 1 and abs(num(ops[i].operands[3]) - 450) < 1:
                sk = (s, e)
    assert sk, 'sketch group not found'
    dim_blocks = [b for b in bl if sk[0] <= b['i0'] <= sk[1]]
    dim_b = max(dim_blocks, key=lambda b: b['fs'])                    # '600' red, SemiBold 12.29
    note_b = min(dim_blocks, key=lambda b: b['fs'])                   # 'h 30'
    dim_base, _ = block_base(ops, dim_b, res); note_base, _ = block_base(ops, note_b, res)
    dim_tr = tracking(ops, dim_b, res); note_tr = tracking(ops, note_b, res)
    dim_fs, note_fs = dim_b['fs'], note_b['fs']
    # --- spec: hairlines + blocks
    rules = [i for i, o in enumerate(ops) if str(o.operator) == 're' and abs(num(o.operands[0]) - 222) < 0.6 and abs(num(o.operands[3]) - 1) < 0.01
             and i + 1 < len(ops) and str(ops[i + 1].operator) == 'f']
    assert len(rules) in (3, 4), len(rules)
    ry = [num(ops[i].operands[1]) for i in rules]
    spec = [b for b in bl if 215 < b['tm'][4] < 450 and b['tm'][5] > ry[0] and b['i0'] > sk[1] and b['fs'] > 6 and not b['text'].startswith('SPSPLAST')]
    seg = lambda y: max(k for k in range(len(ry)) if y > ry[k])
    segs = {}
    for b in spec: segs.setdefault(seg(b['tm'][5]), []).append(b)
    assert sorted(segs) == list(range(len(ry))), {k: [x['text'] for x in v] for k, v in segs.items()}
    s0 = sorted(segs[0], key=lambda b: (round(b['tm'][5]), b['tm'][4]))
    assert len(s0) == 6, [b['text'] for b in s0]
    labels0, vals0 = s0[:3], s0[3:]
    n = len(rows)
    LB, V, P, T = cfg['LB'], cfg['V'], cfg['P'], cfg['T']
    y_new = [ry[0]]                 # new rule y's
    lab_y = ry[0] + LB; row_y = [lab_y + V + i * P for i in range(n)]
    y_new.append(row_y[-1] + T)
    others = []                     # (label block, value block, new label y, new value y)
    for k in range(1, len(ry)):
        pair = sorted(segs[k], key=lambda b: b['tm'][5]); assert len(pair) == 2, [b['text'] for b in pair]
        ly = y_new[k] + LB; vy = ly + V
        others.append((pair[0], pair[1], ly, vy)); y_new.append(vy + T)
    for i, ri in enumerate(rules): ops_i = ops[ri]; o = list(ops_i.operands); o[1] = y_new[i]; E.ops[ri] = CSI(o, ops_i.operator)
    for b in labels0: set_tm(E.ops, b, y=lab_y)
    for b, vb, ly, vy in others:
        set_tm(E.ops, b, y=ly); set_tm(E.ops, vb, y=vy)
    # rows: clone the three value blocks n times with new text
    for col, vb in enumerate(vals0):
        new_ops = []
        for r_i, r in enumerate(rows):
            txt = [r[1], r[2], r[3]][col]
            seg_ops = ops[vb['i0']:vb['i1'] + 1]
            cl = cx.retext_ops(res, seg_ops, vb['text'], txt)
            tmp = list(cl); b2 = {'i0': 0, 'i1': len(tmp) - 1}
            bb = [k for k in range(len(tmp)) if str(tmp[k].operator) == 'Tm'][0]
            o = list(tmp[bb].operands); o[5] = row_y[r_i]; tmp[bb] = CSI(o, tmp[bb].operator)
            new_ops += tmp
        E.replace(vb['i0'], vb['i1'], new_ops)
    # --- sketch (replaces the old group)
    E.replace(sk[0], sk[1], sketch_ops(cx, res, rows, dim_base, dim_fs, dim_tr, note_base, note_fs, note_tr))
    return E.build()

def sketch_ops(cx, res, rows, dim_base, dim_fs, dim_tr, note_base, note_fs, note_tr):
    n = len(rows); S = SK_W / 600.0
    X0 = SK_X0 + LV * n + 7.0; Ybot = SK_TOP + SK_H
    ops = [Op('q'), Op('cm', UNIT, 0, 0, UNIT, 0, 0), Op('J', 0), Op('j', 0)]
    def col(c, stroke=True, fill=True):
        r = []
        if stroke: r.append(Op('RG', *c))
        if fill: r.append(Op('rg', *c))
        return r
    dims = []
    for i, r in enumerate(rows):
        h, w = fmt_size(r[0]); k = n - 1 - i
        dims.append(dict(h=h * S, w=w * S, hmm=h, wmm=w, k=k, red=(i == 0)))
    # rectangles: inner first, outer last (outer on top)
    for d in reversed(dims):
        c = DARK if d['red'] else GREY2
        ops += col(c) + [Op('w', 1.5 if d['red'] else 0.9), Op('re', X0, Ybot - d['h'], d['w'], d['h']), Op('S')]
    for d in dims:
        c = RED if d['red'] else GREY2; k = d['k']
        ops += col(c)
        # width: dimension line below, extension line from the right edge
        ly = Ybot + 7.0 + LV * k; xr = X0 + d['w']
        ops += [Op('w', 0.55), Op('m', xr, Ybot + 1.5), Op('l', xr, ly + 3.5), Op('S')]
        ops += [Op('w', 0.9), Op('m', X0, ly), Op('l', xr, ly), Op('S')]
        ops += [Op('m', X0, ly - 3.5), Op('l', X0, ly + 3.5), Op('S'), Op('m', xr, ly - 3.5), Op('l', xr, ly + 3.5), Op('S')]
        # height: dimension line left, extension line from the top edge
        lx = X0 - 7.0 - LV * k; yt = Ybot - d['h']
        ops += [Op('w', 0.55), Op('m', X0 - 1.5, yt), Op('l', lx - 3.5, yt), Op('S')]
        ops += [Op('w', 0.9), Op('m', lx, Ybot), Op('l', lx, yt), Op('S')]
        ops += [Op('m', lx - 3.5, Ybot), Op('l', lx + 3.5, Ybot), Op('S'), Op('m', lx - 3.5, yt), Op('l', lx + 3.5, yt), Op('S')]
        # texts
        fs = dim_fs if d['red'] else dim_fs - 1.0
        wt = str(d['wmm']); ht = str(d['hmm'])
        tw = cx.text_width(res, dim_base, fs, wt, dim_tr)
        ops += col(c) + cx.run(res, dim_base, fs, wt, X0 + d['w'] / 2 - tw / 2, ly + 11.8, dim_tr)
        th = cx.text_width(res, dim_base, fs, ht, dim_tr)
        ycen = Ybot - d['h'] / 2
        ops += [Op('q'), Op('cm', 0, -1, 1, 0, lx - 5.0, ycen + th / 2)]
        ops += cx.run(res, dim_base, fs, ht, 0.0, 0.0, dim_tr)
        ops += [Op('Q')]
    depths = []
    for r in rows:
        m = re.match(r'(\d+)', r[2]); depths.append(m.group(1))
    note = 'h ' + ' / '.join(depths)
    ops += col(GREY) + cx.run(res, note_base, note_fs, note, 46.0, 756.2, note_tr)
    ops.append(Op('Q'))
    return ops

# ----------------------------------------------------------------------------------------------- main
def main(kind, src, dst, donor_path):
    cfg = KIND_CFG[kind]
    pdf = pikepdf.open(src); donor = pikepdf.open(donor_path)
    assert len(pdf.pages) == cfg['npages'], len(pdf.pages)
    lib = glyphs.Lib(pdf, [glyphs.Lib(donor)])
    cx = Ctx(pdf, lib)
    info = scan(pdf)
    allcodes = [c for _, cs in DESIGNS for c in cs]
    miss = [c for c in allcodes if c not in info]
    assert not miss, f'pages not found for {miss}'
    # sizes -> rows
    rowdata = {}
    for c in allcodes:
        pg = pdf.pages[info[c]['pn'] - 1]; v = read_row(pg); rowdata[c] = [info[c]['size']] + v
    ref30 = rowdata['TP-001']; assert ref30[0] == '30×60', ref30
    deleted = []; plan = []
    for name, codes in DESIGNS:
        rows = [rowdata[c] for c in codes]
        if codes[0] in ADD_30X60 and rows[0][0] != '30×60': rows = [ref30] + rows
        rows.sort(key=lambda r: -int(r[0].split('×')[0]))
        base = info[codes[0]]['pn']
        deleted += [info[c]['pn'] for c in codes[1:]]
        plan.append(dict(name=name, codes=codes, rows=rows, base=base))
    deleted.sort()
    bases = [p['base'] for p in plan]; assert bases == sorted(bases), bases
    lo, hi = min(info[c]['pn'] for c in allcodes), max(info[c]['pn'] for c in allcodes)
    assert sorted(bases + deleted) == list(range(lo, hi + 1)), 'termopanel pages are not a contiguous block'
    newpage = lambda p: p - sum(1 for d in deleted if d < p)
    L(f'{kind}: termopanel pages {lo}-{hi}; delete {deleted}; bases {bases} -> {[newpage(b) for b in bases]}')

    # ---- 1. merged pages
    for p in plan:
        pg = pdf.pages[p['base'] - 1]; res = pg.Resources
        if len(p['codes']) == 1 and len(p['rows']) == 1:
            L(f"p{p['base']}: {p['name']} single, untouched"); continue
        rows = p['rows']
        out = edit_model_page(cx, pdf, pg, cfg, rows)
        new_sub = ' · '.join([r[0] for r in rows] + p['codes'])
        pg.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
        # subtitle (re-parse the rebuilt stream)
        cx.retext_blocks(pg, res, [(lambda b, ns=new_sub: ns if (abs(b['fs'] - 9.24) < 0.3 and RX_SUB.match(b['text'].strip())) else None, 'left')])
        L(f"p{p['base']}: {p['name']} merged -> rows {[r[0] for r in rows]}, subtitle «{new_sub}»")

    # ---- 2. printed page numbers on later pages (right aligned)
    for pn in range(1, len(pdf.pages) + 1):
        if pn in deleted: continue
        npn = newpage(pn)
        if npn == pn: continue
        pg = pdf.pages[pn - 1]
        n_, _ = cx.retext_blocks(pg, pg.Resources, [(lambda b, pn=pn, npn=npn: f'{npn:03d}' if (b['text'].strip() == f'{pn:03d}' and b['fs'] < 8.5) else None, 'right')])
        if n_ != 1: L(f'  note: p{pn}: footer number blocks edited: {n_}')

    # ---- 3. TOC / dividers / cover
    toc_pn = 4 if kind == 'qolip' else 5
    edit_toc(cx, pdf, pdf.pages[toc_pn - 1], kind, plan, deleted, newpage)
    if kind == 'mahsulot':
        edit_dividers(cx, pdf, plan, deleted, newpage, lo)
        edit_cover_count(cx, pdf, len(deleted))

    # ---- 4. delete merged-away pages
    for d in sorted(deleted, reverse=True): del pdf.pages[d - 1]
    pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    L(f'saved {dst}: {len(pdf.pages)} pages')

# ----------------------------------------------------------------------------------------------- TOC
def clip_of(ops):
    """for every op index: innermost enclosing clip rect (index of its `re`, width < 3000) or None"""
    st = []; res = {}
    for i, o in enumerate(ops):
        op = str(o.operator)
        if op == 'q': st.append(None)
        elif op == 'Q': st.pop()
        elif op == 're' and i + 1 < len(ops) and str(ops[i + 1].operator) in ('W*', 'W') and num(o.operands[2]) < 3000:
            st[-1] = i
        res[i] = next((c for c in reversed(st) if c is not None), None)
    return res

def edit_toc(cx, pdf, pg, kind, plan, deleted, newpage):
    res = pg.Resources
    bl, ops = ptxt.blocks(pg, res); ops = list(ops)
    E = Builder(ops); clip = clip_of(ops)
    col = lambda b: 0 if b['tm'][4] < 300 else 1 if b['tm'][4] < 560 else 2 if b['tm'][4] < 820 else 3
    rows = {}
    for b in bl:
        if abs(b['fs'] - 8.01) < 0.05: rows.setdefault((col(b), b['tm'][5]), []).append(b)
    code_of = {}
    for k, bs in rows.items():
        bs.sort(key=lambda b: b['tm'][4]); code_of[k] = bs[1]['text'].replace('\ue088', '-').strip()
    termo = sorted([(y, code_of[(0, y)]) for (c, y) in rows if c == 0 and code_of[(c, y)].startswith('TP-')])
    assert len(termo) == 12, termo
    old_y = [y for y, _ in termo]; last_old = old_y[-1]
    new_codes = [p['codes'][0] for p in plan]; n_new = len(new_codes)
    dy_after = old_y[n_new - 1] - last_old
    move = {}          # block i0 -> dy
    dele = []          # blocks to delete
    for y, code in termo:
        if code not in new_codes: dele += rows[(0, y)]
        else:
            for b in rows[(0, y)]: move[b['i0']] = old_y[new_codes.index(code)] - y
    for b in bl:
        if col(b) == 0 and b['tm'][5] > last_old + 3 and b['fs'] < 12: move[b['i0']] = dy_after
    clip_dy = {}
    for b in bl:
        if b['i0'] in move:
            dy = move[b['i0']]; i0 = b['i0']
            set_tm(E.ops, b, dy=dy)
            c = clip.get(i0)
            if c is not None:
                assert clip_dy.get(c, dy) == dy, (b['text'], clip_dy[c], dy)
                clip_dy[c] = dy
    for b in dele: E.delete(b['i0'], b['i1'])
    for c, dy in clip_dy.items():
        a = list(ops[c].operands); a[1] = num(a[1]) + dy * UNIT; E.ops[c] = CSI(a, ops[c].operator)
    # clips of deleted blocks: neutralise (move them off the page) so nothing is clipped/painted
    # plain rects: hairlines of col 0 (x=64, w~225, h=1) and header squares (14x14)
    for i, o in enumerate(ops):
        if str(o.operator) == 're' and i + 1 < len(ops) and str(ops[i + 1].operator) == 'f':
            a = [num(x) for x in o.operands]
            if abs(a[0] - 64) < 0.6 and a[3] == 1 and 200 < a[2] < 240 and a[1] > old_y[0] - 20:
                if any(3 <= a[1] - y <= 8 for y in old_y[n_new:]): E.delete(i, i + 1)
                elif a[1] > last_old + 8: E.ops[i] = CSI([a[0], a[1] + dy_after, a[2], a[3]], o.operator)
            elif abs(a[0] - 64) < 0.6 and a[2] == 14 and a[3] == 14 and a[1] > last_old + 8:
                E.ops[i] = CSI([a[0], a[1] + dy_after, a[2], a[3]], o.operator)
    out = E.build()
    pg.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
    L(f'TOC: termopanel rows 12 -> {n_new}; col-0 content below moved {dy_after:+.1f}px; {len(dele)} blocks deleted')
    # ---- text: numbers (right aligned), group counts / headline
    bl, ops = ptxt.blocks(pg, res)
    nrows = sum(1 for b in bl if abs(b['fs'] - 8.01) < 0.05 and re.fullmatch(r'\d{3}', b['text'].strip()))
    jobs = []
    def num_pred(b):
        t = b['text'].strip()
        if abs(b['fs'] - 8.01) < 0.05 and re.fullmatch(r'\d{3}', t):
            return f'{newpage(int(t)):03d}'
        if kind == 'mahsulot' and abs(b['fs'] - 7.54) < 0.05 and re.fullmatch(r'\d{3}', t):
            return f'{newpage(int(t)):03d}'
        return None
    jobs.append((num_pred, 'right'))
    if kind == 'qolip':
        title_y = next(b['tm'][5] for b in bl if b['text'].strip() == 'ТЕРМОПАНЕЛИ')
        jobs.append((lambda b: str(n_new) if (abs(b['fs'] - 7.54) < 0.05 and b['text'].strip() == '12' and abs(b['tm'][5] - title_y) < 3 and col(b) == 0) else None, 'right'))
    word = ('форма', 'формы', 'форм') if kind == 'qolip' else ('элемент', 'элемента', 'элементов')
    head_old = next(b for b in bl if abs(b['fs'] - 41.48) < 0.1 and re.match(r'\d+ ', b['text']))
    old_n = int(head_old['text'].split()[0])
    assert old_n == nrows + (len(deleted)), (old_n, nrows, len(deleted))
    new_n = nrows
    head_new = f'{new_n} {plural(new_n, *word)}'
    dot = next(b for b in bl if abs(b['fs'] - 41.48) < 0.1 and b['text'].strip() == '.')
    jobs.append((lambda b, h=head_new: h if b['i0'] == head_old['i0'] else None, 'left'))
    cnt, shifts = cx.retext_blocks(pg, res, jobs)
    # move the red full stop after the headline
    d = shifts.get(head_old['i0'], 0.0)
    bl2, ops2 = ptxt.blocks(pg, res); ops2 = list(ops2)
    dot2 = next(b for b in bl2 if abs(b['fs'] - 41.48) < 0.1 and b['text'].strip() == '.')
    set_tm(ops2, dot2, dx=d); glyphs.write_ops(pdf, pg, ops2)
    L(f'TOC: headline «{head_old["text"]}» -> «{head_new}» ({nrows} entries), {cnt} text edits, full stop moved {d:+.2f}')

def edit_dividers(cx, pdf, plan, deleted, newpage, lo):
    rx = re.compile(r'^(\d+)(.*?)(\d{3})–(\d{3})$', re.S)
    n_new = len(plan)
    for pn, pg in enumerate(pdf.pages, 1):
        res = pg.Resources; bl, ops = ptxt.blocks(pg, res)
        for b in bl:
            if abs(b['fs'] - 8.29) > 0.1 or 'СТР.' not in b['text']: continue
            m = rx.match(b['text'])
            if not m: continue
            a, z = int(m.group(3)), int(m.group(4))
            ncnt = n_new if a == lo else int(m.group(1))
            new = f'{ncnt}{m.group(2)}{newpage(a):03d}–{newpage(z):03d}'
            if new != b['text']:
                cx.retext_blocks(pg, res, [(lambda bb, i0=b['i0'], nw=new: nw if bb['i0'] == i0 else None, 'left')])
                L(f'divider p{pn}: «{b["text"]}» -> «{new}»')

def edit_cover_count(cx, pdf, ndel):
    pg = pdf.pages[0]; res = pg.Resources; bl, ops = ptxt.blocks(pg, res)
    b = next(b for b in bl if abs(b['fs'] - 24.51) < 0.1 and re.fullmatch(r'\d+', b['text'].strip()) and b['tm'][4] < 100)
    old = int(b['text']); new = old - ndel
    cx.retext_blocks(pg, res, [(lambda bb, i0=b['i0']: str(new) if bb['i0'] == i0 else None, 'left')])
    L(f'cover: {old} -> {new} ЭЛЕМЕНТОВ ФАСАДА')

if __name__ == '__main__':
    if len(sys.argv) != 5: sys.exit(__doc__ or 'usage: termo_merge.py <qolip|mahsulot> in.pdf out.pdf donor.pdf')
    main(*sys.argv[1:5])
