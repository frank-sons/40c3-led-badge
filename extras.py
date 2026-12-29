"""Designs fuer Apple-Fans und zum Geburtstag. `python extras.py` prueft und schreibt extras-sheet.png."""
import math
import random

from PIL import Image

from designs import ANIMS, CARDS, CATALOG, ICONS, W, H, anim, card, line, sprite, write
from make_gfx import big, image
from office import frame, rect

_start = [*ANIMS, *CARDS]

# Eigene Zeichnungen: ein Apfel (Obst), die Befehlstaste, Geburtstagskram.
ICONS.update({
    "apple": ".....##.. ....##... .###.###. ######### ######### ######### ######### .#######. ..##.##..",
    "cmd": ".##...##. #..#.#..# #..#.#..# .#######. ...#.#... .#######. #..#.#..# #..#.#..# .##...##.",
    "cake": "..#.#.#.. ..#.#.#.. ..#.#.#.. ######### #.#.#.#.# ######### ######### #########",
    "gift": ".##...##. #..#.#..# .###.###. ######### ####.#### ......... ####.#### ####.#### ####.####",
    "balloon": "..###.. .#..##. #.....# #.....# .#...#. ..###.. ...#... ..#.... ...#...",
    "glass": "####### #.#.#.# #.....# .#...#. ..###.. ...#... ...#... .#####.",
})


# ---------------------------------------------------------------- Apple

@anim("Apfel wird gegessen", 3)
def eatapple():
    for f in range(12):
        px = set()
        sprite(px, ICONS["apple"], 18, 1)
        for n, (cx, cy) in enumerate(((27, 4), (27, 8), (18, 5), (18, 8), (23, 6), (22, 9), (22, 3))):
            if f // 2 > n:
                px = {(x, y) for x, y in px if (x - cx) ** 2 + (y - cy) ** 2 > 7}
        yield px or {(22, 9), (23, 9)}


@anim("Warte-Ball", 6)
def waitball():
    for f in range(8):
        yield {(x, y) for x in range(16, 28) for y in range(H)
               if (x - 21.5) ** 2 + (y - 5) ** 2 <= 30
               and int((math.atan2(y - 5, x - 21.5) + math.hypot(x - 21.5, y - 5) / 4) / (math.pi / 4) - f) % 2 == 0}


@anim("Befehlstaste dreht", 3)
def cmdkey():
    for f in range(8):
        px = set()
        sprite(px, ICONS["cmd"], 18, 1)
        for i in range(3):
            a = f * math.pi / 4 + i * 2 * math.pi / 3
            for dx in (-14, 14):
                px.add((round(22 + dx + 4 * math.cos(a)), round(5 + 4 * math.sin(a))))
        yield px


@anim("Dongle-Leben", 4)
def dongle():
    for f in range(10):
        gap = max(8 - f, 0)
        px = rect(2, 3, 12, 7) | rect(13, 4, 15, 6)
        px |= rect(17 + gap, 3, 24 + gap, 7) | rect(25 + gap, 5, 26 + gap, 5)
        px |= rect(27 + gap, 4, 28 + gap, 6) | rect(29 + gap, 3, 34 + gap, 7)
        if not gap:
            px |= {(16, 1), (16, 9), (14, 1), (18, 1), (14, 9), (18, 9)} if f % 2 else set()
        yield px


for _c in (
        ("justworks", "It just works", "apple", "IT JUST", "WORKS"), ("cmdq", "Cmd Q", "cmd", "CMD Q", "MEETING"),
        ("cmdz", "Cmd Z", "cmd", "CMD Z", "LIFE"), ("dongles", "Dongle Life", None, "DONGLE", "LIFE"),
        ("appledaily", "An apple a day", "apple", "ONE A", "DAY"), ("oneportmore", "One more port", None, "ONE MORE", "PORT"),
):
    card(*_c)

APPLE = [k for k in (*ANIMS, *CARDS) if k not in _start]


# ---------------------------------------------------------------- Geburtstag

@anim("Torte mit Kerzen", 4)
def birthdaycake():
    for f in range(8):
        px = rect(12, 7, 32, 10) - {(x, 8) for x in range(13, 32, 3)} | rect(14, 6, 30, 6)
        for i, x in enumerate((16, 20, 24, 28)):
            px |= rect(x, 3, x, 5) | {(x, 2 - (f + i) % 2), (x + (f + i) % 3 - 1, 1)}
        yield px


@anim("Kerzen auspusten", 3)
def blowout():
    for f in range(12):
        px = rect(14, 7, 30, 10) - {(x, 8) for x in range(15, 30, 3)}
        for i, x in enumerate((17, 21, 25, 29)):
            px |= rect(x, 4, x, 6)
            if f < 3 + i * 2:
                px |= {(x, 3), (x, 2 - f % 2)}
            elif f < 6 + i * 2:
                px |= {(x + 1, 2), (x + 2, 1)}
        yield px


@anim("Luftballons", 4)
def balloons():
    for f in range(16):
        px = set()
        for i, x in enumerate((3, 13, 24, 35)):
            y = (11 - f * (20 // 16 + 1) + i * 5) % 22 - 9
            sprite(px, ICONS["balloon"], x + (f // 4 + i) % 2, y)
        yield px


@anim("Geschenk geht auf", 4)
def present():
    for f in range(12):
        lift = 0 if f < 4 else min(f - 3, 4)
        px = rect(16, 6, 28, 10) - rect(22, 6, 22, 10)
        px |= rect(15, 5 - lift, 29, 5 - lift) | {(20, 3 - lift), (21, 4 - lift), (23, 4 - lift), (24, 3 - lift)}
        if f >= 6:
            r = f - 5
            px |= {(22 + dx * r * 2, 5 - dy * r // 2) for dx in (-2, -1, 1, 2) for dy in (-1, 1, 2)}
        yield px


@anim("Konfetti", 5)
def confetti():
    rnd = random.Random(29)
    bits = [(rnd.randrange(W), rnd.randrange(12), rnd.choice((0, 1))) for _ in range(34)]
    for f in range(12):
        yield {((x + (f // 2 + y) % 3 - 1) % W, (y + f) % 12) for x, y, big_ in bits} | \
              {((x + 1) % W, (y + f) % 12) for x, y, big_ in bits if big_}


@anim("Anstossen", 4)
def cheers():
    for f in range(10):
        gap = (8, 6, 4, 2, 0, 0, 1, 2, 4, 6)[f]
        px = set()
        sprite(px, ICONS["glass"], 15 - gap, 2)
        sprite(px, ICONS["glass"], 22 + gap, 2)
        if gap == 0:
            px |= {(22, 0), (19, 0), (25, 0), (20, 1), (24, 1)}
        yield px


@anim("Happy Birthday Lauf", 6)
def marquee():
    for f in range(16):
        px = {(x, y) for x in range(W) for y in (0, 10) if (x + (f if y == 0 else -f)) % 4 == 0}
        write(px, "HAPPY" if f < 8 else "BIRTHDAY", 13 if f < 8 else 7, 3)
        yield px


for _c in (
        ("hbd", "Happy Birthday", "cake", "HAPPY", "BIRTHDAY"), ("allesgute", "Alles Gute", "gift", "ALLES", "GUTE"),
        ("party", "Party Time", "balloon", "PARTY", "TIME"), ("prost", "Prost", "glass", "PROST!"),
        ("levelup", "Level up", "gift", "LEVEL", "UP!"), ("cake404", "Kuchen?", "cake", "WHERE IS", "CAKE?"),
        ("hoch", "Hoch soll leben", None, "HOCH SOLL", "LEBEN!"),
):
    card(*_c)

PARTY = [k for k in (*ANIMS, *CARDS) if k not in _start and k not in APPLE]
CATALOG.update({k: ANIMS[k] if k in ANIMS else CARDS[k] for k in APPLE + PARTY})


if __name__ == "__main__":
    keys = APPLE + PARTY
    assert len(CATALOG) == len(ANIMS) + len(CARDS), "doppelte id?"
    sheet = Image.new("RGB", (4 * 226, len(keys) * 75), (90, 90, 90))
    for r, k in enumerate(keys):
        frames = CATALOG[k][1]
        assert all(frames) and len(frames) <= 16, k
        for c in range(4 if k in ANIMS else 1):
            sheet.paste(big(image(frames[len(frames) * c // 4 + (len(frames) > 1)]), k, 5), (c * 226, r * 75))
    sheet.save("extras-sheet.png")
    import ui
    for i in range(0, len(keys), 4):
        ok, msg = ui.upload([{"id": k} for k in keys[i:i + 4]], preview=True)
        assert ok, (keys[i:i + 4], msg)
    print("ok:", len(APPLE), "Apple,", len(PARTY), "Geburtstag")
