# Glyph-level text editing for Chromium Type3 output (each glyph = [Tf] [Td dx 0] Tj <code>).
import pikepdf, re
from pikepdf import Name, ContentStreamInstruction as CSI
import ptxt

def basename(font):
    fd = font.get('/FontDescriptor')
    n = str(fd.get('/FontName')) if fd is not None else str(font.get('/BaseFont', ''))
    return n.split('+', 1)[-1].lstrip('/')

class Lib:
    """All fonts of a document: base name -> [(font obj, unicode->code bytes)]"""
    def __init__(self, pdf, donors=()):
        self.pdf = pdf; self.donors = list(donors); self.copied = {}
        self.by = {}; seen = set()
        for pg in pdf.pages:
            for obj, res, _ in ptxt.containers(pg):
                for k, f in res.get('/Font', {}).items():
                    if f.objgen in seen: continue
                    seen.add(f.objgen)
                    m = ptxt.cmap(f)
                    rv = {}
                    for code, u in m.items():
                        if len(u) == 1: rv.setdefault(u, bytes.fromhex(code))
                    self.by.setdefault(basename(f), []).append((f, rv))
    def find(self, base, ch, prefer=None):
        cands = self.by.get(base, [])
        if prefer is not None:
            for f, rv in cands:
                if f.objgen == prefer.objgen and ch in rv: return f, rv[ch]
        for f, rv in cands:
            if ch in rv: return f, rv[ch]
        for d in self.donors:
            f, code = d.find(base, ch)
            if f is not None:
                key = f.objgen
                if key not in self.copied:
                    self.copied[key] = self.pdf.copy_foreign(f)
                return self.copied[key], code
        return None, None

def width(font, code, fs):
    c = code[0] if len(code) == 1 else int.from_bytes(code, 'big')
    fc = int(font.FirstChar); w = float(font.Widths[c - fc])
    return w * float(font.FontMatrix[0]) * fs

def res_font_key(res, font):
    if '/Font' not in res: res['/Font'] = pikepdf.Dictionary()
    fonts = res['/Font']
    for k, v in fonts.items():
        if v.objgen == font.objgen: return Name(k)
    i = 900
    while f'/FG{i}' in fonts: i += 1
    fonts[f'/FG{i}'] = font
    return Name(f'/FG{i}')

def glyph_items(ops, i0, i1, res):
    """glyph list inside BT(i0)..ET(i1): dicts with op index, font key, fs, code, char, td index"""
    fonts = res.get('/Font', {}); maps = {}
    items = []; fk = None; fs = None; last_td = None
    for i in range(i0, i1 + 1):
        o, op = ops[i].operands, str(ops[i].operator)
        if op == 'Tf': fk = str(o[0]); fs = float(o[1])
        elif op == 'Td': last_td = i
        elif op == 'Tj':
            if fk not in maps: maps[fk] = ptxt.cmap(fonts.get(fk))
            b = bytes(o[0]); h = b.hex().upper()
            ch = maps[fk].get(h, maps[fk].get(h.zfill(4), '?'))
            items.append(dict(i=i, fk=fk, fs=fs, code=b, ch=ch, td=last_td)); last_td = None
        elif op == 'TJ':
            raise ValueError('TJ not supported')
    return items

def replace_in_block(ops, blk, res, lib, old, new, keep_tail=False):
    """Replace first occurrence of `old` with `new` inside one BT..ET block. Returns new ops list."""
    items = glyph_items(ops, blk['i0'], blk['i1'], res)
    text = ''.join(g['ch'] for g in items)
    p = text.find(old)
    if p < 0: raise KeyError((old, text))
    # map char index -> item index (1 char per glyph assumed)
    assert len(text) == len(items), (text, len(items))
    a, b = p, p + len(old)
    fonts = res['/Font']
    ref = items[a] if a < len(items) else items[-1]
    reffont = fonts[ref['fk']]; base = basename(reffont); fs = ref['fs']
    # tracking residual from original glyphs (dx - natural width)
    resid = []
    for k in range(len(items) - 1):
        nx = items[k + 1]
        if nx['td'] is None: continue
        dx = float(ops[nx['td']].operands[0])
        f = fonts[items[k]['fk']]
        resid.append(dx - width(f, items[k]['code'], items[k]['fs']))
    resid.sort(); tr = resid[len(resid) // 2] if resid else 0.0
    # new glyph ops
    newops = []; cur = None
    # font active before glyph a
    act = None
    for k in range(a - 1, -1, -1):
        act = items[k]['fk']; break
    cur = None
    advs = []
    for j, ch in enumerate(new):
        f, code = lib.find(base, ch, prefer=reffont)
        if f is None: raise KeyError(f'glyph {ch!r} missing in {base}')
        key = res_font_key(res, f)
        if j > 0: newops.append(CSI([advs[-1], 0], pikepdf.Operator('Td')))
        if str(key) != cur:
            newops.append(CSI([key, fs], pikepdf.Operator('Tf'))); cur = str(key)
        newops.append(CSI([pikepdf.String(code)], pikepdf.Operator('Tj')))
        advs.append(round(width(f, code, fs) + tr, 4))
    # range of ops to replace: from first glyph op of a (after its Td) .. last op of glyph b-1
    start = items[a]['i'] if a < len(items) else blk['i1']
    # include a Tf directly before glyph a (belongs to it)
    s = start
    while s - 1 > blk['i0'] and str(ops[s - 1].operator) in ('Tf', 'BDC'):
        s -= 1
    end = items[b - 1]['i'] if b > a else s - 1
    e = end
    if e + 1 < len(ops) and str(ops[e + 1].operator) == 'EMC' and any(str(ops[x].operator) == 'BDC' for x in range(s, e + 1)): e += 1
    out = ops[:s] + newops
    # middle ops between glyphs inside the old range are dropped (Td/Tf/Tj/BDC/EMC)
    tail = ops[e + 1:]
    if b < len(items):
        nxt = items[b]
        # fix the Td before glyph b: advance of last new glyph (or of glyph a-1 when new is empty)
        tdi = nxt['td'] - (e + 1)
        assert tdi >= 0
        if new:
            dx = advs[-1]
        else:
            dx = float(ops[items[a]['td']].operands[0]) if items[a]['td'] is not None else 0.0
            if items[a]['td'] is not None and items[a]['td'] >= s:
                pass
        o = list(tail[tdi].operands); o[0] = dx; tail[tdi] = CSI(o, tail[tdi].operator)
        # restore font of glyph b if it has no own Tf before it
        has_tf = any(str(tail[x].operator) == 'Tf' for x in range(0, (nxt['i'] - (e + 1))))
        if not has_tf and items[b - 1]['fk'] != cur and new:
            k0 = nxt['td'] - (e + 1)
            tail.insert(k0, CSI([Name(items[b - 1]['fk']), nxt['fs']], pikepdf.Operator('Tf')))
    if not new and a < len(items) and items[a]['td'] is not None and items[a]['td'] < s:
        pass
    return out + tail

def write_ops(pdf, obj, ops):
    data = pikepdf.unparse_content_stream(ops)
    if isinstance(obj, pikepdf.Page): obj.obj.Contents = pdf.make_stream(data)
    else: obj.write(data)

def edit_container(pdf, obj, res, lib, pairs):
    n = 0
    for old, new in pairs:
        for _ in range(50):
            bl, ops = ptxt.blocks(obj, res)
            hit = [x for x in bl if old in x['text']]
            if not hit: break
            ops = replace_in_block(list(ops), hit[0], res, lib, old, new)
            write_ops(pdf, obj, ops); n += 1
    return n
