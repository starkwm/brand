"""Draw Stark's README banners on a 300 × 130 pixel grid."""
import argparse
from pathlib import Path

from project_mascots import MASCOTS, U, prepare, render
from stark_blob import IDX, ORDER, PAL, frame, write_png

COLOURS = {
    **PAL,
    "rose": (255, 142, 150), "scarlet": (255, 66, 82),
    "crimson": (207, 21, 55), "wine": (136, 14, 46),
    "night": (15, 15, 19), "black": (6, 6, 10),
    "paper": (255, 249, 231), "cream": (248, 234, 203), "edge": (174, 151, 132),
    "slate": (61, 63, 83), "steel": (112, 115, 148),
    "violet": (168, 154, 252), "purple": (111, 96, 191), "lilac": (216, 206, 255),
    "gold": (255, 195, 75), "honey": (208, 132, 45), "lemon": (255, 231, 149),
}

# Thirteen-row capitals. The wider W and M keep their inner strokes open.
LETTERS = {
    "S": """
..#####..
.#######.
#########
###...###
###......
########.
.#######.
.########
......###
###...###
#########
.#######.
..#####..
""",
    "W": """
###.......###
###.......###
###.......###
###.......###
###..###..###
###..###..###
###..###..###
###..###..###
###.#####.###
######.######
.#####.#####.
.#####.#####.
..###...###..
""",
    "M": """
###.....###
####...####
#####.#####
###########
###########
###.###.###
###..#..###
###.....###
###.....###
###.....###
###.....###
###.....###
###.....###
""",
    "T": """
#########
#########
#########
...###...
...###...
...###...
...###...
...###...
...###...
...###...
...###...
...###...
...###...
""",
    "A": """
...###...
..#####..
.#######.
.#######.
###...###
###...###
###...###
#########
#########
#########
###...###
###...###
###...###
""",
    "G": """
..#####..
.#######.
#########
###...###
###......
###......
###.#####
###.#####
###...###
###...###
#########
.#######.
..#####..
""",
    "K": """
###...###
###...###
###..####
###.####.
#######..
######...
#####....
######...
#######..
###.####.
###..####
###...###
###...###
""",
    "B": """
#######..
########.
#########
###...###
###...###
########.
#######..
########.
###...###
###...###
#########
########.
#######..
""",
    "D": """
######...
#######..
########.
###..####
###...###
###...###
###...###
###...###
###...###
###..####
########.
#######..
######...
""",
    "R": """
#######..
########.
#########
###...###
###...###
###...###
#########
########.
#######..
###.####.
###..####
###...###
###...###
""",
    "O": """
..#####..
.#######.
#########
###...###
###...###
###...###
###...###
###...###
###...###
###...###
#########
.#######.
..#####..
""",
    "E": """
#########
#########
#########
###......
###......
########.
########.
########.
###......
###......
#########
#########
#########
""",
    "L": """
###......
###......
###......
###......
###......
###......
###......
###......
###......
###......
#########
#########
#########
""",
    "I": """
#########
#########
#########
...###...
...###...
...###...
...###...
...###...
...###...
...###...
#########
#########
#########
""",
    "H": """
###...###
###...###
###...###
###...###
###...###
#########
#########
#########
###...###
###...###
###...###
###...###
###...###
""",
    "F": """
#########
#########
#########
###......
###......
######...
######...
######...
###......
###......
###......
###......
###......
""",
    "C": """
.#######.
#########
#########
###...###
###......
###......
###......
###......
###......
###...###
#########
#########
.#######.
""",
    "P": """
#######..
########.
#########
###...###
###...###
###...###
#########
########.
#######..
###......
###......
###......
###......
""",
    "U": """
###...###
###...###
###...###
###...###
###...###
###...###
###...###
###...###
###...###
###...###
#########
.#######.
..#####..
""",
    "N": """
###...###
####..###
#####.###
#####.###
#########
#########
###.#####
###.#####
###..####
###...###
###...###
###...###
###...###
""",
    "Y": """
###...###
###...###
###...###
###...###
.###.###.
.#######.
..#####..
...###...
...###...
...###...
...###...
...###...
...###...
""",
}


def box(px, x, y, w, h, colour, cut=0):
    """Fill a rectangle with optional stepped corners."""
    for i in range(h):
        inset = max(0, cut - i, cut - (h - i - 1))
        px[y + i][x + inset:x + w - inset] = [colour] * (w - 2 * inset)


def stamp(px, x, y, rows, colour, scale=1):
    for j, row in enumerate(rows.split()):
        for i, cell in enumerate(row):
            if cell == '#':
                box(px, x + i * scale, y + j * scale, scale, scale, colour)


def title(px, name):
    if "-" in name:
        project, suffix = name.split("-", 1)
        word(px, project, 2, 1.5, 21)
        sx, sy = {
            "blood": (3, 2.5), "configuration": (1.15, 1.75),
            "ipc": (4, 2.5), "skylight": (2, 2.5),
        }[suffix]
        word(px, suffix, sx, sy, 55)
        return
    sx, sy = {"swm": (4.5, 4), "stags": (3, 3.5), "sborders": (2, 3)}.get(name, (4, 4))
    word(px, name, sx, sy, 48)


def word(px, name, sx, sy, centre_y):
    glyphs = [LETTERS[letter].split() for letter in name.upper()]
    width = sum(len(rows[0]) + 2 for rows in glyphs) - 2
    x, y = 201 - round(width * sx / 2), centre_y - round(6.5 * sy)
    for rows in glyphs:
        for j, row in enumerate(rows):
            top, bottom = round(j * sy), round((j + 1) * sy)
            for i, cell in enumerate(row):
                if cell == '#':
                    left = round(x + i * sx)
                    w = round(x + (i + 1) * sx) - left
                    box(px, left, y + top, w, bottom - top + 5, "black")
                    box(px, left, y + top, w, bottom - top + 3, "edge")
                    box(px, left, y + top, w, bottom - top, "paper" if j < 10 else "cream")
        x += (len(rows[0]) + 2) * sx


def sparkle(px, x, y, colour, size=1):
    stamp(px, x, y, "...#... ...#... ..###.. ####### ..###.. ...#... ...#...", colour, size)


def mascot(px, name):
    if name == "stark":
        grid = frame(bg=False, shadow=0)
        for row in grid[16:19]:
            row[17:19] = [IDX["lime"]] * 2
        draw_grid(px, grid, 4, (13, 17), (18, 17), "eye")
        return

    prepare(name)
    m = MASCOTS[name]
    ox, oy = m["_offset"]
    grid = render(name, {"mouth": "smile"}, False, (ox, oy))
    # Give the avatar a wink like the other README mascots.
    eyes = [pos for _, kind, pos, *_ in m["features"] if kind == "eye"]
    (lx, ly), (rx, ry) = [(round(x / U + ox), round(y / U + oy)) for x, y in eyes]
    for j in range(ry - 1, ry + 2):
        grid[j][rx - 1:rx + 1] = [grid[j][rx + 1]] * 2

    ink = "lime" if name == "sborders" else "eye"
    draw_grid(px, grid, 3.5 if name == "sbar" else 4, (lx, ly), (rx, ry), ink)


def draw_grid(px, grid, scale, left_eye, right_eye, ink):
    lx, ly = left_eye
    rx, ry = right_eye

    def left(i):
        return 56 + round((i - 16) * scale)

    def top(j):
        return 64 + round((j - 16) * scale)

    box(px, 25, 93 if scale == 3.5 else 108, 62, 7, "black", 3)
    for j, row in enumerate(grid):
        for i, index in enumerate(row):
            if index is not None and index != IDX["shadow"]:
                box(px, left(i), top(j), left(i + 1) - left(i), top(j + 1) - top(j), ORDER[index])

    stamp(px, left(rx) - 4, top(ry) - 2, ".###. ##### #...#", ink, 2)
    box(px, left(lx) - 2, top(ly) - 2, 2, 2, "shine")

    sparkle(px, 6, 12, "gold", 2)
    sparkle(px, 94, 88, "lemon", 2)
    sparkle(px, 99, 30, "paper")
    sparkle(px, 6, 79, "violet")
    box(px, 27, 9, 3, 3, "paper")
    box(px, 105, 79, 3, 3, "violet")


def window(px, x, y, w, h, tint, rim):
    box(px, x, y, w, h, rim, 2)
    box(px, x + 2, y + 2, w - 4, h - 4, tint)
    box(px, x + 2, y + 5, w - 4, 1, rim)
    for i in (3, 6, 9):
        box(px, x + i, y + 2, 2, 2, rim)


def tiling(px):
    window(px, 118, 83, 35, 23, "violet", "purple")
    window(px, 132, 90, 35, 23, "lilac", "purple")
    for i in range(6):
        box(px, 176 + 8 * i, 96, 5, 3, "gold")
    stamp(px, 216, 91, "#... ##.. .##. ..## .##. ##.. #...", "gold", 2)
    window(px, 233, 82, 25, 30, "lime", "dark")
    window(px, 260, 82, 25, 14, "violet", "purple")
    window(px, 260, 98, 25, 14, "gold", "honey")


def cursor(px, x, y):
    rows = "#....... ##...... ###..... ####.... #####... ######.. #######. ######## ###..... #.##.... ...##... ...##..."
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2):
            stamp(px, x + dx, y + dy, rows, "night", 2)
    stamp(px, x, y, rows, "paper", 2)


def tagging(px, offset=0):
    digits = [".##.. ###.. .##.. .##.. .##.. .##.. #####",
              "####. ##### ...## .###. ##... ##### #####",
              "####. ##### ...## .###. ...## ##### ####."]
    for i, digit in enumerate(digits):
        x = 126 + i * 55
        y = offset + (81 if i == 1 else 85)
        tint, rim = ("lime", "dark") if i == 1 else ("violet", "purple")
        for j in range(23):
            inset = abs(11 - j)
            width = 39 - inset - max(0, 2 - j, j - 20)
            box(px, x + inset, y + j, width, 1, rim)
            box(px, x + inset, y + j - 3, width, 1, tint)
        box(px, x + 8, y + 5, 6, 6, "night", 1)
        stamp(px, x + 20, y + 1, digit, "night", 2)
    cursor(px, 215, 96 + offset // 2)


COMMAND = ".##...##. #..#.#..# #..#.#..# .#######. ...#.#... .#######. #..#.#..# #..#.#..# .##...##."
SHIFT = "....#.... ...###... ..#####.. .#######. ######### ..#####.. ..#####.. ..#####.. ..#####.."


def shortcuts(px, offset=0):
    keys = [COMMAND, SHIFT, "##...### ##..###. ##.###.. #####... ####.... #####... ##.###.. ##..###. ##...###"]
    for i, key in enumerate(keys):
        x, y = 124 + 60 * i, offset + (82 if i != 2 else 86)
        box(px, x, y, 34, 114 + offset - y, "dark" if i == 2 else "purple", 4)
        box(px, x, y, 34, 26, "hi" if i == 2 else "lilac", 4)
        box(px, x, y + 2, 34, 24, "lime" if i == 2 else "violet", 4)
        stamp(px, x + 8, y + 4, key, "night", 2)
        if i < 2:
            stamp(px, x + 42, 91 + offset, ".#. ### .#.", "gold", 3)


def status(px, offset=0):
    y = 86 + offset
    box(px, 117, y, 168, 25, "slate", 5)
    box(px, 121, y + 4, 26, 17, "lime", 3)
    stamp(px, 129, y + 7, "#.... .#... ..#.. .#... #..##", "night", 2)
    for i, height in enumerate([4, 8, 6, 12, 9, 15, 11, 6, 10, 4]):
        box(px, 155 + 4 * i, y + 20 - height, 2, height, "violet")
    stamp(px, 206, y + 5, "...#####... .#########. ##.......## ....###.... ..#######.. ..#.....#.. .....#..... ....###.... .....#.....", "paper", 2)
    box(px, 236, y + 6, 25, 13, "paper", 1)
    box(px, 238, y + 8, 21, 9, "slate")
    box(px, 262, y + 10, 2, 5, "paper")
    box(px, 239, y + 9, 16, 7, "lime")
    box(px, 271, y + 9, 7, 7, "gold", 2)


def borders(px, compact=False):
    # Leave room for the second line of lettering on the Blood banner.
    y, height = (89, 34) if compact else (75, 40)
    side_y, side_height = (94, 24) if compact else (81, 28)
    for x in (123, 226):
        window(px, x, side_y, 53, side_height, "slate", "steel")
        for j, length in enumerate((26, 16, 21)):
            box(px, x + 10, side_y + side_height // 2 - 4 + 5 * j, length, 2, "steel")
    box(px, 169, y, 64, height, "lime", 4)
    box(px, 172, y + 3, 58, height - 6, "night", 2)
    window(px, 174, y + 5, 54, height - 10, "slate", "violet")
    stamp(px, 181, 103 if compact else 91, "#.... .#... ..#.. .#... #..##", "hi", 2)
    cursor(px, 224, 99 if compact else 98)


def blood_theme(px):
    # Replace lime accents on the mascot and illustration, then tint BLOOD.
    tint = {"hi": "rose", "lime": "scarlet", "mid": "crimson", "dark": "wine"}
    for row in px:
        row[:] = [tint.get(c, c) for c in row]
    lettering = {"paper": "scarlet", "cream": "crimson", "edge": "wine"}
    for row in px[39:77]:
        row[120:] = [lettering.get(c, c) for c in row[120:]]

    for x, length in ((128, 11), (140, 5), (173, 7), (231, 12), (264, 6)):
        box(px, x, 71, 4, length, "crimson", 1)
        box(px, x - 1, 70 + length, 6, 6, "wine", 2)
        box(px, x, 70 + length, 4, 4, "crimson", 1)


def tags_blood(px):
    tagging(px, offset=7)
    blood_theme(px)


def keyboard_blood(px):
    shortcuts(px, offset=9)
    blood_theme(px)


def status_blood(px):
    status(px, offset=7)
    blood_theme(px)


def borders_blood(px):
    borders(px, compact=True)
    blood_theme(px)


def blood(px):
    blood_theme(px)
    # A pulse on either side of a glossy drop.
    for x in (122, 222):
        box(px, x, 103, 17, 3, "scarlet")
        for i, y in enumerate((101, 98, 95, 92, 95, 98, 101, 104, 107, 110, 107, 104)):
            box(px, x + 16 + 2 * i, y, 3, 5, "scarlet")
        box(px, x + 40, 103, 18, 3, "scarlet")
    for i, radius in enumerate((1, 1, 2, 3, 4, 5, 6, 7, 7, 7, 6, 5, 3)):
        y = 81 + 3 * i
        box(px, 201 - 2 * radius, y, 4 * radius, 3, "wine")
        box(px, 201 - 2 * radius, y, 4 * radius - 2, 3, "crimson" if i >= 10 else "scarlet")
    stamp(px, 190, 96, "..# .#. #.. #..", "paper", 3)


def configuration(px):
    for i, (offset, colour) in enumerate(((32, "violet"), (97, "lime"), (62, "gold"))):
        y = 84 + 13 * i
        box(px, 130, y, 142, 4, "slate", 1)
        box(px, 130, y, offset, 4, colour, 1)
        box(px, 124 + offset, y - 4, 12, 12, colour, 2)
        box(px, 128 + offset, y, 4, 4, "night")
    cursor(px, 231, 100)


def messaging(px):
    for x, colour, tail in ((124, "violet", 131), (236, "lime", 259)):
        box(px, x, 83, 42, 25, colour, 4)
        stamp(px, tail, 108, "### ##. #..", colour, 3)
        for i in range(3):
            box(px, x + 10 + 9 * i, 93, 5, 5, "night")
    for i in range(6):
        box(px, 175 + 7 * i, 89, 4, 3, "gold")
        box(px, 188 + 7 * i, 102, 4, 3, "gold")
    stamp(px, 218, 85, "#.. ##. .## ##. #..", "gold", 2)
    stamp(px, 172, 98, "..# .## ##. .## ..#", "gold", 2)


def spaces(px):
    for i in range(3):
        x = 121 + 55 * i
        box(px, x, 82, 50, 31, "lime" if i == 1 else "steel", 3)
        box(px, x + 2, 84, 46, 27, "slate", 2)
    window(px, 127, 88, 27, 17, "violet", "purple")
    window(px, 139, 93, 26, 15, "lilac", "purple")
    window(px, 182, 88, 38, 19, "lime", "dark")
    window(px, 237, 88, 18, 19, "gold", "honey")
    window(px, 257, 88, 18, 19, "violet", "purple")
    cursor(px, 211, 99)


SCENES = {
    "swm": tiling, "stags": tagging, "skbd": shortcuts, "sbar": status, "sborders": borders,
    "stags-blood": tags_blood, "skbd-blood": keyboard_blood, "sbar-blood": status_blood,
    "sborders-blood": borders_blood, "stark-blood": blood,
    "stark-configuration": configuration,
    "stark-ipc": messaging, "stark-skylight": spaces,
}


def banner(name):
    px = [["night"] * 300 for _ in range(130)]
    mascot(px, name.split("-", 1)[0])
    title(px, name)
    SCENES[name](px)
    return px


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="?", default=Path("."))
    parser.add_argument("projects", nargs="*")
    args = parser.parse_args()
    for name in args.projects:
        if name not in SCENES:
            parser.error(f"unknown project: {name}")
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.projects or SCENES:
        write_png(args.out / f"{name}-banner.png", banner(name), 4, COLOURS)
