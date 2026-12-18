"""お手本「もしも60歳から仕事を始めたら」: カットごとの場面と動き(9カット・35秒)。
新しい動画は、このフォルダをコピーして場面と動きを書き換える。
共通の部品は ../common/(lib.py・sets.py)。カットの長さは project.json の shots_json に書く。
書き出し: python ../common/render3d.py example <stills|final|preview|shadow> [カット名…]
"""
import random

import lib
from lib import box, cyl, key, rot
from sets import CUSTOMERS, bakery, bread, crowd_look, flyer, living_room, sit, supermarket, tray

FPS = 30


def fr(sec):  # カットの中の秒 → フレーム
    return max(1, int(round(sec * FPS)) + 1)


# ================================================================ カット

def s1(N):
    TY = living_room()
    flyer(TY)
    box("phone", (0.085, 0.17, 0.012), (-0.42, TY + 0.06, 0.396), "#2B2B30", bevel=0, rot=(0, 0, -14))
    p = lib.character("tanaka", lib.TANAKA, loc=(0, 0.02, 0.09 + 0.09 - 0.34))
    sit(p)
    rot(p["arm_l"], x=-66, z=-6)
    rot(p["arm_r"], x=-66, z=6)
    rot(p["body"], x=-3)
    # チラシを見ている → 顔を上げて考える
    key(p["head"], 1, rot=(14, 0, 4))
    key(p["head"], fr(0.9), rot=(14, 0, 4))
    key(p["head"], fr(1.5), rot=(-9, 0, 20))
    key(p["head"], fr(2.6), rot=(-9, 0, 20))
    key(p["head"], fr(3.2), rot=(-6, 8, 14))
    key(p["head"], N, rot=(-6, 8, 14))
    lib.sun()
    lib.area((2.6, -3.0, 2.2), (0, 0, 0.8), size=3.0, strength=90, col="#EAF2FF")
    cam = lib.camera((1.75, -3.55, 1.62), (-0.05, -0.15, 0.93), lens=50)
    lib.cam_move(cam, 1, N, (1.95, -3.95, 1.70), (-0.05, -0.15, 0.78), (1.60, -3.20, 1.56), (-0.05, -0.15, 0.78))


def s2(N):
    (cx, cy), _ = bakery()
    t = lib.character("tencho", lib.TENCHO, loc=(cx - 0.15, cy + 0.62, 0))
    p = lib.character("tanaka", lib.TANAKA, loc=(cx - 0.44, cy - 1.05, 0), yaw=180)
    rot(p["head"], x=-6)
    # 店長: うなずいて、手を広げて迎える
    rot(t["head"], x=0)
    lib.talk(t, fr(0.25), fr(1.68))
    key(t["arm_l"], 1, rot=(0, 0, 0))
    key(t["arm_r"], 1, rot=(0, 0, 0))
    key(t["arm_l"], fr(0.45), rot=(-30, -55, 0))
    key(t["arm_r"], fr(0.45), rot=(-30, 55, 0))
    key(t["arm_l"], N, rot=(-30, -50, 0))
    key(t["arm_r"], N, rot=(-30, 50, 0))
    lib.nod(t, fr(0.9), n=2, amp=14, period=12)
    # 田中さん: 小さくとび上がって喜ぶ
    lib.hop(p, fr(1.15), h=0.13, period=10, n=2)
    key(p["arm_l"], fr(1.0), rot=(0, 0, 0))
    key(p["arm_r"], fr(1.0), rot=(0, 0, 0))
    key(p["arm_l"], fr(1.3), rot=(0, -150, 0))
    key(p["arm_r"], fr(1.3), rot=(-25, 0, 0))
    lib.sun((48, 0, 28), 2.0)
    lib.area((0.2, -2.5, 2.4), (cx, cy, 0.8), size=3.0, strength=100, col="#FFF1DC")
    cam = lib.camera((0, 0, 0), (0, 1, 0), lens=42)
    lib.cam_move(cam, 1, N, (cx + 0.95, cy - 3.25, 1.55), (cx - 0.15, cy + 0.5, 0.64),
                 (cx + 0.80, cy - 2.85, 1.50), (cx - 0.15, cy + 0.5, 0.66))


def s3(N, part):
    """NO3 データ。20人が並び、半分がエプロン(働いている)。part='a' 引いて全体、'b' 田中さんに寄る。"""
    box("floor", (40, 40, 0.1), (0, 8, -0.05), "#F6EEDF", bevel=0)
    box("back", (40, 0.2, 14), (0, 13, 7), "#FBF4E6", bevel=0)
    rnd = random.Random(3)
    xs = (-1.125, -0.375, 0.375, 1.125)
    people = {}
    for r in range(6):
        for c in range(4):
            work = (r + c) % 2 == 0
            pos = (xs[c], r * 1.15, 0)
            if r == 0 and c == 1:
                look = dict(lib.TANAKA, apron="#FF9F4D")
                name = "tanaka"
            else:
                look = crowd_look(rnd, work)
                name = f"p{r}{c}"
            q = lib.character(name, look, loc=pos)
            people[(r, c)] = q
            if work:
                box("mark", (0.70, 0.86, 0.02), (pos[0], pos[1], 0.01), "#FFC48A", bevel=0)
            lib.sway(q["head"], 1 + rnd.randint(0, 20), N, axis=2, amp=rnd.choice((3, 4, 5)), period=rnd.choice((44, 52, 60)))
    tk = people[(0, 1)]
    ap = tk["apron"]
    lib.sun((50, 0, -25), 2.4)
    cam = lib.camera((0, -5, 2), (0, 1, 0.6), lens=35)
    if part == "a":
        key(ap, 1, scale=0.001)
        # 働いている人が順に手を上げる
        order = sorted([k for k in people if (k[0] + k[1]) % 2 == 0], key=lambda k: (k[0], k[1]))
        for i, k in enumerate(order):
            q = people[k]
            f0 = fr(1.3) + i * 3
            arm = q["arm_l"] if k[1] >= 2 else q["arm_r"]
            sgn = -1 if k[1] >= 2 else 1
            key(arm, f0, rot=(0, 0, 0))
            key(arm, f0 + 7, rot=(0, sgn * 158, 0))
            key(arm, N, rot=(0, sgn * 158, 0))
        lib.cam_move(cam, 1, N, (0.0, -3.0, 1.6), (0.0, 0.9, 0.70), (0.0, -3.6, 6.6), (0.0, 2.75, 0.4))
    else:
        for k in people:
            if (k[0] + k[1]) % 2 == 0:
                q = people[k]
                rot(q["arm_l"] if k[1] >= 2 else q["arm_r"], y=(-158 if k[1] >= 2 else 158))
        # 田中さんにエプロンがポンと付く → 手を上げる
        key(ap, 1, scale=0.001)
        key(ap, fr(0.50), scale=0.001)
        key(ap, fr(0.68), scale=1.25)
        key(ap, fr(0.80), scale=1.0)
        lib.hop(tk, fr(0.55), h=0.14, period=10, n=1)
        key(tk["arm_r"], fr(1.25), rot=(0, 0, 0))
        key(tk["arm_r"], fr(1.5), rot=(0, 158, 0))
        key(tk["arm_r"], N, rot=(0, 158, 0))
        lib.nod(tk, fr(1.9), n=1, amp=10, period=14)
        lib.cam_move(cam, 1, N, (0.55, -3.0, 1.25), (-0.33, 0.2, 0.50), (0.25, -2.35, 1.12), (-0.36, 0.1, 0.56))
        cam.data.lens = 45


def s4(N):
    (cx, cy), (ix, iy) = bakery()
    p = lib.character("tanaka", lib.TANAKA_WORK, loc=(ix + 0.18, iy + 0.62, 0))
    t = lib.character("tencho", lib.TENCHO, loc=(ix + 0.92, iy + 0.92, 0), yaw=-28)
    # 田中さん: パンを1つずつていねいに並べる
    tr = tray((ix + 0.30, iy, 0.525), [], w=0.56)
    b1 = bread("loaf", (-0.12, 0, 0.085), tr, r=90)
    b2 = bread("loaf", (0.12, 0, 0.085), tr, r=90)
    rot(p["head"], x=16)
    key(p["arm_r"], 1, rot=(-40, 0, 0))
    key(p["arm_l"], 1, rot=(-40, 0, 0))
    for i, (b, f0) in enumerate(((b1, fr(0.5)), (b2, fr(1.9)))):
        key(b, 1, scale=0.001)
        key(b, f0 + 5, scale=0.001)
        key(b, f0 + 9, scale=1.0)
        arm = p["arm_r"] if i == 0 else p["arm_l"]
        key(arm, f0 - 6, rot=(-40, 0, 0))
        key(arm, f0 + 6, rot=(-78, 0, 0))
        key(arm, f0 + 18, rot=(-40, 0, 0))
    lib.nod(p, fr(2.75), n=1, amp=6, period=12)
    # 店長: 田中さんのほうを見て話す
    rot(t["head"], z=-24, x=4)
    lib.talk(t, fr(0.25), fr(3.0))
    key(t["arm_l"], 1, rot=(0, 0, 0))
    key(t["arm_l"], fr(0.6), rot=(-55, -25, 0))
    key(t["arm_l"], fr(2.6), rot=(-50, -25, 0))
    lib.nod(t, fr(1.7), n=2, amp=9, period=14)
    lib.sun((48, 0, 28), 2.0)
    lib.area((-0.5, -3.0, 2.4), (ix, iy, 0.8), size=3.0, strength=150, col="#FFF1DC")
    cam = lib.camera((0, 0, 0), (0, 1, 0), lens=42)
    lib.cam_move(cam, 1, N, (ix + 1.15, iy - 3.35, 1.42), (ix + 0.60, iy + 0.55, 0.50),
                 (ix + 0.75, iy - 3.15, 1.38), (ix + 0.55, iy + 0.55, 0.50))


def s5(N):
    (cx, cy), (ix, iy) = bakery()
    p = lib.character("tanaka", lib.TANAKA_WORK, loc=(ix + 0.18, iy + 0.62, 0))
    tray((ix + 0.30, iy, 0.525), ["loaf", "loaf"], w=0.56)
    # できたてのパンのトレーを持って、にっこり
    tr = tray((0, -0.43, 0.27), ["bun", "melon", "bun"], parent=p["body"], w=0.52)
    rot(p["arm_l"], x=-72, z=-4)
    rot(p["arm_r"], x=-72, z=4)
    key(p["head"], 1, rot=(4, 0, 0))
    key(p["head"], fr(0.8), rot=(-4, 0, 10))
    key(p["head"], fr(2.0), rot=(-4, 0, -6))
    key(p["head"], N, rot=(-3, 0, 6))
    lib.hop(p, fr(1.9), h=0.05, period=12, n=1)
    lib.sun((48, 0, 28), 2.0)
    lib.area((-0.5, -3.0, 2.4), (ix, iy, 0.8), size=3.0, strength=150, col="#FFF1DC")
    cam = lib.camera((0, 0, 0), (0, 1, 0), lens=50)
    lib.cam_move(cam, 1, N, (ix + 0.95, iy - 2.55, 1.28), (ix + 0.16, iy + 0.6, 0.64),
                 (ix + 0.55, iy - 1.95, 1.22), (ix + 0.17, iy + 0.6, 0.70))


def _register_cast(talk_range=None, N=100):
    supermarket()
    p = lib.character("tanaka", lib.TANAKA_WORK, loc=(0.30, 1.02, 0))
    cs = []
    for i, (x, y, yw) in enumerate(((-0.42, -0.42, 180), (-0.30, -1.40, 176), (-0.52, -2.35, 184))):
        cs.append(lib.character(f"cust{i}", CUSTOMERS[i], loc=(x, y, 0), yaw=yw))
    t = lib.character("tencho", lib.TENCHO_SUPER, loc=(1.00, 1.50, 0), yaw=-22)
    return p, cs, t


def s6(N):
    p, cs, t = _register_cast()
    # 田中さん: お客さんに話しかけながら手を動かす
    rot(p["head"], z=-12, x=4)
    lib.talk(p, fr(0.3), fr(1.2), step=4)
    lib.talk(p, fr(2.2), fr(3.0), step=4)
    key(p["arm_r"], 1, rot=(-50, 0, 0))
    key(p["arm_r"], fr(0.9), rot=(-75, 20, 0))
    key(p["arm_r"], fr(1.8), rot=(-50, 0, 0))
    key(p["arm_r"], fr(2.7), rot=(-75, 20, 0))
    key(p["arm_r"], N, rot=(-50, 0, 0))
    rot(p["arm_l"], x=-40)
    lib.nod(p, fr(1.3), n=1, amp=8, period=14)
    # お客さん: うなずく・体をゆらす
    lib.nod(cs[0], fr(0.9), n=2, amp=10, period=16)
    lib.hop(cs[0], fr(2.3), h=0.05, period=12, n=1)
    lib.sway(cs[1]["body"], 1, N, axis=2, amp=4, period=50)
    lib.sway(cs[2]["head"], 8, N, axis=2, amp=6, period=44)
    # 店長: 列を見ながら話す
    rot(t["head"], z=-26)
    lib.talk(t, fr(0.25), fr(3.43))
    key(t["arm_r"], 1, rot=(0, 0, 0))
    key(t["arm_r"], fr(0.7), rot=(-60, 30, 0))
    key(t["arm_r"], N, rot=(-55, 30, 0))
    lib.sun((50, 0, 30), 1.7, col="#FFFFFF")
    lib.area((0.5, -3.0, 2.6), (0, 0.4, 0.8), size=3.5, strength=70, col="#F4F8FF")
    cam = lib.camera((0, 0, 0), (0, 1, 0), lens=38)
    lib.cam_move(cam, 1, N, (1.05, -3.35, 1.85), (0.22, 0.60, 0.56), (0.80, -3.0, 1.72), (0.24, 0.62, 0.60))


def s7(N):
    p, cs, t = _register_cast()
    t["root"].location = (2.6, 2.0, 0)
    # 田中さんの寄り: にっこりして手をふる。お客さんも手をふり返す
    key(p["head"], 1, rot=(2, 0, -14))
    key(p["head"], fr(1.0), rot=(-3, 6, -10))
    key(p["head"], N, rot=(-3, -4, -14))
    key(p["arm_l"], 1, rot=(-40, 0, 0))
    key(p["arm_l"], fr(0.5), rot=(0, -150, 0))
    f = fr(0.5)
    i = 0
    while f < N:
        key(p["arm_l"], f, rot=(0, -150 if i % 2 == 0 else -125, 0))
        f += 7
        i += 1
    rot(p["arm_r"], x=-45)
    c = cs[0]
    key(c["arm_r"], fr(0.9), rot=(0, 0, 0))
    key(c["arm_r"], fr(1.25), rot=(0, 150, 0))
    f = fr(1.25)
    i = 0
    while f < N:
        key(c["arm_r"], f, rot=(0, 150 if i % 2 == 0 else 125, 0))
        f += 7
        i += 1
    lib.hop(c, fr(1.0), h=0.07, period=12, n=1)
    lib.nod(cs[1], fr(1.6), n=2, amp=9, period=16)
    lib.sun((50, 0, 30), 1.7, col="#FFFFFF")
    lib.area((0.5, -3.0, 2.6), (0, 0.4, 0.8), size=3.5, strength=70, col="#F4F8FF")
    cam = lib.camera((0, 0, 0), (0, 1, 0), lens=45)
    lib.cam_move(cam, 1, N, (0.95, -2.05, 1.45), (0.12, 1.0, 0.62), (0.80, -1.65, 1.38), (0.14, 1.0, 0.67))


def s8(N):
    TY = living_room()
    p = lib.character("tanaka", lib.TANAKA, loc=(0, 0.02, 0.09 + 0.09 - 0.34))
    sit(p)
    rot(p["body"], x=-3)
    # スマホを持って見る → 顔を上げて、こちらに見せる
    ph = box("phone", (0.13, 0.02, 0.24), (0, -0.09, -0.36), "#2B2B30", p["arm_r"], bevel=0.008)
    box("ph_scr", (0.115, 0.006, 0.215), (0, -0.012, 0), "#FF9F4D", ph, bevel=0, emit=0.5)
    box("ph_ic", (0.06, 0.006, 0.06), (0, -0.017, 0.02), "#333333", ph, bevel=0)
    box("ph_ic2", (0.04, 0.006, 0.03), (0, -0.02, 0.012), "#FFFFFF", ph, bevel=0)
    rot(p["arm_l"], x=-66, z=-6)
    key(p["arm_r"], 1, rot=(-95, 0, 22))
    key(p["arm_r"], fr(1.6), rot=(-95, 0, 22))
    key(p["arm_r"], fr(2.1), rot=(-128, 0, -8))
    key(p["arm_r"], N, rot=(-128, 0, -8))
    key(p["head"], 1, rot=(10, 0, -10))
    key(p["head"], fr(1.5), rot=(10, 0, -10))
    key(p["head"], fr(2.1), rot=(-6, 0, 18))
    key(p["head"], fr(4.0), rot=(-6, 0, 18))
    key(p["head"], fr(4.6), rot=(-4, 6, 12))
    key(p["head"], N, rot=(-4, -4, 16))
    lib.hop(p, fr(2.15), h=0.05, period=12, n=1)
    lib.nod(p, fr(5.2), n=2, amp=8, period=16)
    cyl("cup", 0.055, 0.10, (0.40, TY + 0.10, 0.44), "#6F9E87", verts=10)
    lib.sun()
    lib.area((2.6, -3.0, 2.2), (0, 0, 0.8), size=3.0, strength=90, col="#EAF2FF")
    cam = lib.camera((0, 0, 0), (0, 1, 0), lens=50)
    lib.cam_move(cam, 1, N, (1.45, -3.0, 1.50), (-0.05, -0.15, 0.69), (1.85, -3.75, 1.66), (-0.05, -0.15, 0.66))


BUILD = {"s1": s1, "s2": s2, "s3a": lambda n: s3(n, "a"), "s3b": lambda n: s3(n, "b"),
         "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8}
