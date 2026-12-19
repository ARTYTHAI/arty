"""สร้างแอนิเมชัน Stargate (Zeekr 7X) ขนาด 46x8 -> .7xlight.json + preview .gif"""
import json, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, REP, MS = 46, 8, 5, 40
random.seed(7)

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
}
WORD, GAP = "ARTY", 2
TX0 = (W - (len(WORD) * 5 + (len(WORD) - 1) * GAP)) // 2  # = 10
TY0 = 1


def blank():
    return np.zeros((H, W), bool)


def put(f, x, y):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        f[y, x] = True


def letter_pixels(i, dy=0):
    g = FONT[WORD[i]]
    x0 = TX0 + i * (5 + GAP)
    return [(x0 + c, TY0 + r + dy) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == "#"]


def text_frame(dys=(0, 0, 0, 0)):
    f = blank()
    for i in range(len(WORD)):
        for x, y in letter_pixels(i, dys[i]):
            put(f, x, y)
    return f


frames = []

# 1) ดาวหาง 2 ดวงพุ่งเข้าหากันจากซ้าย-ขวา (18 เฟรม, เร่งความเร็ว)
for k in range(18):
    f = blank()
    t = (k / 17) ** 1.6
    xl, xr = -2 + t * 25, 47 - t * 25
    for tail in range(7):
        if tail == 0 or (k + tail) % 2 == 0 or tail < 3:
            put(f, xl - tail * (1 + t), 3)
            put(f, xr + tail * (1 + t), 4)
    put(f, xl, 4); put(f, xr, 3)
    frames.append(f)

# 2) ระเบิดกระจายจากกลาง (14 เฟรม)
parts = []
for _ in range(60):
    a = random.uniform(0, 2 * math.pi)
    v = random.uniform(0.6, 2.6)
    parts.append((math.cos(a) * v * 1.8, math.sin(a) * v * 0.45, random.uniform(0.35, 1.0)))
for k in range(14):
    f = blank()
    if k < 2:
        f[2:6, 21:25] = True
        if k == 1:
            f[:, 22:24] = True
    for vx, vy, life in parts:
        if k / 14 < life:
            put(f, 22.5 + vx * k, 3.5 + vy * k)
    frames.append(f)

# 3) ตัวอักษร A-R-T-Y ร่วงลงมาเด้ง (26 เฟรม)
def bounce(t):  # t = เฟรมนับจากเริ่มร่วง -> dy
    seq = [-8, -6, -4, -2, 0, -1, -1, 0]
    return seq[t] if t < len(seq) else 0
for k in range(26):
    dys = []
    for i in range(4):
        t = k - i * 4
        dys.append(-9 if t < 0 else bounce(t))
    frames.append(text_frame(dys))

# 4) แสงวาบกวาดผ่านตัวอักษรแบบเฉียง 2 รอบ (24 เฟรม)
base = text_frame()
for k in range(24):
    f = base.copy()
    pos = (k % 12) * 5 - 8
    for y in range(H):
        for x in range(W):
            d = x - y - pos
            if 0 <= d < 3:
                f[y, x] = not f[y, x]
    frames.append(f)

# 5) ตัวอักษรเป็นคลื่น (24 เฟรม)
for k in range(24):
    f = blank()
    for i in range(4):
        for x, y in letter_pixels(i):
            dy = -1 if math.sin(x * 0.45 - k * 0.6) > 0 else 0  # ยกทั้งคอลัมน์ ไม่ให้ตัวอักษรเพี้ยน
            put(f, x, y + dy)
    frames.append(f)

# 6) ตัวอักษรแตกเป็นเม็ด กระเด็นด้วยแรงโน้มถ่วง (16 เฟรม)
dots = []
for i in range(4):
    for x, y in letter_pixels(i):
        dots.append([x, y, random.uniform(-1.4, 1.4), random.uniform(-1.6, -0.3)])
for k in range(16):
    f = blank()
    for d in dots:
        put(f, d[0], d[1])
        d[0] += d[2]; d[1] += d[3]; d[3] += 0.35
    frames.append(f)

# 7) คลื่นไซน์คู่วิ่งสวนกัน แล้วยุบเป็นเส้น -> หดเป็นจุด -> กะพริบ (40 เฟรม)
for k in range(28):
    f = blank()
    amp = 3.4 * (1 - max(0, k - 18) / 10)
    for x in range(W):
        put(f, x, 3.5 + amp * math.sin(x * 0.32 + k * 0.5))
        put(f, x, 3.5 + amp * math.sin(x * 0.32 - k * 0.5 + math.pi))
    frames.append(f)
for k in range(12):
    f = blank()
    half = max(0, 23 - k * 2.2)
    if k < 11:
        f[3:5, int(23 - half):int(23 + half) + 1] = True
    if k >= 10:
        f[3:5, 22:24] = k % 2 == 0
    frames.append(f)


# ---------- export ----------
def encode(f):
    bits = []
    for r in range(H):
        row = ["0" if v else "1" for v in f[r]]  # 0 = ติด
        bits += row * REP
    s = "".join(bits)
    return format(int(s, 2), "0%dx" % (len(s) // 4))


def decode(h):
    b = bin(int(h, 16))[2:].zfill(W * H * REP)
    return np.array([[b[r * W * REP + c] == "0" for c in range(W)] for r in range(H)])


def render_gif(fr, path, s=16):
    imgs = []
    for f in fr:
        im = Image.new("RGB", (W * s, H * s), (8, 9, 12))
        glow = Image.new("RGB", im.size, (0, 0, 0))
        d, g = ImageDraw.Draw(im), ImageDraw.Draw(glow)
        for y in range(H):
            for x in range(W):
                box = (x * s + 2, y * s + 2, x * s + s - 3, y * s + s - 3)
                if f[y, x]:
                    g.ellipse(box, fill=(150, 200, 255))
                    d.ellipse(box, fill=(235, 245, 255))
                else:
                    d.ellipse(box, fill=(24, 26, 32))
        im = Image.blend(im, Image.composite(glow, im, glow.convert("L")).filter(ImageFilter.GaussianBlur(5)), 0.0)
        im.paste(glow.filter(ImageFilter.GaussianBlur(6)), (0, 0), glow.convert("L").filter(ImageFilter.GaussianBlur(6)).point(lambda v: v // 2))
        for y in range(H):
            for x in range(W):
                if f[y, x]:
                    ImageDraw.Draw(im).ellipse((x * s + 2, y * s + 2, x * s + s - 3, y * s + s - 3), fill=(235, 245, 255))
        imgs.append(im)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=MS, loop=0)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    hexes = [encode(f) for f in frames]
    assert all(len(h) == 460 for h in hexes)
    assert all((decode(h) == f).all() for h, f in zip(hexes, frames))
    doc = {"format": "7xbox-light", "version": 1, "type": "stargate", "name": "Arty", "ms": MS, "frames": hexes}
    json.dump(doc, open(f"{out}/Arty.7xlight.json", "w"), separators=(",", ":"))
    render_gif(frames, f"{out}/Arty.gif")
    print(len(frames), "frames,", len(frames) * MS / 1000, "s")
