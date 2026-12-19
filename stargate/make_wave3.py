"""Arty Wave 3: คลื่นพื้นหลัง 'แปลงร่าง' ต่อเนื่องหลายรูปแบบ + ARTY แบบเดียวกับ Wave 2

แต่ละรูปแบบคลื่นเขียนเป็นสนามค่าต่อเนื่อง F(x,y) (ไฟติดเมื่อ F > 0)
ช่วงเปลี่ยนรูปแบบ = ผสม F ของสองแบบแบบค่อยเป็นค่อยไป -> รูปทรงหลอมละลายเข้าหากัน ไม่ใช่ตัดภาพ
ลำดับ: ทะเลทึบ -> ริบบิ้นคู่ -> คลื่นสวนตัดกัน -> ระลอกจากกลาง -> เกลียว DNA -> น้ำวน -> คลื่นสับ -> (วนกลับ)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from stargate_lib import W, H, CX, export
from make_wave2 import N, MS, text_layer, smooth

X = np.arange(W)[None, :].astype(float)
Y = np.arange(H)[:, None].astype(float)
C = lambda a: np.clip(a, -1, 1)


def sea_fill(p, k):
    top = 4.3 + 3.0 * np.sin(X * 0.045 - 6 * p) + 0.6 * np.sin(X * 0.2 + 10 * p)
    return C((Y - top) / 1.5 - 1.6 * ((Y > top + 2) & ((X + Y + k) % 3 == 0)))


def ribbons(p, k):
    y1 = 2.3 + 2.0 * np.sin(X * 0.08 - 8 * p)
    y2 = 5.2 + 2.0 * np.sin(X * 0.06 + 7 * p + 1)
    return C(1 - np.minimum(np.abs(Y - y1), np.abs(Y - y2)) / 0.8)


def crossing(p, k):
    t1 = 3.5 + 3.4 * np.sin(X * 0.11 - 12 * p)
    t2 = 3.5 + 3.4 * np.sin(X * 0.07 + 9 * p + 2)
    return C(-(Y - t1) * (Y - t2) / 3)


def ripples(p, k):
    d = np.sqrt((X - CX) ** 2 + ((Y - 3.5) * 5) ** 2)
    return C((np.sin(d * 0.4 - 14 * p) - 0.35) * 1.6)


def helix(p, k):
    ph = X * 0.13 - 5 * p
    y1, y2 = 3.5 + 3.6 * np.sin(ph), 3.5 - 3.6 * np.sin(ph)
    f = 1 - np.minimum(np.abs(Y - y1), np.abs(Y - y2)) / 0.9
    # ขั้นบันไดเลื่อนไปพร้อมเกลียว
    rung = ((np.mod(ph, 0.78) < 0.13) & (Y > np.minimum(y1, y2)) & (Y < np.maximum(y1, y2)) & (Y % 2 == 0))
    return C(np.where(rung, 0.6, f))


def plasma(p, k):
    cx = CX + 70 * math.sin(p)
    v = (np.sin(X * 0.07 + 4 * p) + np.sin(X * 0.05 + Y * 0.7 - 5 * p)
         + np.sin(np.sqrt(((X - cx) * 0.12) ** 2 + ((Y - 3.5) * 0.8) ** 2) * 1.6 - 6 * p))
    return C((np.abs(np.sin(v * 2.0)) - 0.72) * 3)


def choppy(p, k):
    top = 5.0 + 1.6 * np.sin(X * 0.14 - 16 * p) + 0.9 * np.sin(X * 0.31 + 18 * p)
    return C((Y - top) / 1.5 - 1.6 * ((Y > top + 1) & ((X + Y) % 2 == 0)))


STYLES = [sea_fill, ribbons, crossing, ripples, helix, plasma, choppy]
SEG = N / len(STYLES)   # ~34 เฟรมต่อรูปแบบ
MORPH = 0.4             # 40% ท้ายของแต่ละช่วง (~14 เฟรม) ใช้หลอมเข้ารูปแบบถัดไป


def water(k):
    p = 2 * math.pi * k / N
    u = k / SEG
    i = int(u) % len(STYLES)
    a = smooth((u - int(u) - (1 - MORPH)) / MORPH)
    F = (1 - a) * STYLES[i](p, k)
    if a > 0:
        F = F + a * STYLES[(i + 1) % len(STYLES)](p, k)
    return F > 0


frames = []
for k in range(N):
    txt, clear = text_layer(k)
    frames.append((water(k) & ~clear) | txt)

if __name__ == "__main__":
    export(frames, "Arty Wave 3", MS, sys.argv[1] if len(sys.argv) > 1 else ".", "Arty_Wave3")
