"""ของใช้ร่วมสำหรับไฟล์ Stargate (Zeekr 7X / 7xbox Light Studio)

สเป็ค (ยืนยันจากโค้ด Light Studio): 230x8 จุด, บิต 1 = ไฟติด, MSB ก่อน,
เฟรมละ hex 460 ตัว, สูงสุด 240 เฟรม, ms 40-5000
"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, MAX_FRAMES = 230, 8, 240
CX = W / 2 - 0.5

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
}


def blank():
    return np.zeros((H, W), bool)


def put(f, x, y, v=True, lo=0, hi=W):
    x, y = math.floor(x + 0.5), math.floor(y + 0.5)
    if lo <= x < hi and 0 <= y < H:
        f[y, x] = v


def text_mask(word="ARTY", sx=2, gap=3, x0=None, y0=1):
    m = blank()
    tw = len(word) * 5 * sx + (len(word) - 1) * gap
    x0 = (W - tw) // 2 if x0 is None else x0
    for i, ch in enumerate(word):
        lx = x0 + i * (5 * sx + gap)
        for r, row in enumerate(FONT[ch]):
            for c, p in enumerate(row):
                if p == "#":
                    for s in range(sx):
                        put(m, lx + c * sx + s, y0 + r)
    return m


def encode(f):
    return format(int("".join("1" if v else "0" for v in f.flatten()), 2), "0460x")


def decode(h):
    b = bin(int(h, 16))[2:].zfill(W * H)
    return np.array([c == "1" for c in b]).reshape(H, W)


def render_gif(fr, path, ms, s=6):
    on = (235, 245, 255)
    imgs = []
    for f in fr:
        im = Image.new("RGB", (W * s, H * s + 4), (6, 7, 10))
        mask = Image.new("L", im.size, 0)
        d, m = ImageDraw.Draw(im), ImageDraw.Draw(mask)
        for y in range(H):
            for x in range(W):
                box = (x * s + 1, y * s + 3, x * s + s - 2, y * s + s)
                d.rectangle(box, fill=on if f[y, x] else (22, 24, 30))
                if f[y, x]:
                    m.rectangle(box, fill=255)
        im.paste(Image.new("RGB", im.size, (120, 180, 255)), (0, 0), mask.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v // 2))
        im.paste(Image.new("RGB", im.size, on), (0, 0), mask)
        imgs.append(im)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=ms, loop=0)


def export(frames, name, ms, out, stem):
    assert 1 <= len(frames) <= MAX_FRAMES and 40 <= ms <= 5000
    hexes = [encode(f) for f in frames]
    assert all(len(h) == 460 for h in hexes)
    assert all((decode(h) == f).all() for h, f in zip(hexes, frames))
    doc = {"format": "7xbox-light", "version": 1, "type": "stargate", "name": name[:40], "ms": ms, "frames": hexes}
    json.dump(doc, open(f"{out}/{stem}.7xlight.json", "w"), separators=(",", ":"))
    render_gif(frames, f"{out}/{stem}.gif", ms)
    print(len(frames), "frames,", len(frames) * ms / 1000, "s")
