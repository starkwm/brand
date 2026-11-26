"""Pixel-art StarkWM project mascots (swm, stags, skbd, sbar, sborders).

Shapes come from the website's layouts/_partials/project-avatar-shape.html (240x240 viewBox).
Each part is rasterised per frame onto a 32x32 grid (7.5 SVG units per cell); eyes, mouths and
holes are hand-drawn stamps so they stay legible. Reuses the encoders from stark_blob.py.
"""
import math, os, re, sys
from stark_blob import PAL, IDX, W, H, write_gif, write_png

U = 7.5  # SVG units per pixel

# ---------- geometry ----------
def parse_path(d):
    toks = re.findall(r"[MLHVCQAZ]|-?\d*\.?\d+", d)
    polys, cur, pt, i, cmd = [], [], (0, 0), 0, None
    def num():
        nonlocal i
        i += 1
        return float(toks[i - 1])
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]; i += 1
        if cmd == "Z":
            if cur: polys.append(cur)
            cur = []; continue
        if cmd == "M":
            if cur: polys.append(cur)
            pt = (num(), num()); cur = [pt]; cmd = "L"; continue
        if cmd == "L": pt = (num(), num()); cur.append(pt)
        elif cmd == "H": pt = (num(), pt[1]); cur.append(pt)
        elif cmd == "V": pt = (pt[0], num()); cur.append(pt)
        elif cmd in "CQ":
            n = 3 if cmd == "C" else 2
            c = [pt] + [(num(), num()) for _ in range(n)]
            for k in range(1, 25):
                t = k / 24
                if n == 3:
                    x = sum(b * p[0] for b, p in zip(((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3), c))
                    y = sum(b * p[1] for b, p in zip(((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3), c))
                else:
                    x = sum(b * p[0] for b, p in zip(((1-t)**2, 2*(1-t)*t, t*t), c))
                    y = sum(b * p[1] for b, p in zip(((1-t)**2, 2*(1-t)*t, t*t), c))
                cur.append((x, y))
            pt = c[-1]
        elif cmd == "A":  # only semicircles occur in these shapes
            rx, ry, _, _, sweep, x, y = (num() for _ in range(7))
            cx, cy = (pt[0] + x) / 2, (pt[1] + y) / 2
            a0 = math.atan2(pt[1] - cy, pt[0] - cx); r = math.hypot(pt[0] - cx, pt[1] - cy)
            sgn = 1 if sweep else -1
            for k in range(1, 25):
                a = a0 + sgn * math.pi * k / 24
                cur.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            pt = (x, y)
    if cur: polys.append(cur)
    return polys

def inside(polys, x, y):
    n = False
    for poly in polys:
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                n = not n
    return n

def mat(dx=0, dy=0, rot=0, sx=1, sy=1, origin=(120, 120)):
    """translate(dx,dy cells) * rotate(rot deg) * scale about origin, as (a,b,c,d,e,f)."""
    ox, oy = origin
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    a, b, cc, d = c * sx, s * sx, -s * sy, c * sy
    return (a, b, cc, d, ox - a * ox - cc * oy + dx * U, oy - b * ox - d * oy + dy * U)

def mul(m, n):
    a, b, c, d, e, f = m; A, B, C, D, E, F = n
    return (a*A + c*B, b*A + d*B, a*C + c*D, b*C + d*D, a*E + c*F + e, b*E + d*F + f)

def apply(m, x, y):
    a, b, c, d, e, f = m
    return a * x + c * y + e, b * x + d * y + f

def inverse(m):
    a, b, c, d, e, f = m
    det = a * d - b * c
    ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
    return (ia, ib, ic, id_, -(ia * e + ic * f), -(ib * e + id_ * f))

# ---------- stamps (cells relative to anchor, anchor = feature centre) ----------
EYE = {
    "open":  [(dx, dy) for dx in (-1, 0) for dy in (-1, 0, 1)],
    "half":  [(dx, dy) for dx in (-1, 0) for dy in (0, 1)],
    "shut":  [(-1, 1), (0, 1)],
    "happy": [(-2, 0), (-1, -1), (0, 0)],
    "squint": [(-1, 0), (0, 0), (-1, 1), (0, 1)],
}
MOUTH = {
    "flat":  [(-1, 0), (0, 0)],
    "smile": [(-2, 0), (-1, 1), (0, 1), (1, 0)],
    "grin":  [(-2, 0), (1, 0), (-1, 1), (0, 1)],
    "open":  [(-1, 0), (0, 0), (-1, 1), (0, 1)],
}

# ---------- mascots ----------
# parts: name -> dict(d=path, parent=name|None, layer=int, kind="fill"|"ink")
# features: list of (part, kind, (x, y)) where kind in eye|mouth|hole|shine
MASCOTS = {
  "swm": dict(
    parts={
      "top":   dict(d="M58 112C43 109 47 91 54 74C64 50 83 48 120 48C158 48 180 53 187 78C190 89 194 107 181 112C148 121 92 121 58 112Z"),
      "left":  dict(d="M57 124C44 121 45 133 47 154C49 181 71 188 101 190C114 191 116 184 115 170L113 146C112 137 105 134 96 132Z"),
      "right": dict(d="M184 124C197 121 195 135 193 154C191 181 169 188 139 190C126 191 124 184 125 170L127 146C128 137 135 134 144 132Z"),
    },
    features=[("top", "eye", (105, 87)), ("top", "eye", (135, 87)), ("top", "shine", (66, 64))],
    seq=[
      ({}, 90), ({"eyes": "half"}, 4), ({"eyes": "shut"}, 6), ({"eyes": "half"}, 4), ({}, 60),
      ({"look": -1}, 70), ({"look": 1}, 70), ({}, 30),
      # tiles burst apart, then snap back into place
      ({"top": dict(dy=-1), "left": dict(dx=-1, dy=1), "right": dict(dx=1, dy=1), "eyes": "squint"}, 8),
      ({"top": dict(dy=-2), "left": dict(dx=-2, dy=1), "right": dict(dx=2, dy=1), "eyes": "happy"}, 40),
      ({"top": dict(dy=-1), "left": dict(dx=-1, dy=0), "right": dict(dx=1, dy=0), "eyes": "happy"}, 6),
      ({"top": dict(dy=1), "eyes": "happy"}, 8),
      ({"eyes": "happy"}, 80), ({"eyes": "half"}, 4), ({}, 40),
    ]),
  "stags": dict(
    parts={
      "body": dict(d="M116 68C154 66 180 95 180 132C180 172 155 194 117 194C77 194 51 167 52 130C52 96 77 70 116 68Z", layer=1),
      "ear":  dict(d="M142 80C151 66 159 56 170 49C179 42 185 47 195 57C206 68 202 80 197 90L174 133L139 119Z", parent="body", layer=0),
    },
    origins={"body": (120, 190), "ear": (153, 109)},
    features=[("body", "eye", (104, 127)), ("body", "eye", (134, 127)), ("ear", "hole", (185, 68)),
              ("body", "shine", (80, 90))],
    seq=[
      ({}, 90), ({"eyes": "half"}, 4), ({"eyes": "shut"}, 6), ({"eyes": "half"}, 4), ({}, 60),
      ({"look": 1}, 70), ({"look": -1}, 50), ({}, 30),
      # tag wag with a little body sway
      ({"ear": dict(rot=20), "body": dict(rot=-4), "eyes": "happy"}, 10),
      ({"ear": dict(rot=-16), "body": dict(rot=3), "eyes": "happy"}, 10),
      ({"ear": dict(rot=14), "body": dict(rot=-2), "eyes": "happy"}, 10),
      ({"ear": dict(rot=-8), "eyes": "happy"}, 10),
      ({"ear": dict(rot=4), "eyes": "happy"}, 10),
      ({"eyes": "happy"}, 70), ({"eyes": "half"}, 4), ({}, 40),
    ]),
  "skbd": dict(
    parts={
      "base":  dict(d="M67 67C73 53 90 50 120 50C151 50 169 53 176 70L193 166C199 197 169 197 120 197C70 197 41 195 47 165Z", layer=0),
      "skirt": dict(d="M52 145C58 169 78 174 120 174C162 174 183 168 188 145L189 158C183 181 156 182 120 182C83 182 58 179 51 158Z", layer=1, kind="ink"),
      "key":   dict(d="M69 65C75 53 92 51 120 51C150 51 168 54 174 69L188 141C184 166 158 171 120 171C82 171 55 166 52 141Z", layer=2),
    },
    features=[("key", "eye", (104, 112)), ("key", "eye", (136, 112)), ("key", "mouth", (120, 136)),
              ("key", "shine", (78, 66))],
    seq=[
      ({}, 90), ({"eyes": "half"}, 4), ({"eyes": "shut"}, 6), ({"eyes": "half"}, 4), ({}, 60),
      ({"look": -1}, 60), ({"look": 1}, 60), ({}, 30),
      # two quick key presses, then a happy pop back up
      ({"key": dict(dy=1), "eyes": "squint"}, 6), ({"key": dict(dy=2), "eyes": "shut"}, 10), ({}, 8),
      ({"key": dict(dy=1), "eyes": "squint"}, 6), ({"key": dict(dy=2), "eyes": "shut"}, 10),
      ({"key": dict(dy=-1), "eyes": "happy", "mouth": "smile"}, 8),
      ({"eyes": "happy", "mouth": "smile"}, 80), ({"eyes": "half"}, 4), ({}, 40),
    ]),
  "sbar": dict(
    parts={
      "bar": dict(d="M34 100C45 84 70 82 119 82C166 82 194 85 205 101C217 118 214 137 199 147C186 155 156 158 120 158C81 158 48 156 35 145C23 134 23 116 34 100Z"),
    },
    features=[("bar", "eye", (101, 114)), ("bar", "eye", (139, 114)), ("bar", "mouth", (120, 136)),
              ("bar", "shine", (50, 94))],
    mouth="smile",
    seq=[
      ({}, 90), ({"eyes": "half"}, 4), ({"eyes": "shut"}, 6), ({"eyes": "half"}, 4), ({}, 60),
      ({"look": -1}, 60), ({"look": 1}, 60), ({}, 30),
      # stretch across the screen like a growing bar, then spring back
      ({"bar": dict(sx=1.08, sy=0.95), "eyes": "squint"}, 8),
      ({"bar": dict(sx=1.16, sy=0.9), "eyes": "happy", "mouth": "open"}, 30),
      ({"bar": dict(sx=0.96, sy=1.05), "eyes": "happy"}, 8),
      ({"eyes": "happy"}, 80), ({"eyes": "half"}, 4), ({}, 40),
    ]),
  "sborders": dict(
    parts={
      "ring": dict(d="M77 51C101 45 150 48 169 57C188 66 191 89 194 116C198 146 194 173 176 184C157 196 101 197 76 187C54 178 48 153 46 124C44 94 51 59 77 51ZM83 68C65 74 61 98 63 123C65 148 69 166 83 172C103 180 150 179 167 170C179 162 180 142 177 118C174 94 173 78 160 72C144 65 103 63 83 68Z"),
    },
    features=[("ring", "eye", (104, 116), "fill"), ("ring", "eye", (136, 116), "fill"), ("ring", "shine", (70, 62))],
    seq=[
      ({}, 90), ({"eyes": "half"}, 4), ({"eyes": "shut"}, 6), ({"eyes": "half"}, 4), ({}, 50),
      ({"look": -1}, 60), ({"look": 1}, 60), ({}, 20),
      # border takes focus: flashes bright twice, like the active window
      ({"glow": 1, "eyes": "squint"}, 8), ({}, 6), ({"glow": 1}, 8),
      ({"ring": dict(sx=1.06, sy=1.06), "glow": 1, "eyes": "happy"}, 10),
      ({"eyes": "happy", "glow": 1}, 50), ({"eyes": "happy"}, 50), ({"eyes": "half"}, 4), ({}, 40),
    ]),
}

PARSED = {}

def render(name, state, bg=True, offset=(0, 0)):
    m = MASCOTS[name]
    parts = m["parts"]
    origins = m.get("origins", {})
    if name not in PARSED:
        PARSED[name] = {k: parse_path(p["d"]) for k, p in parts.items()}
    mats = {}
    def world(k):
        if k not in mats:
            local = mat(origin=origins.get(k, (120, 120)), **state.get(k, {}))
            par = parts[k].get("parent")
            mats[k] = mul(world(par), local) if par else local
        return mats[k]
    ox, oy = offset
    grid = [[None] * W for _ in range(H)]   # None | "fill" | "ink"
    for k in sorted(parts, key=lambda k: parts[k].get("layer", 0)):
        inv = inverse(world(k))
        kind = parts[k].get("kind", "fill")
        for r in range(H):
            for c in range(W):
                x, y = apply(inv, (c + 0.5 - ox) * U, (r + 0.5 - oy) * U)
                if inside(PARSED[name][k], x, y):
                    grid[r][c] = kind
    # drop lone rasterisation nubs (cells with at most one filled neighbour)
    for _ in range(2):
        for r in range(H):
            for c in range(W):
                if grid[r][c] == "fill" and sum(
                    0 <= c + dc < W and 0 <= r + dr < H and grid[r + dr][c + dc] == "fill"
                    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))) <= 1:
                    grid[r][c] = None
    fills = {(c, r) for r in range(H) for c in range(W) if grid[r][c] == "fill"}
    px = [[IDX["bg"] if bg else None] * W for _ in range(H)]
    if not fills:
        return px
    top, bot = min(r for _, r in fills), max(r for _, r in fills)
    left, right = min(c for c, _ in fills), max(c for c, _ in fills)
    glow = state.get("glow", 0)
    # ground shadow, two rows under the rest-frame base
    sw = m["_shadow"]
    for x in range(16 - sw, 16 + sw):
        px[m["_ground"]][x] = IDX["shadow"]
    for x in range(16 - sw + 2, 16 + sw - 2):
        px[m["_ground"] + 1][x] = IDX["shadow"]
    for (c, r) in fills:
        t = 0.85 * (r - top) / max(1, bot - top) + 0.15 * (c - left) / max(1, right - left)
        shade = "hi" if t < 0.2 else "lime" if t < 0.68 else "mid"
        if (c + 1, r) not in fills or (c, r + 1) not in fills:
            shade = "dark"
        elif (c - 1, r) not in fills or (c, r - 1) not in fills:
            shade = "hi" if t < 0.5 else shade
        if glow:
            shade = {"dark": "mid", "mid": "lime", "lime": "hi", "hi": "shine"}.get(shade, shade)
        px[r][c] = IDX[shade]
    for r in range(H):
        for c in range(W):
            if grid[r][c] == "ink":
                px[r][c] = IDX["eye"]
    eyes, look = state.get("eyes", "open"), state.get("look", 0)
    mouth = state.get("mouth", m.get("mouth", "flat"))
    for feat in m["features"]:
        part, kind, (fx, fy) = feat[:3]
        wx, wy = apply(world(part), fx, fy)
        ac, ar = round(wx / U + ox), round(wy / U + oy)
        if kind == "eye":
            colour = feat[3] if len(feat) > 3 else "eye"
            for dx, dy in EYE[eyes]:
                cc = ac + dx + look
                if colour == "fill":
                    px[ar + dy][cc] = IDX["hi" if glow else "lime"]
                else:
                    px[ar + dy][cc] = IDX["eye"]
        elif kind == "mouth":
            for dx, dy in MOUTH[mouth]:
                px[ar + dy][ac + dx] = IDX["eye"]
        elif kind == "hole":
            for dx, dy in [(-1, -1), (0, -1), (-1, 0), (0, 0)]:
                if (ac + dx, ar + dy) in fills:
                    px[ar + dy][ac + dx] = IDX["bg"] if bg else None
        elif kind == "shine":
            for dx, dy in [(0, 0), (0, 1), (-1, 2)]:
                if (ac + dx, ar + dy) in fills:
                    px[ar + dy][ac + dx] = IDX["shine"]
    return px

def prepare(name):
    """Centre the rest frame (mascot + shadow) in the grid and size its ground shadow."""
    m = MASCOTS[name]
    m["_shadow"], m["_ground"] = 0, 0
    probe = render(name, {}, bg=False)
    cells = [(c, r) for r in range(H) for c, v in enumerate(probe[r]) if v is not None]
    top, bot = min(r for _, r in cells), max(r for _, r in cells)
    left, right = min(c for c, _ in cells), max(c for c, _ in cells)
    block = bot - top + 1 + 3           # body + gap + shadow
    oy = (H - block) // 2 - top
    ox = round((W - 1) / 2 - (left + right) / 2)
    m["_offset"] = (ox, oy)
    m["_ground"] = bot + oy + 2
    m["_shadow"] = max(4, (right - left + 1) // 2 - 3)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    only = sys.argv[2:] or list(MASCOTS)
    os.makedirs(out, exist_ok=True)
    for name in only:
        prepare(name)
        m = MASCOTS[name]
        frames = [(render(name, k, True, m["_offset"]), d) for k, d in m["seq"]]
        tframes = [(render(name, k, False, m["_offset"]), d) for k, d in m["seq"]]
        write_gif(f"{out}/{name}-avatar.gif", frames, 16, False)
        write_gif(f"{out}/{name}-transparent.gif", tframes, 16, True)
        write_png(f"{out}/{name}-avatar.png", frames[0][0], 16)
        write_png(f"{out}/{name}-transparent.png", tframes[0][0], 16)
        happy = next(f for (f, _), (k, _) in zip(frames, m["seq"]) if k.get("eyes") == "happy")
        write_png(f"{out}/{name}-happy.png", happy, 16)
        print(name, len(frames), "frames")
