"""30 Buero-Designs (15 Animationen, 15 Karten). `python office.py` prueft und schreibt office-sheet.png."""
import math

from PIL import Image

from designs import ANIMS, CARDS, CATALOG, ICONS, W, H, anim, card, line, sprite, write
from make_gfx import big, image

_before = set(ANIMS) | set(CARDS)


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def frame(x0, y0, x1, y1):
    return rect(x0, y0, x1, y1) - rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1)


@anim("Kaffee laeuft", 4)
def brewing():
    for f in range(12):
        px = rect(16, 0, 28, 1) | rect(21, 2, 23, 2)
        px |= frame(17, 4, 27, 10) - rect(18, 4, 26, 4) | {(28, 6), (29, 6), (29, 7), (28, 8)}
        level = min(f // 2, 5)
        if level:
            px |= rect(18, 10 - level, 26, 9)
        if f < 10:
            px |= {(22, 3 + f % 2)}
        yield px


@anim("Sanduhr", 4)
def hourglass():
    for f in range(10):
        px = rect(16, 0, 28, 0) | rect(16, 10, 28, 10)
        for i in range(5):
            px |= {(18 + i, 1 + i), (26 - i, 1 + i), (18 + i, 9 - i), (26 - i, 9 - i)}
        for row in range(min(f // 2, 3), 3):
            px |= rect(20 + row, 2 + row, 24 - row, 2 + row)
        for row in range(min((f + 1) // 2, 3)):
            px |= rect(19 + row, 9 - row, 25 - row, 9 - row)
        if f < 8:
            px.add((22, 6 + f % 3))
        yield px


@anim("Social Battery", 3)
def battery():
    for f in range(12):
        px = frame(8, 1, 34, 9) | rect(35, 4, 36, 6)
        bars = max(5 - f // 2, 0)
        for i in range(bars):
            px |= rect(10 + i * 5, 3, 13 + i * 5, 7)
        if not bars and f % 2 == 0:
            write(px, "LOW", 16, 3)
        yield px


@anim("Neue Mail", 5)
def mail():
    for f in range(16):
        x = min(f * 4 - 14, 15)
        px = frame(x, 2, x + 13, 10)
        line(px, x, 2, x + 6, 7)
        line(px, x + 13, 2, x + 7, 7)
        if f >= 9:
            px |= rect(30, 0, 34, 4) - {(30, 0), (34, 0), (30, 4), (34, 4)}
        yield px


@anim("Papierflieger", 5)
def plane():
    for f in range(16):
        x = f * 4 - 12
        y = 3 + round(2 * math.sin(f * math.pi / 4))
        px = {(x - i * 4, 4 + round(2 * math.sin((f - i) * math.pi / 4))) for i in range(2, 9)}
        sprite(px, "##......... .####...... ..#######.. ...######## ..####..... .##........", x, y - 1)
        yield px


@anim("Drucker streikt", 4)
def printer():
    for f in range(12):
        px = rect(12, 4, 32, 8) - rect(15, 6, 29, 6) | rect(14, 9, 15, 10) | rect(29, 9, 30, 10)
        h = (f % 6) if f < 6 else 4 - (f % 2)
        px |= frame(18, 4 - min(h, 4), 26, 4)
        if f >= 6:
            write(px, "!", 36 + f % 2, 3)
            write(px, "!", 7 - f % 2, 3)
        yield px


@anim("Tippt ...", 4)
def typing():
    for f in range(8):
        px = frame(6, 0, 37, 8) - {(6, 0), (37, 0), (6, 8), (37, 8)}
        px |= {(10, 9), (11, 9), (10, 10)}
        for i, x in enumerate((14, 21, 28)):
            up = 1 if f // 2 == i else 0
            px |= rect(x, 4 - up, x + 2, 5 - up)
        yield px


@anim("Status-Ampel", 2)
def lights():
    for f in range(12):
        phase = 0 if f < 5 else 1 if f < 7 else 2
        px = set()
        for i, cx in enumerate((11, 22, 33)):
            disc = {(x, y) for x in range(cx - 4, cx + 5) for y in range(1, 10) if (x - cx) ** 2 + (y - 5) ** 2 <= 17}
            ring = {p for p in disc if (p[0] - cx) ** 2 + (p[1] - 5) ** 2 > 9}
            px |= disc if i == phase else ring
        yield px


@anim("Nickerchen", 3)
def nap():
    for f in range(12):
        px = rect(4, 9, 20, 10) | rect(5, 6, 10, 8) | rect(11, 7, 19, 8)
        for i in range(3):
            t = (f + i * 4) % 12
            write(px, "Z", 14 + t * 2, 6 - t // 2)
        yield px


@anim("Buero-Pflanze", 3)
def plant():
    for f in range(12):
        px = rect(18, 8, 26, 8) | rect(19, 9, 25, 10)
        top = 7 - min(f, 6)
        px |= {(22, y) for y in range(top, 8)}
        for n, y in enumerate((5, 3)):
            if f >= 3 + n * 2:
                px |= {(21, y), (20, y - 1), (19, y - 1), (23, y), (24, y - 1), (25, y - 1)}
        if f >= 8:
            px |= {(21, 0), (23, 0), (22, 1), (21, 2), (23, 2), (20, 1), (24, 1)}
        yield px


@anim("Idee!", 3)
def idea():
    bulb = "..###.. .#...#. #.....# #.#.#.# .#.#.#. ..###.. ..###.. ...#..."
    for f in range(8):
        px = set()
        sprite(px, bulb, 19, 2)
        if f >= 3:
            px |= {(22, 0), (16, 2), (17, 3), (28, 2), (27, 3), (15, 6), (16, 6), (28, 6), (29, 6)}
            if f % 2:
                px |= {(14, 1), (30, 1), (13, 6), (31, 6)}
        yield px


@anim("Kurve geht hoch", 5)
def chart():
    pts = [(3, 9), (9, 7), (14, 8), (21, 5), (27, 6), (34, 2), (40, 1)]
    for f in range(12):
        px = rect(1, 0, 1, 10) | rect(1, 10, 43, 10)
        for i in range(min(f, len(pts) - 1)):
            line(px, *pts[i], *pts[i + 1])
        if f >= 7:
            px |= {(39, 0), (40, 0), (41, 0), (41, 1), (41, 2)}
        yield px


@anim("Uhr rennt", 6)
def clock():
    for f in range(12):
        px = {(round(22 + 5 * math.cos(i / 6)), round(5 + 5 * math.sin(i / 6))) for i in range(38)}
        a = f * math.pi / 6 - math.pi / 2
        line(px, 22, 5, round(22 + 4 * math.cos(a)), round(5 + 4 * math.sin(a)))
        line(px, 22, 5, 24, 5)
        yield px


@anim("Gummiente", 4)
def duck():
    body = "......###.. .....##.##. .....###### #....####.. ##..#####.. #########.. .########.. ..######..."
    for f in range(16):
        px = set()
        sprite(px, body, f * 4 - 12, 1 + (f // 2 % 2))
        px |= {(x, 10) for x in range(W) if (x + f) % 4 < 2} | {(x, 9) for x in range(W) if (x + f) % 8 == 0}
        yield px


@anim("Pizza-Freitag", 3)
def pizza():
    for f in range(10):
        px = set()
        sprite(px, "########### #.##...##.# .#..##...#. .#..##..... ..#.....#.. ..#..##.#.. ...#.##.... "
                   "...#...#... ....#.#.... ....#.#.... .....#.....", 17, 0)
        px = {p for p in px if p[1] >= min(f, 8) - 0} | rect(17, 0, 27, 0) if f else px
        yield px


ICONS.update({
    "noentry": "..#####.. .#######. ######### #.......# #.......# ######### .#######. ..#####..",
    "target": "..#####.. .#.....#. #..###..# #.#...#.# #.#.#.#.# #.#...#.# #..###..# .#.....#. ..#####..",
    "house": "....#.... ...###... ..#####.. .#######. ######### .#.....#. .#.###.#. .#.#.#.#. .###.###.",
    "fork": "#.#.#..## #.#.#.### #####.### .###..### ..#....## ..#.....# ..#.....# ..#.....#",
    "mute": "...#..... ..##.#..# ####..##. ####..##. ####..##. ..##.#..# ...#.....",
    "ship": "....#.... ....##... ....###.. ....####. ....#.... ######### .#######. ..#####..",
    "ice": "....#.... .#..#..#. ..#.#.#.. ...###... ######### ...###... ..#.#.#.. .#..#..#. ....#....",
})

for _c in (
        ("meeting", "In a meeting", "noentry", "IN A", "MEETING"), ("dnd", "Do not disturb", "noentry", "DO NOT", "DISTURB"),
        ("coffeefirst", "Coffee first", "cup", "COFFEE", "FIRST"), ("focus", "Focus mode", "target", "FOCUS", "MODE"),
        ("mahlzeit", "Mahlzeit", "fork", "MAHLZEIT"), ("kaffee", "Kaffee?", "cup", "KAFFEE?"),
        ("homeoffice", "Home Office", "house", "HOME", "OFFICE"), ("muted", "You are muted", "mute", "YOU ARE", "MUTED"),
        ("asklater", "Ask me later", "moon", "ASK ME", "LATER"), ("onmypc", "Works on my PC", None, "IT WORKS", "ON MY PC"),
        ("lastmail", "Per my last mail", None, "PER MY", "LAST MAIL"), ("freeze", "Deploy freeze", "ice", "DEPLOY", "FREEZE"),
        ("shipit", "Ship it", "ship", "SHIP", "IT!"), ("friday", "Fast Freitag", "star", "FAST", "FREITAG"),
        ("feierabend", "Feierabend", None, "FEIERABEND"),
):
    card(*_c)

OFFICE = [k for k in (*ANIMS, *CARDS) if k not in _before]  # Reihenfolge wie oben
CATALOG.update({k: ANIMS[k] if k in ANIMS else CARDS[k] for k in OFFICE})


if __name__ == "__main__":
    assert len(OFFICE) == 30 and len(CATALOG) == len(ANIMS) + len(CARDS), (len(OFFICE), "doppelte id?")
    keys = [k for k in CATALOG if k in OFFICE]
    sheet = Image.new("RGB", (4 * 226, len(keys) * 75), (90, 90, 90))
    for r, k in enumerate(keys):
        frames = CATALOG[k][1]
        assert frames and len(frames) <= 16, k
        for c in range(4 if k in ANIMS else 1):
            sheet.paste(big(image(frames[len(frames) * c // 4 + (len(frames) > 1)]), k, 5), (c * 226, r * 75))
    sheet.save("office-sheet.png")
    import ui
    for i in range(0, len(keys), 4):
        ok, msg = ui.upload([{"id": k} for k in keys[i:i + 4]], preview=True)
        assert ok, (keys[i:i + 4], msg)
    print("ok")
