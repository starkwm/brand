"""Pixel-art Stark blob: renders an animated GIF and static PNGs with no dependencies."""
import struct, zlib, sys, os

W = H = 32
BASE = [
    ".......AAA.............",
    "......AAAAAA...........",
    "......AAAAAAA..........",
    ".....AAAAAAAAA.........",
    ".....AAAAAAAAAAAA......",
    ".....AAAAAAAAAAAAAAA...",
    ".....AAAAAAAAAAAAAAAA..",
    "....AAAAAAAAAAAAAAAAAA.",
    "...AAAAAAAAAAAAAAAAAAAA",
    "..AAAAAAAAAAAAAAAAAAAAA",
    "..AAAAAAAAAAAAAAAAAAAAA",
    ".AAAAAAAAAAAAAAAAAAAAAA",
    ".AAAAAAAAAAAAAAAAAAAAAA",
    ".AAAAAAAAAAAAAAAAAAAAAA",
    ".AAAAAAAAAAAAAAAAAAAAA.",
    "..AAAAAAAAAAAAAAAAAAA..",
    "...AAAAAAAAAAAAAAAAA...",
]
BW = len(BASE[0])

# Eye overlays: (dx, dy) cells relative to each eye's top-left, eyes at cols 8/13, row 8.
EYES = {
    "open":  [(0,0),(1,0),(0,1),(1,1),(0,2),(1,2)],
    "half":  [(0,1),(1,1),(0,2),(1,2)],
    "shut":  [(0,2),(1,2)],
    "happy": [(0,1),(1,0),(2,1)],          # ^ shape, 3 wide
}
EYE_POS = [(8, 8), (13, 8)]

PAL = {
    "bg":     (0x16, 0x1c, 0x1a),
    "shadow": (0x0b, 0x0f, 0x0e),
    "hi":     (0xcf, 0xee, 0x7c),
    "lime":   (0xb0, 0xd9, 0x53),
    "mid":    (0x98, 0xc4, 0x40),
    "dark":   (0x74, 0x9e, 0x2c),
    "eye":    (0x0d, 0x11, 0x10),
    "shine":  (0xf4, 0xff, 0xd6),
}
ORDER = ["bg","shadow","hi","lime","mid","dark","eye","shine"]
IDX = {k: i for i, k in enumerate(ORDER)}

def blob_rows(squash):
    rows = list(BASE)
    if squash == 1:     # squash: lose a row near the top, widen the bottom
        rows = rows[:3] + rows[4:]
        rows = [r if i < 10 else ("A" + r[1:-1] + "A" if r.strip(".") and i < 15 else r) for i, r in enumerate(rows)]
    elif squash == -1:  # stretch: repeat a row near the top, pull in the base
        rows = rows[:4] + [rows[4]] + rows[4:]
        rows[-1] = "...." + rows[-1][4:-4] + "...."
    return rows

def frame(eyes="open", look=0, dy=0, squash=0, shadow=5, bg=True):
    px = [[IDX["bg"] if bg else None] * W for _ in range(H)]
    rows = blob_rows(squash)
    ox = (W - BW) // 2
    oy = 25 - len(rows) + dy          # feet rest on row 24
    # ground shadow (shadow=0 leaves it out)
    cx = W // 2
    for x in range(cx - shadow, cx + shadow + 1) if shadow else ():
        if 0 <= x < W:
            px[26][x] = IDX["shadow"]
    if shadow > 2:
        for x in range(cx - shadow + 2, cx + shadow - 1):
            px[27][x] = IDX["shadow"]
    filled = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "A"}
    n = len(rows)
    for (x, y) in filled:
        t = 0.85 * y / (n - 1) + 0.15 * x / (BW - 1)
        shade = "hi" if t < 0.2 else "lime" if t < 0.68 else "mid"
        if (x + 1, y) not in filled or (x, y + 1) not in filled:
            shade = "dark"                       # bottom/right rim
        elif (x - 1, y) not in filled or (x, y - 1) not in filled:
            shade = "hi" if t < 0.5 else shade   # top/left rim catches light
        px[oy + y][ox + x] = IDX[shade]
    # glossy highlight on the top-left lump
    for (sx, sy) in [(8, 2), (8, 3), (7, 4)]:
        if (sx, sy) in filled:
            px[oy + sy][ox + sx] = IDX["shine"]
    ey = 8 - (1 if squash == 1 else 0) + (1 if squash == -1 else 0)
    for ex, _ in EYE_POS:
        exx = ex + look - (1 if eyes == "happy" and ex == 8 else 0)
        for dx, ddy in EYES[eyes]:
            px[oy + ey + ddy][ox + exx + dx] = IDX["eye"]
    return px

# (frame kwargs, duration in 1/100 s)
SEQ = [
    (dict(), 90),
    (dict(eyes="half"), 4), (dict(eyes="shut"), 6), (dict(eyes="half"), 4),
    (dict(), 70),
    (dict(look=1), 80), (dict(look=-1), 80), (dict(), 30),
    (dict(squash=1, shadow=6), 10),
    (dict(squash=-1, dy=-2, shadow=4), 6),
    (dict(dy=-4, shadow=3, eyes="happy"), 8),
    (dict(dy=-5, shadow=2, eyes="happy"), 10),
    (dict(dy=-4, shadow=3, eyes="happy"), 8),
    (dict(squash=-1, dy=-2, shadow=4, eyes="happy"), 5),
    (dict(squash=1, shadow=6, eyes="happy"), 10),
    (dict(eyes="happy"), 90),
    (dict(eyes="half"), 4),
    (dict(), 40),
]

# ---------- encoders ----------
def scale(px, s):
    out = []
    for row in px:
        r = [c for c in row for _ in range(s)]
        out.extend([r] * s)
    return out

def lzw(data, min_size):
    clear, eoi = 1 << min_size, (1 << min_size) + 1
    size, nxt = min_size + 1, eoi + 1
    table = {(i,): i for i in range(clear)}
    bits = nbits = 0
    out = bytearray()
    def emit(code):
        nonlocal bits, nbits
        bits |= code << nbits; nbits += size
        while nbits >= 8:
            out.append(bits & 255); bits >>= 8; nbits -= 8
    emit(clear)
    w = ()
    for k in data:
        wk = w + (k,)
        if wk in table:
            w = wk; continue
        emit(table[w])
        if nxt < 4096:
            table[wk] = nxt; nxt += 1
            if nxt > (1 << size) and size < 12: size += 1
        else:
            emit(clear); table = {(i,): i for i in range(clear)}
            size, nxt = min_size + 1, eoi + 1
        w = (k,)
    emit(table[w]); emit(eoi)
    if nbits: out.append(bits & 255)
    return bytes(out)

def write_gif(path, frames, s, transparent):
    pal = [PAL[k] for k in ORDER]
    trans = len(pal)  # extra slot for transparency
    pal = pal + [(0, 0, 0)] * (16 - len(pal))
    out = bytearray(b"GIF89a" + struct.pack("<HHBBB", W * s, H * s, 0xF3, 0, 0))
    out += b"".join(bytes(c) for c in pal)
    out += b"\x21\xFF\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"
    for px, delay in frames:
        flat = [trans if c is None else c for row in scale(px, s) for c in row]
        flags = (2 << 2) | (1 if transparent else 0)
        out += struct.pack("<BBBBHBB", 0x21, 0xF9, 4, flags, delay, trans if transparent else 0, 0)
        out += struct.pack("<BHHHHB", 0x2C, 0, 0, W * s, H * s, 0)
        data = lzw(flat, 4)
        out.append(4)
        for i in range(0, len(data), 255):
            chunk = data[i:i + 255]; out.append(len(chunk)); out += chunk
        out.append(0)
    out.append(0x3B)
    open(path, "wb").write(out)

def write_png(path, px, s, palette=None):
    if palette is None:
        palette = [PAL[k] for k in ORDER]
    raw = bytearray()
    for row in scale(px, s):
        raw.append(0)
        for c in row:
            raw += bytes(palette[c] + (255,)) if c is not None else b"\0\0\0\0"
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(px[0]) * s, len(px) * s, 8, 6, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    s = 16  # 32 px grid -> 512 px
    write_gif(f"{out}/stark-blob-avatar.gif", [(frame(**k), d) for k, d in SEQ], s, False)
    write_gif(f"{out}/stark-blob-transparent.gif", [(frame(bg=False, **k), d) for k, d in SEQ], s, True)
    write_png(f"{out}/stark-blob-avatar.png", frame(), s)
    write_png(f"{out}/stark-blob-transparent.png", frame(bg=False), s)
    write_png(f"{out}/stark-blob-happy.png", frame(eyes="happy"), s)
    # GitHub organisation picture: no ground shadow, 1024 x 1024
    write_png(f"{out}/stark-blob-github-avatar.png", frame(shadow=0), 32)
