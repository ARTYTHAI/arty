"""สร้างแอนิเมชัน Stargate (Zeekr 7X) -> .7xlight.json + preview .gif

สเป็คที่แกะจากไฟล์ตัวอย่าง (Shrimp, Hyper space):
  - จอ 230 x 8 จุด, ขาวดำ, เฟรมละ 1840 บิต = hex 460 ตัว
  - เรียงแถวบนลงล่าง ซ้ายไปขวา, MSB ก่อน, บิต 1 = ไฟติด
  - Shrimp คือรูป 46 จุดซ้ำ 5 ชุดตามแนวนอน, Hyper space ใช้เต็ม 230 และพุ่งออกจากกลางไปสองฝั่ง
"""
import json, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, MS = 230, 8, 40
CX = W / 2 - 0.5  # จุดกึ่งกลาง (ระหว่างคอลัมน์ 114 กับ 115)
random.seed(7)

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
}
WORD, SX, GAP = "ARTY", 2, 3  # ขยายแนวนอน 2 เท่า ให้ตัวหนาขึ้น
LW = 5 * SX
TW = len(WORD) * LW + (len(WORD) - 1) * GAP  # 49
TX0, TY0 = (W - TW) // 2, 1


def blank():
    return np.zeros((H, W), bool)


def put(f, x, y, v=True):
    x, y = math.floor(x + 0.5), math.floor(y + 0.5)
    if 0 <= x < W and 0 <= y < H:
        f[y, x] = v


def mput(f, dx, y, v=True):
    """วาดสมมาตรซ้าย-ขวา: dx = ระยะจากกึ่งกลาง"""
    d = math.floor(dx)
    put(f, W // 2 - 1 - d, y, v); put(f, W // 2 + d, y, v)


def letter_pixels(i, dy=0):
    x0 = TX0 + i * (LW + GAP)
    return [(x0 + c * SX + s, TY0 + r + dy)
            for r, row in enumerate(FONT[WORD[i]]) for c, ch in enumerate(row) if ch == "#" for s in range(SX)]


def text_frame(dys=(0, 0, 0, 0), f=None):
    f = blank() if f is None else f
    for i in range(len(WORD)):
        for x, y in letter_pixels(i, dys[i]):
            put(f, x, y)
    return f


frames, marks = [], []

marks.append(len(frames))
# 1) วาร์ป: เส้นแสงพุ่งจากกลางออกสองฝั่ง เร่งขึ้นเรื่อยๆ (24 เฟรม)
streaks = [[random.uniform(0, 20), random.randrange(H), random.uniform(1.5, 4), random.choice([-1, 1])] for _ in range(26)]
for k in range(24):
    f = blank()
    boost = 1 + k / 8
    for s in streaks:
        d0, y, v, side = s
        ln = int(2 + v * boost * 1.5)
        for t in range(ln):
            put(f, CX + side * (d0 - t), y)
        s[0] += v * boost
        if s[0] - ln > W / 2:
            s[0], s[1] = random.uniform(0, 6), random.randrange(H)
    frames.append(f)

marks.append(len(frames))
# 2) แฟลชเต็มจอ แล้วดาวหาง 2 ดวงพุ่งจากปลายสองข้างเข้าชนกลาง (2 + 18 เฟรม)
frames.append(~blank())
frames.append(blank())
for k in range(18):
    f = blank()
    t = (k / 17) ** 1.5
    dx = (W / 2) * (1 - t)
    for tail in range(18):
        if tail < 4 or (k + tail) % 2 == 0:
            mput(f, dx + tail * (1 + 2 * t), 3)
            mput(f, dx + tail * (1 + 2 * t), 4)
    for y in (2, 5):
        mput(f, dx, y)
    frames.append(f)

marks.append(len(frames))
# 3) ระเบิดกระจายเต็มความกว้างจอ (16 เฟรม)
parts = []
for _ in range(160):
    a = random.uniform(0, 2 * math.pi)
    v = random.uniform(0.5, 1.0) ** 0.5
    parts.append((math.cos(a) * v * 9, math.sin(a) * v * 0.55, random.uniform(0.4, 1.0)))
for k in range(16):
    f = blank()
    if k < 2:
        f[:, int(CX) - 6 + k * 3:int(CX) + 8 - k * 3] = True
    for vx, vy, life in parts:
        if k / 16 < life:
            put(f, CX + vx * k, 3.5 + vy * k)
    frames.append(f)


# ปีกเชฟรอน >>> <<< วิ่งออกจากตัวอักษรไปสองฝั่ง
def wings(f, k, start=0):
    for n in range(7):
        dx = 30 + ((k * 3 + n * 13) % 90)
        for y in range(H):
            off = abs(y - 3.5) - 0.5
            mput(f, dx + off, y)
            mput(f, dx + off + 1, y)


marks.append(len(frames))
# 4) A R T Y ร่วงลงมาเด้ง + ปีกเริ่มวิ่ง (26 เฟรม)
def bounce(t):
    seq = [-8, -6, -4, -2, 0, -1, -1, 0]
    return seq[t] if t < len(seq) else 0
for k in range(26):
    f = blank()
    if k >= 14:
        wings(f, k - 14)
    text_frame([-9 if k - i * 4 < 0 else bounce(k - i * 4) for i in range(4)], f)
    frames.append(f)

marks.append(len(frames))
# 5) ปีกวิ่ง + แสงวาบเฉียงกวาดผ่านตัวอักษรแล้ววิ่งออกไปสองฝั่ง (30 เฟรม)
for k in range(30):
    f = blank()
    wings(f, k + 12)
    text_frame(f=f)
    pos = k * 4
    for y in range(H):
        for w in range(3):
            d = pos + w + (y - 3.5) * 0.8
            for x in (CX - d, CX + d):
                xi = int(round(x))
                if 0 <= xi < W:
                    f[y, xi] = not f[y, xi]
    frames.append(f)

marks.append(len(frames))
# 6) ตัวอักษรเป็นคลื่น + แท่ง equalizer สมมาตรเต้นสองฝั่ง (26 เฟรม)
for k in range(26):
    f = blank()
    for i in range(4):
        for x, y in letter_pixels(i):
            put(f, x, y - (1 if math.sin(x * 0.3 - k * 0.6) > 0 else 0))
    for b in range(22):
        dx = 32 + b * 4
        hgt = int(1 + 7 * abs(math.sin(k * 0.35 + b * 0.55)) * (1 - b / 30))
        for y in range(H - hgt, H):
            mput(f, dx, y); mput(f, dx + 1, y)
    frames.append(f)

marks.append(len(frames))
# 7) ตัวอักษรแตกกระเด็นออกสองฝั่ง (16 เฟรม)
dots = []
for i in range(4):
    for x, y in letter_pixels(i):
        side = 1 if x >= CX else -1
        dots.append([x, y, side * random.uniform(0.5, 6), random.uniform(-1.6, -0.2)])
for k in range(16):
    f = blank()
    for d in dots:
        put(f, d[0], d[1])
        d[0] += d[2]; d[1] += d[3]; d[3] += 0.3
    frames.append(f)

marks.append(len(frames))
# 8) คลื่นไซน์คู่เต็มจอวิ่งสวนกัน -> ยุบเป็นเส้น -> หดเข้ากลาง -> กะพริบ (28 + 12 เฟรม)
for k in range(28):
    f = blank()
    amp = 3.4 * (1 - max(0, k - 18) / 10)
    for x in range(W):
        dx = abs(x - CX)
        put(f, x, 3.5 + amp * math.sin(dx * 0.18 - k * 0.5))
        put(f, x, 3.5 + amp * math.sin(dx * 0.18 - k * 0.5 + math.pi))
    frames.append(f)
for k in range(12):
    f = blank()
    half = max(0, W / 2 - k * 11)
    if k < 11:
        f[3:5, max(0, int(CX - half)):int(CX + half) + 2] = True
    if k >= 10:
        f[3:5, 114:116] = k % 2 == 0
    frames.append(f)


marks.append(len(frames))

# ย่อให้เหลือ 80 เฟรมเท่าไฟล์ต้นฉบับ (Shrimp) โดยเลือกเฟรมกระจายในแต่ละฉาก เก็บต้น-ท้ายฉากไว้
BUDGET = [9, 9, 8, 13, 11, 10, 8, 12]
full = frames
frames = []
for (a, b), n in zip(zip(marks, marks[1:]), BUDGET):
    frames += [full[i] for i in np.linspace(a, b - 1, n).round().astype(int)]
assert len(frames) == 80

# ---------- export ----------
def encode(f):
    s = "".join("1" if v else "0" for v in f.flatten())
    return format(int(s, 2), "0460x")


def decode(h):
    b = bin(int(h, 16))[2:].zfill(W * H)
    return np.array([c == "1" for c in b]).reshape(H, W)


def render_gif(fr, path, s=6):
    on, off = (235, 245, 255), (22, 24, 30)
    imgs = []
    for f in fr:
        im = Image.new("RGB", (W * s, H * s + 4), (6, 7, 10))
        mask = Image.new("L", im.size, 0)
        d, m = ImageDraw.Draw(im), ImageDraw.Draw(mask)
        for y in range(H):
            for x in range(W):
                box = (x * s + 1, y * s + 3, x * s + s - 2, y * s + s)
                d.rectangle(box, fill=on if f[y, x] else off)
                if f[y, x]:
                    m.rectangle(box, fill=255)
        glow = Image.new("RGB", im.size, (120, 180, 255))
        im.paste(glow, (0, 0), mask.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v // 2))
        im.paste(Image.new("RGB", im.size, on), (0, 0), mask)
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
