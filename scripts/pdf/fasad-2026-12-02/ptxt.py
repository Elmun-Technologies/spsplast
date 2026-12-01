# Generic: iterate BT..ET blocks in page content + nested forms; decode with ToUnicode.
import pikepdf, re
def cmap(font):
    m = {}
    if font is None or '/ToUnicode' not in font: return m
    tu = font.ToUnicode.read_bytes().decode('latin1')
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', tu, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            try: m[a.upper()] = bytes.fromhex(b).decode('utf-16-be')
            except Exception: pass
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', tu, re.S):
        for a, b, c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            for i in range(int(a, 16), int(b, 16) + 1): m[f'{i:0{len(a)}X}'] = chr(int(c, 16) + i - int(a, 16))
    return m
def decode(font_map, st):
    h = bytes(st).hex().upper()
    return ''.join(font_map.get(h[k:k+4], '?') for k in range(0, len(h), 4))
def containers(pg):
    """yield (obj, resources, path) for page and nested forms"""
    yield pg, pg.Resources, 'page'
    seen = set()
    def rec(res, path, d):
        for k, v in res.get('/XObject', {}).items():
            if v.get('/Subtype') == '/Form' and v.objgen not in seen:
                seen.add(v.objgen)
                r = v.get('/Resources', res)
                yield v, r, path + str(k)
                if d < 4: yield from rec(r, path + str(k), d + 1)
    yield from rec(pg.Resources, '', 0)
def blocks(obj, res):
    fonts = res.get('/Font', {})
    maps = {}
    ops = list(pikepdf.parse_content_stream(obj))
    out = []; font = None; fs = None; tm = None; i0 = None; cur = []
    for i, (o, op) in enumerate(ops):
        s = str(op)
        if s == 'BT': cur = []; i0 = i; tm = None
        elif s == 'Tf':
            font = str(o[0]); fs = float(o[1])
            if font not in maps: maps[font] = cmap(fonts.get(font))
        elif s == 'Tm': tm = [float(x) for x in o]
        elif s == 'Tj': cur.append(decode(maps.get(font, {}), o[0]))
        elif s == 'TJ': cur.append(''.join(decode(maps.get(font, {}), x) for x in o[0] if isinstance(x, pikepdf.String)))
        elif s == 'ET': out.append(dict(i0=i0, i1=i, font=font, fs=fs, tm=tm, text=''.join(cur)))
    return out, ops
def rev(font):
    return {v: k for k, v in cmap(font).items()}
