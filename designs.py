"""Design-Katalog: 30+ Animationen und 30+ Text/Symbol-Karten fuer 44x11 LEDs.

Jede Animation ist eine Liste von Frames, jeder Frame eine Menge von (x, y).
`python designs.py` prueft alles und schreibt catalog-sheet.png zum Anschauen.
"""
import math
import random

from make_gfx import W, H, stamp, rocket, life, matrix, monster, hex_sign, image, big

ANIMS, CARDS = {}, {}  # id -> (Name, frames, Standard-Tempo)


def anim(name, speed=5):
    def register(fn):
        ANIMS[fn.__name__] = (name, [{(x, y) for x, y in f if 0 <= x < W and 0 <= y < H} for f in fn()], speed)
        return fn
    return register


def sprite(px, art, x, y):
    stamp(px, art, int(x), int(y))


def line(px, x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(int(n) + 1):
        px.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))


# ---------------------------------------------------------------- Animationen

for _fn, _name, _speed in ((rocket, "CCC-Rakete (Fairydust)", 5), (matrix, "Matrix-Regen", 6),
                           (life, "Game of Life", 4), (monster, "Byte-Monster", 3)):
    anim(_name, _speed)(_fn)

MUNCH_OPEN = "..#####.. .#######. ###.##### ######... ####..... ######... ######### .#######. ..#####.."
MUNCH_SHUT = "..#####.. .#######. ###.##### ######### ##....... ######### ######### .#######. ..#####.."
GHOSTS = ("..###.. .#####. #.###.# #.###.# ####### ####### ####### #.#.#.#",
          "..###.. .#####. #.###.# #.###.# ####### ####### ####### .#.#.#.")
INVADER = ("#.....# .#...#. .#####. ##.#.## ####### .#.#.#.", ".#...#. #.#.#.# .#####. ##.#.## ####### #.....#")


@anim("Punktefresser", 5)
def muncher():
    for f in range(16):
        px = {(x, 5) for x in range(12, 48) if (x + f) % 4 == 0}
        sprite(px, MUNCH_OPEN if f % 4 < 2 else MUNCH_SHUT, 2, 1)
        yield px


@anim("Geisterjagd", 6)
def chase():
    for f in range(16):
        x, px = f * 4 - 8, set()
        sprite(px, GHOSTS[f // 2 % 2], (x - 12) % 64 - 10, 2)
        sprite(px, MUNCH_OPEN if f % 2 else MUNCH_SHUT, x % 64 - 10, 1)
        yield px


@anim("Pong", 6)
def pong():
    for f in range(16):
        t = f if f < 8 else 16 - f
        bx, by = 2 + t * 39 // 8, 1 + (t if t < 5 else 10 - t) * 2
        px = {(bx, by), (bx, by + 1)}
        for x, p in ((0, by if f < 8 else 4), (43, by if f >= 8 else 4)):
            px |= {(x, y) for y in range(p - 1, p + 3)}
        yield px | {(22, y) for y in range(0, H, 2)}


@anim("Blockstapler", 5)
def blocks():
    base = {(x, y) for x in range(14, 30) for y in (9, 10) if x not in (20, 21)}
    for f in range(12):
        px = set(base)
        sprite(px, "## ## ## ##" if f < 9 else "", 20, min(f, 7))
        if f >= 9:
            px = base | {(x, y) for x in (20, 21) for y in range(7, 11)}
            if f == 10:
                px = {p for p in px if p[1] < 9}
            if f == 11:
                px = {(x, y + 2) for x, y in px if y < 9}
        yield px


@anim("Snake", 6)
def snake():
    path = [(x, 2) for x in range(2, 40)] + [(40, y) for y in range(2, 9)] + \
           [(x, 8) for x in range(39, 1, -1)] + [(2, y) for y in range(7, 2, -1)]
    for f in range(16):
        head = f * len(path) // 16
        px = {path[(head - i) % len(path)] for i in range(22)}
        yield px | {(22, 5), (23, 5)}


@anim("Mauerbrecher", 5)
def breakout():
    bricks = [{(x, y), (x + 1, y), (x + 2, y)} for y in (0, 2) for x in range(0, 44, 4)]
    for f in range(12):
        bx, by = 6 + f * 3, 9 - f if f < 6 else f - 3
        for i, b in enumerate(bricks):
            if b and (bx, by - 1) in b:
                bricks[i] = set()
        px = set().union(*bricks)
        yield px | {(bx, by)} | {(x, 10) for x in range(bx - 3, bx + 4)}


@anim("Sternenfeld", 6)
def stars():
    rnd = random.Random(7)
    pts = [(rnd.randrange(48), rnd.randrange(H), rnd.choice((3, 3, 6))) for _ in range(26)]
    for f in range(16):
        px = set()
        for x, y, v in pts:
            for i in range(v // 3):
                px.add(((x - f * v) % 48 + i, y))
        yield px


@anim("Equalizer", 6)
def equalizer():
    for f in range(12):
        px = set()
        for i in range(11):
            h = 1 + int(4.9 * (1 + math.sin(2 * math.pi * (f / 12 * (1 + i % 3) + i * 0.37))))
            px |= {(i * 4 + dx, 10 - y) for dx in range(3) for y in range(h)}
        yield px


@anim("Oszilloskop", 6)
def scope():
    for f in range(12):
        px = {(x, 5) for x in range(0, 44, 4)}
        ys = [round(5 + 4.6 * math.sin((x + f * 2) * math.pi / 12)) for x in range(W)]
        for x in range(1, W):
            line(px, x - 1, ys[x - 1], x, ys[x])
        yield px


@anim("Radar", 5)
def radar():
    blips = {(31, 3): 1, (14, 7): 9, (28, 8): 4}
    for f in range(12):
        a, px = f * math.pi / 6, {(22, 5)}
        px |= {(round(22 + 5 * math.cos(i / 6)), round(5 + 5 * math.sin(i / 6))) for i in range(38)}
        line(px, 22, 5, round(22 + 5 * math.cos(a)), round(5 + 5 * math.sin(a)))
        px |= {p for p, t in blips.items() if (f - t) % 12 < 5}
        yield px


@anim("DNA-Helix", 5)
def dna():
    for f in range(12):
        px = set()
        for x in range(W):
            a = (x + f * 2) * math.pi / 12
            y1, y2 = round(5 + 4.6 * math.sin(a)), round(5 - 4.6 * math.sin(a))
            px |= {(x, y1), (x, y2)}
            if (x + f * 2) % 4 == 0:
                px |= {(x, y) for y in range(min(y1, y2), max(y1, y2), 2)}
        yield px


@anim("Ladebalken 99%", 4)
def loading():
    for f, w in enumerate((2, 8, 14, 19, 25, 29, 33, 35, 36, 36, 36, 36)):
        px = {(x, y) for x in range(2, 42) for y in (2, 8)} | {(x, y) for x in (2, 41) for y in range(2, 9)}
        px |= {(x, y) for x in range(4, 4 + w) for y in range(4, 7)}
        yield px


@anim("Spinner", 5)
def spinner():
    for f in range(8):
        px = set()
        for cx in (8, 22, 36):
            for i in range(4):
                a = (f - i) * math.pi / 4 + cx
                x, y = round(cx + 4.4 * math.cos(a)), round(5 + 4.4 * math.sin(a))
                px |= {(x, y)} | ({(x + 1, y), (x, y + 1)} if i == 0 else set())
        yield px


@anim("Feuerwerk", 5)
def fireworks():
    for f in range(16):
        px = set()
        for cx, cy, start in ((9, 4, 0), (24, 5, 5), (36, 3, 10)):
            t = (f - start) % 16
            if t < 3:
                px |= {(cx, 10 - t * (10 - cy) // 3), (cx, 11 - t * (10 - cy) // 3)}
            elif t < 9:
                r = t - 2
                px |= {(round(cx + r * math.cos(i * math.pi / 5)), round(cy + r * math.sin(i * math.pi / 5) + (t > 6)))
                       for i in range(10)}
        yield px


@anim("Herzschlag", 4)
def heart():
    small = "......... ..#...#.. .###.###. .#######. ..#####.. ...###... ....#...."
    large = ".###.###. ######### ######### ######### .#######. ..#####.. ...###... ....#...."
    for f in range(8):
        px = set()
        for x in (3, 18, 33):
            sprite(px, large if f in (0, 2) else small, x, 1)
        yield px


@anim("EKG", 6)
def ecg():
    wave = [5] * 6 + [4, 5, 7, 0, 10, 5, 5, 3, 3, 5] + [5] * 8
    ys = (wave * 3)[:48]
    for f in range(12):
        px = set()
        for x in range(1, W):
            i = (x + f * 4) % 48
            line(px, x - 1, ys[i - 1], x, ys[i])
        yield px


@anim("Schloss knacken", 3)
def unlock():
    body = "######### ######### ####.#### ####.#### ######### #########"
    for f in range(12):
        px = set()
        lift = 0 if f < 6 else min(f - 5, 2)
        sprite(px, ".###. #...# #...#", 19, 2 - lift)
        if f < 6:
            px |= {(19, 5 - lift), (23, 4), (19, 4)}
        sprite(px, body, 17, 5)
        if f < 6:
            sprite(px, "##### ....# ....#", 1 + f * 2, 6)
        if f >= 8:
            for x in (4, 34):
                sprite(px, "....# ...## #.##. ###.. .#...", x, 3)
        yield px


@anim("WLAN", 4)
def wifi():
    arcs = ("...........", "....###....", "..##...##..")
    for f in range(8):
        px = {(x, y) for x in (21, 22) for y in (9, 10)}
        for i in range(1, 5):
            if i <= f % 5:
                r = i * 2.4
                px |= {(round(21.5 + r * math.sin(a / 20)), round(10 - r * math.cos(a / 20))) for a in range(-18, 19)}
        yield px


@anim("Satellit", 5)
def satellite():
    for f in range(16):
        px = set()
        sprite(px, "..###.. .#####. ####### .#####. ..###..", 18, 3)
        a = f * math.pi / 8
        x, y = round(21 + 18 * math.cos(a)), round(5 + 4 * math.sin(a))
        sprite(px, "#.# ### #.#", x - 1, y - 1)
        px |= {(round(21 + 18 * math.cos(a - i / 4)), round(5 + 4 * math.sin(a - i / 4))) for i in (2, 3, 4)}
        yield px


@anim("Kaffee", 4)
def coffee():
    cup = "########... ########### ########..# ########### ########... .######...."
    for f in range(8):
        px = set()
        sprite(px, cup, 17, 5)
        for x in (19, 22, 25):
            px |= {(x + round(math.sin((y + f) * math.pi / 2)), 4 - y) for y in range(4) if (y - f + x) % 4}
        yield px


@anim("Loetkolben", 4)
def solder():
    for f in range(8):
        px = {(x, 10) for x in range(6, 38)} | {(x, 9) for x in (14, 15, 22, 23, 30, 31)}
        line(px, 23, 8, 34, 0)
        line(px, 25, 8, 36, 0)
        px |= {(22, 9 - (f % 2))}
        for i in range(3):
            y = 7 - (f + i * 3) % 8
            px.add((20 - round(math.sin(y + i)) - i, y))
        yield px


@anim("Binaerzaehler", 4)
def counter():
    for f in range(16):
        px = set()
        for bit in range(6):
            x = 36 - bit * 7
            on = (f * 3 + 9) >> bit & 1
            sprite(px, "###### ###### ###### ###### ######" if on else "###### #....# #....# #....# ######", x, 3)
        yield px


@anim("Bubblesort", 6)
def bubblesort():
    a = [6, 2, 9, 4, 10, 1, 7, 3, 8, 5]
    steps = [(list(a), -1)]
    for n in range(len(a) - 1, 0, -1):
        for i in range(n):
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                steps.append((list(a), i))
    for f in range(16):
        vals, i = steps[f * (len(steps) - 1) // 13] if f < 14 else steps[-1]
        yield {(2 + j * 4 + dx, 10 - y) for j, v in enumerate(vals) for dx in range(3) for y in range(v)
               if dx == 1 or y == v - 1 or j in (i, i + 1) and i >= 0}


@anim("Ringe", 5)
def ripple():
    for f in range(8):
        yield {(x, y) for x in range(W) for y in range(H) if int(math.hypot(x - 21.5, y - 5) - f) % 8 < 2}


@anim("UFO", 4)
def ufo():
    for f in range(16):
        x = 16 + round(10 * math.sin(f * math.pi / 8))
        px = {(3, 1), (40, 3), (8, 7)}
        sprite(px, "....###.... ...#...#... .#########. ##.##.##.## .#########.", x, 0)
        for y in range(5, 11, 1):
            w = y - 3
            px |= {(x + 5 - w, y), (x + 5 + w, y)}
            if (y - f) % 3 == 0:
                px |= {(x + 5 + dx, y) for dx in range(-w + 2, w - 1, 2)}
        yield px


@anim("Regel 30", 4)
def rule30():
    row, rows = {22}, []
    for _ in range(27):
        rows.append(row)
        row = {x for x in range(W) if 30 >> (((x - 1) in row) * 4 + (x in row) * 2 + ((x + 1) in row)) & 1}
    for f in range(16):
        yield {(x, y) for y in range(H) for x in rows[f + y]}


@anim("Tunnel", 6)
def tunnel():
    for f in range(8):
        yield {(x, y) for x in range(W) for y in range(H) if (max(abs(x - 21.5) / 4, abs(y - 5)) * 2 - f) % 8 < 2
               and (abs(x - 21.5) / 4 > abs(y - 5) or int(abs(x - 21.5)) % 2 == 0)}


@anim("Gewitter-Cloud", 5)
def storm():
    cloud = "........#####........ ....###########...... ..################... #################### .##################."
    rnd = random.Random(3)
    drops = [(x, rnd.randrange(5)) for x in range(12, 32, 3)]
    for f in range(10):
        px = set()
        sprite(px, cloud, 12, 0)
        px |= {(x - (o + f) % 5 // 2, 6 + (o + f) % 5) for x, o in drops}
        if f in (6, 7):
            for x, y in ((22, 5), (21, 6), (20, 7), (22, 7), (23, 7), (21, 8), (20, 9), (19, 10)):
                px.add((x, y))
        yield px


@anim("Scanner", 6)
def scanner():
    for f in range(12):
        t = f if f <= 6 else 12 - f
        x = t * 6
        yield {(x + dx, y) for dx in range(8) for y in range(3, 8)} | \
              {(i, 5) for i in range(0, 44, 2)}


@anim("Langtons Ameise", 6)
def ant():
    black, x, y, d, frames = set(), 22, 5, 0, []
    for step in range(16 * 14):
        d = (d + (-1 if (x, y) in black else 1)) % 4
        black ^= {(x, y)}
        x, y = (x + (0, 1, 0, -1)[d]) % W, (y + (-1, 0, 1, 0)[d]) % H
        if step % 14 == 13:
            frames.append(set(black) | {(x, y)})
    return frames


@anim("Roboter", 4)
def robot():
    top = "...#... .#####. #.....# #.#.#.# #.....# .#####. #######"
    legs = (".#...#. ##...##", "..#.#.. .##.##.")
    for f in range(16):
        px = set()
        sprite(px, top + " " + legs[f % 2], f * 4 - 8, 1)
        px |= {(x, 10) for x in range(0, 44, 3)}
        yield px


@anim("Diskette", 4)
def floppy():
    for f in range(8):
        px = set()
        sprite(px, "########## #.####.#.# #.####.### #........# #.######.# #.#....#.# #.######.# #.#....#.# #.######.# ##########",
               3 + 0, 0)
        for i, x in enumerate(range(18, 42, 4)):
            if i <= f:
                px |= {(x + dx, y) for dx in range(3) for y in range(4, 7)}
        yield px


@anim("Warp", 7)
def warp():
    rnd = random.Random(11)
    rays = [(rnd.uniform(0, 2 * math.pi), rnd.randrange(8)) for _ in range(22)]
    for f in range(8):
        px = set()
        for a, o in rays:
            r = (o + f) % 8
            for i in range(1 + r // 3):
                px.add((round(21.5 + (r + i) * 3.2 * math.cos(a)), round(5 + (r + i) * 0.9 * math.sin(a))))
        yield px


@anim("Invasion", 4)
def invasion():
    for f in range(12):
        px = set()
        dx = f if f < 6 else 12 - f
        for i in range(4):
            sprite(px, INVADER[f % 2], i * 10 + dx, 0)
        px |= {(21, 9 - f % 4), (21, 8 - f % 4)} | {(x, 10) for x in range(19, 24)}
        yield px


# ---------------------------------------------------------------- Karten

GLYPHS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", """
010101111101101 110101110101110 011100100100011 110101101101110 111100110100111 111100110100100
011100101101011 101101111101101 111010010010111 001001001101010 101101110101101 100100100100111
101111111101101 101111111111101 010101101101010 110101110100100 010101101111011 110101110101101
011100010001110 111010010010010 101101101101111 101101101101010 101101111111101 101101010101101
101101010010010 111001010100111
111101101101111 010110010010111 110001010100111 110001010001110 101101111001001
111100110001110 011100111101111 111001010010010 111101111101111 111101111001110""".split()))
WIDE = {"M": "1000111011101011000110001", "W": "1000110001101011010101010", "N": "10011101101110011001"}
GLYPHS.update(WIDE)
NARROW = {".": "00001", "!": "11101", ":": "01010", "'": "11000", " ": "00000"}
GLYPHS.update({"-": "000000111000000", "$": "011110010011110", "_": "000000000000111",
               "/": "001001010100100", "|": "111111111111111", "?": "111001010000010",
               "%": "101001010100101", "<": "001010100010001", ">": "100010001010100", "#": "101111101111101"})
GLYPHS.update(NARROW)


def glyph_width(c):
    return 1 if c in NARROW else len(GLYPHS[c]) // 5 if c in WIDE else 3


def text_width(s):
    return sum(glyph_width(c) + 1 for c in s) - 1


def write(px, s, x, y):
    for c in s:
        w = glyph_width(c)
        for i, bit in enumerate(GLYPHS[c][:w * 5]):
            if bit == "1":
                px.add((x + i % w, y + i // w))
        x += w + 1


ICONS = {
    "rocket": "....#.... ...###... ..#.#.#.. ..##.##.. ..#####.. ..#####.. .##.#.##. ##..#..## ....#.... ...#.#...",
    "heart": ".##...##. ####.#### ######### ######### .#######. ..#####.. ...###... ....#....",
    "muncher": MUNCH_OPEN,
    "ghost": GHOSTS[0],
    "rain": "#..#..#.. #..#....# ...#..#.# .#....#.. .#..#.... .#..#..#. ....#..#. #.#....#. #.#..#...",
    "skull": "..#####.. .#######. ##..#..## ##..#..## ######### .###.###. ..#####.. ..#.#.#..",
    "lock": "..#####.. ..#...#.. ..#...#.. ######### ######### ####.#### ####.#### #########",
    "eye": "#.......... .#.#####... ..##...##.. .#..###..#. #...###...# .#..###..#. ..##...##.. ...#####.#. ..........#",
    "key": ".###..... #...#.... #...##### #...#.#.# .###.....",
    "cup": "..#.#.#.. ..#.#.#.. ......... #######.. #########  #######.# ######### #######.. .#####...",
    "bottle": "..###.. ..###.. ..#.#.. .#...#. #.....# #.###.# #.###.# #.....# #######",
    "iron": "......## .....### ....###. ...###.. ..##.... .##..... #.......",
    "bug": ".#.....#. ..#...#.. ...###... #.#####.# .###.###. ..##.##.. ####.#### ..##.##.. .#.###.#.",
    "wifi": "..#####.. .#.....#. #..###..# ..#...#.. ....#.... ...###... ....#....",
    "phone": "......# ......# ####### #.....# #.###.# #.....# #.#.#.# #.#.#.# #######",
    "floppy": "######## #.###.## #.###..# #......# #.####.# #.#..#.# #.####.# ########",
    "robot": "....#.... .#######. .#.....#. ##.#.#.## ##.....## .#.###.#. .#######. ..#...#..",
    "alien": "..#####.. .#######. #..###..# #...#...# ##.###.## .#######. ..#.#.#.. ...###...",
    "gear": "...###... .#.###.#. .#######. ###...### ###...### .#######. .#.###.#. ...###...",
    "term": "########### #.........# #.#.......# #..#......# #...#.....# #..#......# #.#..####.# #.........# ###########",
    "moon": "...###... .###..... ###...... ###...... ###...... ####..... .#####.#. ...####..",
    "face": "..#####.. .#.....#. #.#...#.# #.......# #.#...#.# #..###..# .#.....#. ..#####..",
    "cloud": "....###.... ..##...#... .#......##. #.........# #.........# .#########.",
    "penguin": "..###.. .#####. .#.#.#. .##.##. ##...## #.....# #.....# .#...#. ###.###",
    "cat": "#.....# ##...## ####### #.###.# ####### ##.#.## .#####. ..###..",
    "bolt": "....### ...###. ..###.. .###### ...###. ..###.. .##.... .#.....",
    "star": "....#.... ....#.... ...###... ######### .#######. ..#####.. ..##.##.. .##...##.",
    "bomb": "......#.# .....#.#. ....#...# ..###.... .#####... ##.####.. #.#####.. #######.. .#####... ..###....",
}


def card(key, name, icon, top, bottom=""):
    """Symbol links, ein oder zwei Zeilen 3x5-Text rechts davon (mittig)."""
    px = set()
    iw, ih = 0, 0
    if icon:
        rows = ICONS[icon].split()
        iw, ih = max(map(len, rows)), len(rows)
    lines = [t for t in (top, bottom) if t]
    tw = max((text_width(t) for t in lines), default=0)
    gap = 2 if icon and lines else 0
    assert iw + gap + tw <= W, (key, iw + gap + tw)
    left = (W - iw - gap - tw) // 2
    if icon:
        stamp(px, ICONS[icon], left, (H - ih) // 2)
    for i, t in enumerate(lines):
        write(px, t, left + iw + gap + (tw - text_width(t)) // 2, 3 if len(lines) == 1 else i * 6)
    CARDS[key] = (name, [px], 4)


for _c in (
        ("c40c3", "Rakete 40C3", "rocket", "HELLO", "40C3"), ("love", "Herz CCC", "heart", "I LOVE", "CCC"),
        ("nom", "Punktefresser NOM", "muncher", "NOM", "NOM"), ("cmatrix", "Matrix", "rain", "MATRIX"),
        ("sudo", "sudo rm -rf", "skull", "SUDO", "RM -RF"), ("encrypt", "Encrypt all", "lock", "ENCRYPT", "ALL"),
        ("watch", "No surveillance", "eye", "NO", "SPYING"), ("pgp", "PGP Party", "key", "PGP", "PARTY"),
        ("caffeine", "Coffee or die", "cup", "COFFEE", "OR DIE"), ("mate", "Club Mate", "bottle", "CLUB", "MATE"),
        ("solderon", "Solder on", "iron", "SOLDER", "ON"), ("notabug", "Not a bug", "bug", "NOT A", "BUG"),
        ("freewifi", "Free WiFi?", "wifi", "FREE", "WIFI?"), ("callme", "Call me (DECT)", "phone", "CALL", "DECT"),
        ("saveme", "Save me", "floppy", "SAVE", "ME"), ("localhost", "127.0.0.1", "ghost", "127.0.0.1", "HOME"),
        ("beep", "Beep boop", "robot", "BEEP", "BOOP"), ("human", "Hello human", "alien", "HELLO", "HUMAN"),
        ("planet", "Hack the planet", "gear", "HACK THE", "PLANET"), ("shell", "Terminal ls", "term", "$ LS", "-LA"),
        ("sleep", "Sleep 404", "moon", "SLEEP", "404"), ("zeroday", "Zero Day", "face", "ZERO", "DAY"),
        ("nocloud", "No cloud", "cloud", "NO", "CLOUD"), ("linux", "Linux-Pinguin", "penguin", "I USE", "LINUX"),
        ("catdev", "cat /dev/null", "cat", "CAT /DEV", "/NULL"), ("volt", "High voltage", "bolt", "HIGH", "VOLTAGE"),
        ("leet", "1337", "star", "1337", "H4X0R"), ("panic", "Don't panic", None, "DON'T", "PANIC"),
        ("excellent", "Be excellent", None, "BE", "EXCELLENT"), ("creatures", "All creatures", "heart", "ALL", "WELCOME"),
        ("segfault", "Segfault", "bomb", "SEG", "FAULT"), ("rtfm", "RTFM", None, "RTFM!", "PLEASE"),
):
    card(*_c)

CARDS["hex"] = ("0x40C3 (gross)", [hex_sign()], 4)

CATALOG = {**ANIMS, **CARDS}


if __name__ == "__main__":
    assert len(ANIMS) >= 34 and len(CARDS) >= 30, (len(ANIMS), len(CARDS))
    assert len(ANIMS) + len(CARDS) == len(CATALOG), "doppelte id"
    for key, (_, frames, speed) in CATALOG.items():
        assert frames and all(frames) or key in ("fireworks",), (key, "leerer Frame")
        assert 1 <= speed <= 8 and len(frames) <= 32, key
    tiles = []
    for key, (_, frames, _s) in CATALOG.items():
        picks = [frames[0]] if key in CARDS else [frames[len(frames) * i // 4] for i in range(4)]
        tiles.append([big(image(f), key, 5) for f in picks])
    tw, th = tiles[0][0].size
    from PIL import Image
    n = len(ANIMS)
    sheet = Image.new("RGB", (4 * (tw + 6), n * (th + 4)), (90, 90, 90))
    for r, row in enumerate(tiles[:n]):
        for c, t in enumerate(row):
            sheet.paste(t, (c * (tw + 6), r * (th + 4)))
    sheet.save("catalog-anims.png")
    cards = Image.new("RGB", (4 * (tw + 6), (len(tiles) - n + 3) // 4 * (th + 4)), (90, 90, 90))
    for i, row in enumerate(tiles[n:]):
        cards.paste(row[0], (i % 4 * (tw + 6), i // 4 * (th + 4)))
    cards.save("catalog-cards.png")
    print("ok:", len(ANIMS), "Animationen,", len(CARDS), "Karten")
