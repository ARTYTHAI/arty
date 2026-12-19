"""Arty Wave 2: คลื่นแปรรูปต่อเนื่องไม่มีตัดฉาก + ARTY ขยับอยู่บนจอเกือบตลอด

- คลื่น = ผสม 3 รูปแบบ (คลื่นยาว / คลื่นสับ / คลื่นนิ่งจากกลาง) น้ำหนักค่อยๆ หมุนเวียน
  ทุกความเร็วเป็นจำนวนรอบเต็มต่อลูป -> วนกลับมาต่อกันเนียน
- ARTY: โผล่จากน้ำ -> โต้คลื่นไปซ้าย/ขวา -> แยกตัวกระจายเต็มจอ -> ตัวอักษรเป็นคลื่น
  + แสงวาบ -> หมุนทีละตัว -> จมกลับลงน้ำ
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from stargate_lib import W, H, CX, FONT, blank, export

N, MS = 240, 40
WORD, SX = "ARTY", 2
LW = 5 * SX
X = np.arange(W)
Y = np.arange(H)[:, None]
rng = random.Random(5)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def key(k, pts):
    """ค่าระหว่างคีย์เฟรมแบบนุ่ม: pts = [(frame, value), ...]"""
    if k <= pts[0][0]:
        return pts[0][1]
    for (k0, v0), (k1, v1) in zip(pts, pts[1:]):
        if k <= k1:
            return v0 + (v1 - v0) * smooth((k - k0) / (k1 - k0))
    return pts[-1][1]


GLYPH = {ch: np.array([[p == "#" for p in row for _ in range(SX)] for row in FONT[ch]]) for ch in WORD}


def surface(k):
    p = 2 * math.pi * k / N
    w1 = 0.5 + 0.5 * math.cos(p)
    w2 = 0.5 + 0.5 * math.cos(p - 2 * math.pi / 3)
    w3 = 0.5 + 0.5 * math.cos(p - 4 * math.pi / 3)
    d = np.abs(X - CX)
    s1 = 3.0 * np.sin(X * 0.045 - 6 * p)                                   # คลื่นยาว
    s2 = 1.6 * np.sin(X * 0.12 + 9 * p) + 0.9 * np.sin(X * 0.27 - 14 * p)  # คลื่นสับ
    s3 = 3.2 * np.sin(d * 0.11 - 10 * p) * (1 - d / 220)                  # คลื่นจากกลางออกสองฝั่ง
    return 4.3 + (w1 * s1 + w2 * s2 + w3 * s3) / 1.5


def water_frame(k):
    p = 2 * math.pi * k / N
    top = surface(k)
    f = Y >= np.round(top)[None, :]
    f &= ~((Y >= np.round(top)[None, :] + 2) & ((X[None, :] + Y + k) % 3 == 0))  # เนื้อน้ำมีลาย
    back = 1.6 + 1.2 * np.sin(X * 0.06 + 5 * p)                              # ชั้นหลังเส้นประ
    for x in range(0, W, 2):
        y = int(round(back[x]))
        if y < top[x] - 1:
            f[y, x] = True
    for x in range(1, W - 1):  # ละอองบนยอดคลื่น
        if top[x] < 1.6 and top[x] <= top[x - 1] and top[x] <= top[x + 1] and rng.random() < 0.6:
            for _ in range(2):
                yy, xx = int(top[x]) - rng.randint(1, 2), x + rng.randint(-3, 3)
                if 0 <= yy < H and 0 <= xx < W:
                    f[yy, xx] = True
    return f


def text_layer(k):
    """คืน (ตัวอักษร, พื้นที่เคลียร์รอบตัวอักษร)"""
    txt = blank()
    tx = key(k, [(0, 115), (26, 115), (62, 48), (100, 182), (126, 115)])
    gap = key(k, [(126, 3), (142, 40), (162, 40), (178, 3)])
    tw = len(WORD) * LW + (len(WORD) - 1) * gap
    for i, ch in enumerate(WORD):
        g = GLYPH[ch]
        x0 = tx - tw / 2 + i * (LW + gap)
        if k < 26:                                   # โผล่จากน้ำทีละตัว
            y0 = 1 + 8 * (1 - smooth((k - i * 3) / 14))
        elif k >= 214:                               # จมกลับลงน้ำทีละตัว
            y0 = 1 + 8 * smooth((k - 214 - i * 3) / 14)
        elif k < 126 or 142 <= k < 162:              # โยกตามคลื่นตอนโต้คลื่น/กระจาย
            y0 = 0 if math.sin(k * 0.45 + i * 1.3) > 0 else 1
        else:
            y0 = 1
        theta = 2 * math.pi * smooth((k - 188 - i * 4) / 12)  # หมุนทีละตัว
        sc = math.cos(theta)
        for r in range(7):
            for c in range(LW):
                if not g[r, c]:
                    continue
                cc = (c - (LW - 1) / 2) * sc
                x = int(math.floor(x0 + (LW - 1) / 2 + cc + 0.5))
                y = int(math.floor(y0 + r + 0.5))
                if 160 <= k < 176:                    # ตัวอักษรพลิ้วเป็นคลื่นทีละคอลัมน์
                    y -= 1 if math.sin(x * 0.3 - k * 0.7) > 0 else 0
                if 0 <= x < W and 0 <= y < H:
                    txt[y, x] = True
    clear = txt.copy()
    for dy in (-1, 0, 1):
        for dx in (-2, -1, 0, 1, 2):
            clear |= np.roll(np.roll(txt, dy, 0), dx, 1)
    if 176 <= k < 188:                                # แสงวาบเฉียงกวาดผ่านตัวอักษร
        pos = tx - 40 + (k - 176) * 7
        band = (np.abs(X[None, :] - pos - (Y - 3.5) * 0.8) < 1.6) & clear
        txt ^= band
    return txt, clear


frames = []
for k in range(N):
    txt, clear = text_layer(k)
    frames.append((water_frame(k) & ~clear) | txt)

if __name__ == "__main__":
    vis = sum(f.any() for f in [text_layer(k)[0] for k in range(N)])
    print("frames with ARTY visible:", vis, "/", N)
    export(frames, "Arty Wave 2", MS, sys.argv[1] if len(sys.argv) > 1 else ".", "Arty_Wave2")
