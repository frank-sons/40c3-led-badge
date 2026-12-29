#!/usr/bin/env python3
"""Erzeugt die 40C3-Animationen (44x11, 1 Bit) in gfx/ und eine vergroesserte Vorschau."""
import random
from pathlib import Path

from PIL import Image, ImageDraw

W, H, N = 44, 11, 24  # N gerade: N*44 muss durch 8 teilbar sein
GFX = Path(__file__).parent / "gfx"

FONT = {  # 5x7
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "x": "00000 00000 10001 01010 00100 01010 10001",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "3": "11110 00001 00001 01110 00001 00001 11110",
}
DIGITS = {"0": "111 101 101 101 111", "1": "010 110 010 010 111"}


def stamp(px, rows, x, y):
    for dy, row in enumerate(rows.split()):
        for dx, c in enumerate(row):
            if c in "1#" and 0 <= x + dx < W and 0 <= y + dy < H:
                px.add((x + dx, y + dy))


def rocket():
    """Fairydust-Rakete fliegt nach rechts und streut Staub."""
    ship = "..###....... ...####..... ..#########. .###..###### ..#########. ...####..... ..###......."
    rnd, dust, frames = random.Random(40), [], []
    for f in range(32):  # mehr Frames = weichere Bewegung
        x = -11 + f * 56 // 32
        px = set()
        stamp(px, ship, x, 2)
        dust += [(x - rnd.randint(1, 4), 5 + rnd.randint(-2, 2), f) for _ in range(1)]
        for dx, dy, born in dust:
            age = f - born
            if age < 8:  # kein Zufallsflackern
                y = dy + (dy - 5) * age // 4
                if 0 <= dx - age < W and 0 <= y < H:
                    px.add((dx - age, y))
        frames.append(px)
    return frames


def life():
    """Conway: zwei Glider und ein Lightweight Spaceship auf einem Torus."""
    live = set()
    stamp(live, ".#. ..# ###", 2, 1)
    stamp(live, ".#. ..# ###", 16, 5)
    stamp(live, ".#..# #.... #...# ####.", 30, 3)
    frames = []
    for _ in range(N):
        frames.append(live)
        n = {}
        for x, y in live:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        p = ((x + dx) % W, (y + dy) % H)
                        n[p] = n.get(p, 0) + 1
        live = {p for p, c in n.items() if c == 3 or (c == 2 and p in live)}
    return frames


def matrix():
    """Digitaler Regen; Periode = N, damit die Schleife nahtlos ist."""
    rnd = random.Random(23)
    drops = [(x, rnd.randrange(N), rnd.randint(3, 6)) for x in range(0, W, 2)]
    frames = []
    for f in range(N):
        px = set()
        for x, start, tail in drops:
            head = (start + f) % N
            for i in range(tail):
                y = head - i
                if 0 <= y < H and (i < 2 or (y + x // 2) % 2):
                    px.add((x, y))
        frames.append(px)
    return frames


def monster():
    """Byte-Monster (eigene Figur: Antennen, ein Auge, Zaehne) frisst Bits."""
    mouth_open = ("..#.....#.. ...#...#... ..#######.. .##..#####. ###..###... ######..... "
                  "####....... ######..... .########.. ..#######.. ..##...##..")
    mouth_shut = ("..#.....#.. ...#...#... ..#######.. .##..#####. ###..###### ########### "
                  "#.#.#.#.#.# ########### .#########. ..#######.. ..##...##..")
    frames = []
    for f in range(N):
        px = set()
        for i in range(11):  # Muster 1011 wiederholt sich alle 24 px
            stamp(px, DIGITS["1011"[i % 4]], 8 + i * 6 - f, 3)
        px = {p for p in px if p[0] >= 6}
        stamp(px, mouth_open if f % 4 < 2 else mouth_shut, 0, 0)
        frames.append(px)
    return frames


def hex_sign():
    px = set()
    for i, c in enumerate("0x40C3"):
        stamp(px, FONT[c], 4 + i * 6, 2)
    return px


def image(px):
    im = Image.new("L", (W, H), 0)
    for p in px:
        im.putpixel(p, 255)
    return im


def big(im, label, s=10):
    """LED-Optik fuer die Vorschau auf dem Rechner."""
    out = Image.new("RGB", (W * s, H * s + 16), (12, 12, 12))
    d = ImageDraw.Draw(out)
    for x in range(W):
        for y in range(H):
            color = (255, 60, 40) if im.getpixel((x, y)) else (45, 20, 18)
            d.ellipse((x * s + 1, y * s + 1, x * s + s - 2, y * s + s - 2), fill=color)
    d.text((4, H * s + 2), label, fill=(160, 160, 160))
    return out


def main():
    GFX.mkdir(exist_ok=True)
    anims = {"rocket": (rocket, 125), "life": (life, 250), "matrix": (matrix, 125), "monster": (monster, 250)}
    preview = []
    for name, (make, ms) in anims.items():
        frames = [image(px) for px in make()]
        frames[0].save(GFX / f"{name}.gif", save_all=True, append_images=frames[1:], duration=ms, loop=0)
        check = Image.open(GFX / f"{name}.gif")
        assert check.size == (W, H) and check.n_frames == (32 if name == "rocket" else N), (name, check.size, check.n_frames)
        preview += [(big(f, name), ms) for f in frames]
    image(hex_sign()).save(GFX / "hex.png")
    preview += [(big(image(hex_sign()), "hex"), 1500)]
    # 8192 Byte Speicher: 4 Animationen + Hex + grosszuegig 80 Spalten Text
    assert (len(anims) * N + 8) * 48 // 8 + 6 + 80 <= (8192 - 64) // 11
    preview[0][0].save(GFX.parent / "preview.gif", save_all=True, append_images=[p for p, _ in preview[1:]],
                       duration=[d for _, d in preview], loop=0)
    # Kontaktbogen: jeder 4. Frame, zum schnellen Kontrollieren
    picks = [p for i, (p, _) in enumerate(preview) if i % 4 == 0]
    sheet = Image.new("RGB", (W * 10 * 3 + 20, (H * 10 + 26) * ((len(picks) + 2) // 3)), (80, 80, 80))
    for i, p in enumerate(picks):
        sheet.paste(p, (i % 3 * (W * 10 + 10), i // 3 * (H * 10 + 26)))
    sheet.save(GFX.parent / "preview-sheet.png")
    print("ok")


if __name__ == "__main__":
    main()
