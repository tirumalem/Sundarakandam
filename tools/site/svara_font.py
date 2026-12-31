#!/usr/bin/env python3
"""Makes fonts/noto-sans-kannada.woff2 and fonts/noto-serif-kannada.woff2: the site's two Kannada fonts (SIL Open Font License) with the line of the anudatta (U+0952)
equally low under every letter, clear of the letters written below, and the marks above (U+0951, U+1CDA) equally high over every letter.
The font moves that line with anchors, and Safari and Chrome do not apply them alike: after vocalic r, ai and the anusvara Safari leaves the
line inside the letter, and the marks above sink into it (also after the repha). So all are drawn at their final height and the
anchors move them sideways only.
Needed only when the font changes. On a Mac with swift and node:  python3 tools/site/svara_font.py"""
import base64, pathlib, re, struct, subprocess, tempfile
H = pathlib.Path(__file__).parent; TOP = {'Noto Sans Kannada': -578, 'Noto Serif Kannada': -685}
U = lambda f, b, o=0: struct.unpack_from('>' + f, b, o)
SWIFT = '''import CoreText
import Foundation
let a=CommandLine.arguments,f=CTFontCreateWithFontDescriptor((CTFontManagerCreateFontDescriptorsFromURL(URL(fileURLWithPath:a[1]) as CFURL) as! [CTFontDescriptor])[0],1000,nil)
let t=CTFontCopyAvailableTables(f,[])!
for i in 0..<CFArrayGetCount(t){let g=UInt32(UInt(bitPattern:CFArrayGetValueAtIndex(t,i)));try! (CTFontCopyTable(f,CTFontTableTag(g),[])! as Data).write(to:URL(fileURLWithPath:a[2]+"/"+String(g)))}'''
def cmap(T, ch):
    c = T['cmap']
    for i in range(U('H', c, 2)[0]):
        o = U('I', c, 8 + 8 * i)[0]
        if U('H', c, o)[0] != 4: continue
        n = U('H', c, o + 6)[0] // 2
        for j in range(n):
            e, s, d, r = (U('H', c, o + k + 2 * j)[0] for k in (14, 16 + 2 * n, 16 + 4 * n, 16 + 6 * n))
            if s <= ch <= e: return (ch + d) & 65535 if not r else (U('H', c, o + 16 + 6 * n + 2 * j + r + 2 * (ch - s))[0] + d) & 65535
def cov(b, o):
    f, n = U('2H', b, o)
    return list(U(f'{n}H', b, o + 4)) if f == 1 else [g for i in range(n) for a, z, _ in [U('3H', b, o + 4 + 6 * i)] for g in range(a, z + 1)]
def points(b):
    """the points of a plain one-contour glyph"""
    n = U('H', b, 10)[0] + 1; o = 14 + U('H', b, 12)[0]; F = []
    while len(F) < n:
        f = b[o]; o += 1; F.append(f)
        if f & 8: F += [f] * b[o]; o += 1
    C = []
    for short, same in ((2, 16), (4, 32)):
        v, V = 0, []
        for f in F:
            if f & short: v += b[o] if f & same else -b[o]; o += 1
            elif not f & same: v += U('h', b, o)[0]; o += 2
            V.append(v)
        C.append(V)
    return [f & 1 for f in F], *C
def rise(b, dy):
    """a plain glyph, moved up by dy: the same points in the same order"""
    k, x0, y0, x1, y1 = U('5h', b); assert k > 0
    n = U('H', b, 8 + 2 * k)[0] + 1; o = at = 12 + 2 * k + U('H', b, 10 + 2 * k)[0]; F = []
    while len(F) < n:
        f = b[o]; o += 1; F.append(f)
        if f & 8: F += [f] * b[o]; o += 1
    y = o + sum(1 if f & 2 else 0 if f & 16 else 2 for f in F); f = F[0]
    first = (b[y] if f & 32 else -b[y]) if f & 4 else 0 if f & 32 else U('h', b, y)[0]
    flags = bytes([F[0] & ~0x2C]) + bytes(f & ~8 for f in F[1:])   # the first height as a whole number, no repeats
    return struct.pack('>5h', k, x0, y0 + dy, x1, y1 + dy) + b[10:at] + flags + b[o:y] + struct.pack('>h', first + dy) + b[y + (1 if f & 4 else 0 if f & 32 else 2):]
def above(T, G, b):
    """the marks above: every glyph that shares their anchor is drawn as high as the anchors would lift it"""
    M0 = {cmap(T, 0x951), cmap(T, 0x1CDA)}; LL = U('H', b, 8)[0]; dy = None; group = set(); ones = []; old = bytes(b)   # two tables can share one anchor
    for i in range(U('H', b, LL)[0]):
        lk = LL + U('H', b, LL + 2 + 2 * i)[0]; typ, _, m = U('3H', b, lk)
        for j in range(m):
            st = lk + U('H', b, lk + 6 + 2 * j)[0]; t = typ
            if t == 9: t = U('H', b, st + 2)[0]; st += U('I', b, st + 4)[0]
            if t not in (1, 4): continue
            M = cov(b, st + U('H', b, st + 2)[0])
            if not M0 & set(M): continue
            if t == 1: ones.append((st, M)); continue
            kl, ma, ba = U('3H', b, st + 6); q = lambda x: U('2H', b, st + ma + 2 + 4 * x); B = st + ba; at = {q(M.index(g)) for g in M0}
            assert len(at) == 1; cl, ao = at.pop(); same = {M[x] for x in range(len(M)) if q(x)[1] == ao}
            ys = [U('h', b, B + a + 4)[0] for x in range(U('H', b, B)[0]) for a in U('H', b, B + 2 + 2 * (x * kl + cl)) if a]; y = max(set(ys), key=ys.count)
            d = y - U('h', old, st + ma + ao + 4)[0]; assert dy in (None, d) and group in (set(), same); dy, group = d, same
            struct.pack_into('>h', b, st + ma + ao + 4, y)
    for g in group: G[g] = rise(G[g], dy)
    for st, M in ones:   # lifted by hand where there is no anchor: not needed now
        assert U('H', b, st)[0] == 2
        for g in group & set(M): struct.pack_into('>h', b, st + 8 + 2 * M.index(g), 0)
    return max(U('h', G[g], 8)[0] for g in group)
def lower(T, TOP):
    T = dict(T); g = cmap(T, 0x952); n = U('H', T['maxp'], 4)[0]; long = U('h', T['head'], 50)[0]
    L = U(f'{n + 1}I', T['loca']) if long else [2 * x for x in U(f'{n + 1}H', T['loca'])]
    G = [T['glyf'][a:b] for a, b in zip(L, L[1:])]
    # the serif font has two more copies of the line, lower ones for deep letters: all get the one height
    LOW, BINDU = ((360, 361), (358,)) if TOP == -685 else ((), ()); k, x0, y0, x1, y1 = U('5h', G[g]); assert k == 1; on, X, Y = points(G[g]); Y = [y + TOP - y1 for y in Y]; y0, y1 = TOP - (y1 - y0), TOP
    step = lambda V: struct.pack(f'>{len(V)}h', *(b - a for a, b in zip([0] + V, V)))   # the same points in the same order, so that the weights of a variable font still fit
    G[g] = struct.pack('>5hHH', 1, x0, y0, x1, y1, len(on) - 1, 0) + bytes(on) + step(X) + step(Y)
    for x in LOW: assert U('2h', G[x], 6) and points(G[x])[1] == X; G[x] = G[g]
    b = bytearray(T['GPOS']); high = above(T, G, b)
    o, glyf = [0], b''
    for x in G: glyf += x + b'\0' * (-len(x) % 4); o.append(len(glyf))
    T['glyf'] = glyf; T['loca'] = struct.pack(f'>{n + 1}I', *o)
    h = bytearray(T['head']); struct.pack_into('>h', h, 50, 1); struct.pack_into('>h', h, 38, min(U('h', h, 38)[0], y0)); struct.pack_into('>h', h, 42, max(U('h', h, 42)[0], high)); T['head'] = bytes(h)
    LL = U('H', b, 8)[0]; done = []
    for i in range(U('H', b, LL)[0]):
        lk = LL + U('H', b, LL + 2 + 2 * i)[0]; typ, _, m = U('3H', b, lk)
        for j in range(m):
            st = lk + U('H', b, lk + 6 + 2 * j)[0]; t = typ
            if t == 9: t = U('H', b, st + 2)[0]; st += U('I', b, st + 4)[0]
            if t not in (1, 2, 4, 5, 6): continue
            M = cov(b, st + U('H', b, st + 2)[0])
            if g not in M: continue
            if t == 1:   # moved down once more in some places: not needed now
                f, _, v = U('3H', b, st); assert v == 2 and (f == 2 or M == [g]), (f, v, M)
                struct.pack_into('>h', b, st + (6 if f == 1 else 8 + 2 * M.index(g)), 0)
            else:
                assert t == 4; kl, ma, ba = U('3H', b, st + 6); q = lambda x: U('2H', b, st + ma + 2 + 4 * x); cl, ao = q(M.index(g)); B = st + ba
                ys = [U('h', b, B + a + 4)[0] for x in range(U('H', b, B)[0]) for a in U('H', b, B + 2 + 2 * (x * kl + cl)) if a]
                assert max(ys) - min(ys) < 40; y = max(set(ys), key=ys.count)
                same = [M[x] for x in range(len(M)) if q(x)[1] == ao]; assert set(same) <= {g} | set(LOW) | set(BINDU), same
                struct.pack_into('>h', b, st + ma + ao + 4, y)
            done.append(t)
    assert 4 in done; T['GPOS'] = bytes(b); return T
def woff2(T):
    known = 'cmap head hhea hmtx maxp name OS/2 post cvt fpgm glyf loca prep CFF VORG EBDT EBLC gasp hdmx kern LTSH PCLT VDMX vhea vmtx BASE GDEF GPOS GSUB'.split()
    csum = lambda b: sum(U(f'{len(b) // 4}I', b)) & 0xffffffff; pad = lambda b: b + b'\0' * (-len(b) % 4)
    def b128(n):
        r = [n & 127]
        while n := n >> 7: r.insert(0, n & 127 | 128)
        return bytes(r)
    tags = sorted(t for t in T if t != 'loca'); tags.insert(tags.index('glyf') + 1, 'loca')
    h = bytearray(T['head']); struct.pack_into('>I', h, 8, 0); struct.pack_into('>H', h, 16, U('H', h, 16)[0] | 1 << 11); T = {**T, 'head': bytes(h)}
    m = len(T); e = m.bit_length() - 1; at = 12 + 16 * m; dr = struct.pack('>I4H', 0x10000, m, 16 << e, e, 16 * m - (16 << e)); of = {}
    for t in sorted(T): of[t] = at; at += len(pad(T[t]))
    for t in sorted(T): dr += struct.pack('>4s3I', t.encode(), csum(pad(T[t])), of[t], len(T[t]))
    total = (csum(dr) + sum(csum(pad(T[t])) for t in T)) & 0xffffffff
    struct.pack_into('>I', h, 8, (0xB1B0AFBA - total) & 0xffffffff); T['head'] = bytes(h)
    d = data = b''
    for t in tags:
        null = 3 << 6 if t in ('glyf', 'loca') else 0
        d += (bytes([known.index(t) | null]) if t in known else bytes([63 | null]) + t.encode()) + b128(len(T[t])); data += T[t]
    z = subprocess.run(['node', '-e', 'const z=require("zlib"),c=[];process.stdin.on("data",x=>c.push(x)).on("end",()=>{const b=Buffer.concat(c);process.stdout.write(z.brotliCompressSync(b,{params:{[z.constants.BROTLI_PARAM_QUALITY]:11,[z.constants.BROTLI_PARAM_SIZE_HINT]:b.length}}))})'], input=data, capture_output=True, check=True).stdout
    size = 48 + len(d) + len(z); size += -size % 4
    return pad(struct.pack('>4sIIHHIIHHIIIII', b'wOF2', 0x10000, size, m, 0, at, len(z), 1, 0, 0, 0, 0, 0, 0) + d + z)
if __name__ == '__main__':
    src = (H.parent.parent / 'sundarakandam.html').read_text(encoding='utf-8')
    for name, top in TOP.items():
        face = next(b for b in re.findall(r'@font-face\s*\{.*?\}', src, re.S) if f"'{name}'" in b)
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); (d / 'f.woff2').write_bytes(base64.b64decode(re.search(r'base64,([^)]+)\)', face)[1])); (d / 't.swift').write_text(SWIFT); (d / 't').mkdir()
            subprocess.run(['swift', d / 't.swift', d / 'f.woff2', d / 't'], check=True)
            T = {int(p.name).to_bytes(4, 'big').decode(): p.read_bytes() for p in (d / 't').iterdir()}
        out = H / 'fonts' / (name.lower().replace(' ', '-') + '.woff2'); out.parent.mkdir(exist_ok=True); out.write_bytes(woff2(lower(T, top))); print(out.name, out.stat().st_size)
