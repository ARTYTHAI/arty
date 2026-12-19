"""แอนิเมชัน Stargate แบบ 'ซ้ายไม่เหมือนขวา' (230x8, 1 = ไฟติด)

Stargate ไม่มีช่องซ้าย/ขวาแยก: แต่ละเฟรมคือภาพเดียวกว้าง 230 จุด
ฝั่งซ้าย = คอลัมน์ 0-114, ฝั่งขวา = 115-229 -> วาดคนละอย่างได้เลย
(ปุ่ม Mirror ใน Light Studio แค่กลับภาพทั้งแผ่น, การแยกซ้าย/ขวาจริงมีแค่ไฟ DRL)
"""
import json, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, MS, MAX_FRAMES = 230, 8, 40, 240
L0, L1, R0, R1 = 0, 115, 115, 230  # ขอบฝั่งซ้าย / ขวา
LC, RC = 57, 172  # กึ่งกลางของแต่ละฝั่ง
random.seed(11)

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
}
WORD, SX, GAP = "ARTY", 2, 3
TW = len(WORD) * 5 * SX + (len(WORD) - 1) * GAP  # 49


def blank():
    return np.zeros((H, W), bool)


def put(f, x, y, v=True, lo=0, hi=W):
    x, y = math.floor(x + 0.5), math.floor(y + 0.5)
    if lo <= x < hi and 0 <= y < H:
        f[y, x] = v


def text(f, x0, y0=1, lo=0, hi=W):
    for i, ch in enumerate(WORD):
        lx = x0 + i * (5 * SX + GAP)
        for r, row in enumerate(FONT[ch]):
            for c, p in enumerate(row):
                if p == "#":
                    for s in range(SX):
                        put(f, lx + c * SX + s, y0 + r, True, lo, hi)


def ecg(f, k, lo, hi, speed=3):
    """เส้นคลื่นหัวใจวิ่งในช่วง lo..hi"""
    beat = [3, 3, 3, 2, 3, 3, 0, 7, 1, 3, 3, 4, 4, 3] + [3] * 22
    for x in range(lo, hi):
        y = beat[(x - lo - k * speed) % len(beat)]
        put(f, x, y, True, lo, hi)
    head = lo + (k * speed) % (hi - lo)
    for t in range(4):  # หัวเส้นสว่างเป็นจุดวิ่ง
        put(f, head - t, beat[(head - t - lo - k * speed) % len(beat)], True, lo, hi)


def rain(f, drops, lo, hi):
    for d in drops:
        for t in range(d[2]):
            put(f, d[0], d[1] - t, True, lo, hi)
        d[1] += d[3]
        if d[1] - d[2] > H:
            d[0], d[1] = random.randrange(lo, hi), random.uniform(-6, 0)


def eq(f, k, lo, hi, step=4):
    for b, x in enumerate(range(lo + 1, hi - 1, step)):
        h = int(1 + 7 * abs(math.sin(k * 0.33 + b * 0.7) * math.cos(k * 0.11 + b * 0.23)))
        for y in range(H - h, H):
            put(f, x, y, True, lo, hi); put(f, x + 1, y, True, lo, hi)


def rings(f, k, cx, lo, hi):
    for n in range(3):
        r = (k * 1.6 + n * 14) % 42
        for a in range(0, 360, 4):
            put(f, cx + r * math.cos(math.radians(a)), 3.5 + min(3.6, r * 0.25) * math.sin(math.radians(a)), True, lo, hi)


def chevrons(f, k, lo, hi, direction=1):
    for n in range(6):
        base = (k * 3 * direction + n * 20) % (hi - lo)
        for y in range(H):
            off = (abs(y - 3.5) - 0.5) * -direction
            for w in range(2):
                put(f, lo + base + off + w, y, True, lo, hi)


frames = []

# 1) ปิงปอง: ไม้ตีอยู่ปลายซ้าย/ขวา ลูกบอลข้ามกลาง ฝั่งที่ลูกอยู่เกิดประกาย (36 เฟรม)
bx, by, vx, vy = 6.0, 2.0, 13.0, 0.9
for k in range(36):
    f = blank()
    ly = max(0, min(5, by - 1)) if vx < 0 else 3
    ry = max(0, min(5, by - 1)) if vx > 0 else 3
    for t in range(3):
        put(f, 1, ly + t); put(f, 2, ly + t)
        put(f, 227, ry + t); put(f, 228, ry + t)
    for t in range(5):  # หางลูกบอล
        put(f, bx - vx * t * 0.25, by)
    put(f, bx, by - 1 if by > 0 else by + 1)
    bx += vx; by += vy
    if by <= 0 or by >= 7: vy = -vy; by = max(0, min(7, by))
    if bx >= 225: bx, vx = 225 - (bx - 225), -abs(vx)
    if bx <= 4: bx, vx = 4 + (4 - bx), abs(vx)
    frames.append(f)

# 2) ซ้าย: ฝนดาวตก / ขวา: ARTY เลื่อนเข้ามาจากขอบขวาแล้วหยุดกลางฝั่ง (40 เฟรม)
drops = [[random.randrange(L0, L1), random.uniform(-8, 8), random.randint(2, 4), random.uniform(0.4, 1.0)] for _ in range(30)]
for k in range(40):
    f = blank()
    rain(f, drops, L0, L1)
    x = max(RC - TW // 2, R1 - k * 5)
    text(f, x, 1, R0, R1)
    f[:, 114:116] = (k // 4) % 2 == 0  # เส้นแบ่งกลางกะพริบ
    frames.append(f)

# 3) ซ้าย: คลื่นหัวใจ / ขวา: ARTY + แสงวาบ + ดาวระยิบ (44 เฟรม)
for k in range(44):
    f = blank()
    ecg(f, k, L0, L1)
    text(f, RC - TW // 2, 1, R0, R1)
    pos = R0 + (k * 6) % 140 - 10
    for y in range(H):
        for w in range(3):
            x = int(pos + w + (y - 3.5) * 0.8)
            if R0 <= x < R1: f[y, x] = not f[y, x]
    for _ in range(5):
        put(f, random.choice([random.randrange(R0, RC - 26), random.randrange(RC + 26, R1)]), random.randrange(H))
    frames.append(f)

# 4) สลับฝั่ง: ARTY เลื่อนข้ามจากขวาไปซ้าย / ขวากลายเป็น equalizer (30 เฟรม)
for k in range(30):
    f = blank()
    t = min(1, k / 18) ** 2
    x = (RC - TW // 2) * (1 - t) + (LC - TW // 2) * t
    eq(f, k, R0, R1)
    f[:, int(x) - 2:int(x) + TW + 2] = False  # เคลียร์พื้นหลังใต้ตัวอักษร
    text(f, x)
    frames.append(f)

# 5) ซ้าย: ARTY + วงแหวน / ขวา: ลูกศรวิ่งเข้าหากลาง (30 เฟรม)
for k in range(30):
    f = blank()
    rings(f, k, LC, L0, L1)
    f[:, LC - TW // 2 - 2:LC + TW // 2 + 3] = False
    text(f, LC - TW // 2, 1 if k % 10 < 8 else 0, L0, L1)
    chevrons(f, k, R0, R1, direction=-1)
    frames.append(f)

# 6) ปิดท้าย: ซ้ายเติมไฟจากขอบเข้ากลาง, ขวาเติมจากกลางออกขอบ -> แฟลช -> ดับไล่ (24 เฟรม)
for k in range(14):
    f = blank()
    n = int((k + 1) / 14 * 115)
    for y in range(H):
        f[y, 0:min(115, n + (y % 2) * 3)] = True
        f[y, 115:115 + max(0, n - (y % 2) * 3)] = True
    frames.append(f)
frames.append(~blank())
for k in range(9):
    f = ~blank()
    n = int((k + 1) / 9 * 115)
    f[:, 115 - n:115] = False        # ซ้ายดับจากกลางออก
    f[:, 230 - n:230] = False        # ขวาดับจากขอบเข้า
    frames.append(f)


# ---------- export ----------
def encode(f):
    return format(int("".join("1" if v else "0" for v in f.flatten()), 2), "0460x")


def decode(h):
    b = bin(int(h, 16))[2:].zfill(W * H)
    return np.array([c == "1" for c in b]).reshape(H, W)


def render_gif(fr, path, ms=MS, s=6):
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


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    assert 1 <= len(frames) <= MAX_FRAMES
    hexes = [encode(f) for f in frames]
    assert all(len(h) == 460 for h in hexes)
    assert all((decode(h) == f).all() for h, f in zip(hexes, frames))
    doc = {"format": "7xbox-light", "version": 1, "type": "stargate", "name": "Arty Duo", "ms": MS, "frames": hexes}
    json.dump(doc, open(f"{out}/Arty_Duo.7xlight.json", "w"), separators=(",", ":"))
    render_gif(frames, f"{out}/Arty_Duo.gif")
    print(len(frames), "frames,", len(frames) * MS / 1000, "s")
