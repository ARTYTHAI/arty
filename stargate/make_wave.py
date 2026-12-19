"""แอนิเมชัน Stargate ธีม 'คลื่น' แบบอลังการ (230x8, ไม่เกิน 240 เฟรม)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from stargate_lib import W, H, CX, blank, put, text_mask, export

MS = 40
random.seed(21)
X = np.arange(W)[None, :]
Y = np.arange(H)[:, None]
frames = []


def fill_below(top):
    """ไฟติดทุกจุดที่อยู่ใต้ผิวน้ำ top[x]"""
    return Y >= np.asarray(top)[None, :]


# 1) ทะเลสงบ -> คลื่นก่อตัว: เส้นเดียว แอมพลิจูดค่อยๆ โตจนเต็มจอ (28 เฟรม)
for k in range(28):
    f = blank()
    amp = 3.6 * (k / 27) ** 1.4
    for x in range(W):
        y = 3.5 + amp * math.sin(x * (0.05 + 0.04 * k / 27) - k * 0.45)
        put(f, x, y)
        if k > 10:
            put(f, x, y + 1)
    frames.append(f)

# 2) ทะเล 3 ชั้น (parallax): ชั้นหลังเส้นบาง, ชั้นกลางลายตาข่าย, ชั้นหน้าทึบวิ่งเร็ว (32 เฟรม)
for k in range(32):
    xs = np.arange(W)
    back = 1.5 + 1.3 * np.sin(xs * 0.05 + k * 0.15)
    mid = 3.5 + 1.6 * np.sin(xs * 0.09 - k * 0.3)
    front = 5.6 + 1.6 * np.sin(xs * 0.14 - k * 0.6 + 1) + 0.6 * np.sin(xs * 0.31 - k * 0.9)
    f = blank()
    for x in range(W):
        put(f, x, back[x])
    f |= fill_below(mid) & ((X + Y + k) % 2 == 0)
    f |= fill_below(front)
    frames.append(f)

# 3) คลื่นสองลูกวิ่งสวนกันจากซ้าย-ขวา ซ้อนกันแบบ XOR -> ลายแทรกสอด (30 เฟรม)
for k in range(30):
    xs = np.arange(W)
    t1 = 3.5 + 3.2 * np.sin(xs * 0.11 - k * 0.55)
    t2 = 3.5 + 3.2 * np.sin(xs * 0.07 + k * 0.45 + 2)
    frames.append(fill_below(t1) ^ fill_below(t2))

# 4) สึนามิ: ยอดคลื่นยักษ์ก่อตัวจากขวา ถล่มไปทางซ้าย มีละอองน้ำกระเซ็น (34 เฟรม)
spray = []
for k in range(34):
    p = 250 - k * 8.5  # ตำแหน่งยอดคลื่น
    xs = np.arange(W)
    w = np.where(xs < p, 5.0, 28.0)  # ด้านหน้าชัน ด้านหลังลาด
    h = 8.5 * np.exp(-((xs - p) / w) ** 2)
    sea = 6.8 + 0.5 * np.sin(xs * 0.4 + k)
    f = fill_below(sea - h)
    for _ in range(7):  # ละอองจากยอดคลื่น
        spray.append([p - 2, random.uniform(-1, 1), random.uniform(-4.5, -1.5), random.uniform(-0.9, 0.1)])
    for s in spray:
        put(f, s[0], s[1])
        s[0] += s[2]; s[1] += s[3]; s[3] += 0.25
    spray = [s for s in spray if s[1] < H and s[0] > -2]
    foam = (xs > p + 6) & (np.random.default_rng(k).random(W) < 0.25)
    f[5:7, :] |= foam[None, :] & ((Y[5:7] + k) % 2 == 0)
    frames.append(f)

# 5) หยดน้ำตกกลางจอ -> ระลอกวงแหวนกระจายออกไปสองฝั่ง (30 เฟรม)
for k in range(30):
    f = blank()
    if k < 5:
        put(f, CX, k * 1.6); put(f, CX + 1, k * 1.6)
    else:
        t = k - 5
        d = np.sqrt((X - CX) ** 2 + ((Y - 3.5) * 5) ** 2)
        val = np.sin(d * 0.45 - t * 1.1) * np.exp(-d / 140)
        f = (val > 0.45) & (d < t * 6 + 4)
        if t < 3:
            f[:, int(CX) - 3 + t:int(CX) + 5 - t] = True  # กระเซ็นตอนกระทบ
    frames.append(f)

# 6) พลาสมาน้ำวน: ผลรวมไซน์หลายชั้น ตัดเป็นเส้นชั้นความสูง (34 เฟรม)
for k in range(34):
    cx = CX + 70 * math.sin(k * 0.12)
    v = (np.sin(X * 0.07 + k * 0.3) + np.sin(X * 0.05 + Y * 0.7 - k * 0.4)
         + np.sin(np.sqrt(((X - cx) * 0.12) ** 2 + ((Y - 3.5) * 0.8) ** 2) * 1.6 - k * 0.5))
    frames.append(np.abs(np.sin(v * 2.0)) > 0.72)

# 7) เกลียว DNA สองเส้นหมุนตัด มีขั้นบันไดเชื่อม (24 เฟรม)
for k in range(24):
    f = blank()
    for x in range(W):
        ph = x * 0.13 - k * 0.5
        y1, y2 = 3.5 + 3.5 * math.sin(ph), 3.5 - 3.5 * math.sin(ph)
        front1 = math.cos(ph) > 0
        put(f, x, y1); put(f, x, y2)
        put(f, x, y1 + (0.6 if front1 else 0)); put(f, x, y2 + (0 if front1 else 0.6))
        if x % 6 == 0:
            for y in range(int(min(y1, y2)) + 1, int(max(y1, y2))):
                if y % 2 == 0:
                    put(f, x, y)
    frames.append(f)

# 8) น้ำลดลง เผยตัวอักษร ARTY (ใต้น้ำตัวอักษรเป็นรูมืด) แล้วค้างไว้ (16 + 4 เฟรม)
txt = text_mask("ARTY")
for k in range(16):
    lvl = -1.5 + k * 0.65
    top = lvl + 1.0 * np.sin(np.arange(W) * 0.15 - k * 0.7)
    frames.append(txt ^ fill_below(top))
for k in range(4):
    frames.append(txt.copy())

if __name__ == "__main__":
    export(frames, "Arty Wave", MS, sys.argv[1] if len(sys.argv) > 1 else ".", "Arty_Wave")
