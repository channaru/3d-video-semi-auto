"""3D動画(箱キャラ)の場面と小物。新しい場面を作ったら、ここに足して使い回す。

場面: living_room(居間・ちゃぶ台)/ bakery(パン屋)/ supermarket(スーパーのレジ)
小物: bread・tray(パン)/ flyer(求人チラシ)
人  : sit(正座させる)/ crowd_look(その他大勢の見た目をランダムに)/ CUSTOMERS(お客さん3人)
"""
import random

from lib import box, cyl, rot

# ================================================================ 小物

def bread(kind, loc, parent=None, r=0):
    if kind == "loaf":
        o = box("loaf", (0.24, 0.15, 0.13), loc, "#C98A4B", parent, bevel=0.03, rot=(0, 0, r))
        box("loaf_t", (0.20, 0.11, 0.04), (0, 0, 0.07), "#E0AD6B", o, bevel=0.015)
    elif kind == "baguette":
        o = box("bag", (0.40, 0.085, 0.08), loc, "#D9A55E", parent, bevel=0.03, rot=(0, 0, r))
        for dx in (-0.11, 0, 0.11):
            box("bag_c", (0.03, 0.07, 0.01), (dx, 0, 0.04), "#F0CE94", o, bevel=0, rot=(0, 0, 30))
    elif kind == "bun":
        o = cyl("bun", 0.085, 0.085, loc, "#B97A3F", parent, verts=10)
    else:  # melon
        o = cyl("melon", 0.09, 0.09, loc, "#E8D08A", parent, verts=10)
    return o


def tray(loc, kinds, parent=None, w=0.62):
    t = box("tray", (w, 0.34, 0.03), loc, "#8A5A2B", parent, bevel=0.008)
    n = len(kinds)
    for i, k in enumerate(kinds):
        x = (i - (n - 1) / 2) * (w - 0.16) / max(1, n - 1) if n > 1 else 0
        z = 0.085 if k == "loaf" else 0.06
        bread(k, (x, 0, z), t, r=90 if k in ("loaf", "baguette") else 0)
    return t


def living_room():
    for i in range(18):
        box(f"plank{i}", (7.0, 0.40, 0.1), (-0.3, 2.3 - 0.2 - i * 0.40, -0.05),
            "#DDBE92" if i % 2 else "#D5B487", bevel=0.006)
    box("wall_back", (7.0, 0.12, 3.6), (-0.3, 2.36, 1.8), "#F5EEE2", bevel=0)
    box("wall_left", (0.12, 7.0, 3.6), (-2.86, -1.1, 1.8), "#EFE7D9", bevel=0)
    box("base_back", (7.0, 0.04, 0.12), (-0.3, 2.29, 0.06), "#C9A77A", bevel=0)
    box("base_left", (0.04, 7.0, 0.12), (-2.79, -1.1, 0.06), "#C9A77A", bevel=0)
    wx, wz = -1.25, 1.55
    box("win_glass", (1.30, 0.03, 1.20), (wx, 2.29, wz), "#BFE4F8", bevel=0, emit=0.9)
    for dx in (-0.67, 0.67):
        box("win_f", (0.07, 0.07, 1.34), (wx + dx, 2.27, wz), "#FFFFFF", bevel=0)
    for dz in (-0.63, 0.63):
        box("win_f", (1.41, 0.07, 0.07), (wx, 2.27, wz + dz), "#FFFFFF", bevel=0)
    box("win_c", (0.04, 0.05, 1.20), (wx, 2.27, wz), "#FFFFFF", bevel=0)
    box("win_c", (1.30, 0.05, 0.04), (wx, 2.27, wz), "#FFFFFF", bevel=0)
    box("curt_rod", (1.9, 0.04, 0.04), (wx, 2.22, wz + 0.78), "#B98858", bevel=0)
    for dx in (-0.82, 0.82):
        for k in range(3):
            box("curtain", (0.11, 0.07, 1.55), (wx + dx + (k - 1) * 0.11, 2.21 - (k % 2) * 0.02, wz - 0.03),
                "#F3C78E" if k % 2 == 0 else "#EDBB7C", bevel=0.01)
    sx = 1.05
    box("shelf", (1.25, 0.42, 0.62), (sx, 2.08, 0.31), "#B98858")
    box("shelf_d1", (0.56, 0.02, 0.46), (sx - 0.30, 1.86, 0.31), "#A97848", bevel=0)
    box("shelf_d2", (0.56, 0.02, 0.46), (sx + 0.30, 1.86, 0.31), "#A97848", bevel=0)
    box("tv", (0.80, 0.05, 0.48), (sx + 0.05, 2.12, 0.92), "#2B2B30", bevel=0.01)
    box("tv_scr", (0.72, 0.01, 0.40), (sx + 0.05, 2.09, 0.92), "#3C4656", bevel=0)
    box("tv_foot", (0.26, 0.14, 0.04), (sx + 0.05, 2.10, 0.64), "#2B2B30", bevel=0)
    box("cal", (0.34, 0.02, 0.44), (0.05, 2.29, 1.62), "#FFFFFF", bevel=0)
    box("cal_h", (0.34, 0.022, 0.10), (0.05, 2.288, 1.79), "#FF9F4D", bevel=0)
    for r in range(3):
        for c in range(4):
            box("cal_d", (0.04, 0.022, 0.04), (0.05 - 0.105 + c * 0.07, 2.288, 1.68 - r * 0.08), "#C9C3BA", bevel=0)
    px, py = -2.25, 1.75
    box("pot", (0.36, 0.36, 0.34), (px, py, 0.17), "#E9E2D6")
    box("stem", (0.05, 0.05, 0.5), (px, py, 0.55), "#7A5B3A", bevel=0)
    for (dx, dy, dz, s) in ((0, 0, 1.0, 0.46), (0.16, -0.08, 0.80, 0.34), (-0.15, 0.06, 0.74, 0.32), (0.02, 0.12, 1.28, 0.30)):
        box("leaf", (s, s, s * 0.85), (px + dx, py + dy, dz), "#5E9B6A" if dz < 1.2 else "#6FAE78", bevel=0.03)
    box("rug", (2.3, 2.0, 0.02), (0, -0.35, 0.01), "#EEE4D0", bevel=0)
    box("rug_in", (2.0, 1.7, 0.022), (0, -0.35, 0.012), "#E3D5BA", bevel=0)
    TY = -0.62
    box("table", (1.30, 0.80, 0.06), (0, TY, 0.36), "#C08E5C", bevel=0.015)
    for dx in (-0.55, 0.55):
        for dy in (-0.31, 0.31):
            box("tleg", (0.07, 0.07, 0.33), (dx, TY + dy, 0.165), "#A97848", bevel=0.008)
    box("zabuton", (0.66, 0.66, 0.09), (0, 0.02, 0.045), "#5E8F8C", bevel=0.03)
    cyl("cup", 0.055, 0.10, (0.40, TY + 0.10, 0.44), "#6F9E87", verts=10)
    cyl("tea", 0.045, 0.012, (0.40, TY + 0.10, 0.487), "#C8D48A", verts=10)
    return TY


def flyer(TY):
    fl = box("flyer", (0.34, 0.26, 0.008), (-0.02, TY + 0.02, 0.394), "#FFFFFF", bevel=0, rot=(0, 0, 8))
    box("fl_h", (0.30, 0.05, 0.004), (0, 0.085, 0.005), "#FF9F4D", fl, bevel=0)
    for k in range(3):
        box("fl_l", (0.19, 0.016, 0.004), (0.045, 0.03 - k * 0.045, 0.005), "#C9C3BA", fl, bevel=0)
        box("fl_p", (0.07, 0.035, 0.004), (-0.105, 0.03 - k * 0.045, 0.005), "#F3C78E" if k != 1 else "#BFE4F8", fl, bevel=0)


def sit(p):
    rot(p["leg_l"], x=-90)
    rot(p["leg_r"], x=-90)


def bakery():
    """パン屋。奥の壁 y=2.5、カウンターは右奥(1.2, 1.2)、手前左に島の台(-0.9, -0.3)。"""
    for i in range(-7, 8):
        for j in range(-8, 7):
            box("tile", (0.5, 0.5, 0.1), (i * 0.5, j * 0.5, -0.05), "#F1E3C8" if (i + j) % 2 else "#E7CFA6", bevel=0.005)
    box("wall_b", (8, 0.12, 3.6), (0, 2.56, 1.8), "#F8EBD3", bevel=0)
    box("wall_b2", (8, 0.14, 0.9), (0, 2.55, 0.45), "#C9955F", bevel=0)
    box("wall_l", (0.12, 8, 3.6), (-2.9, -0.5, 1.8), "#F3E3C6", bevel=0)
    box("wall_l2", (0.14, 8, 0.9), (-2.89, -0.5, 0.45), "#C9955F", bevel=0)
    # 奥の棚(3段)
    kinds = ["loaf", "bun", "baguette", "melon"]
    for t, z in enumerate((0.55, 1.0, 1.45)):
        box("bshelf", (4.2, 0.42, 0.05), (0, 2.28, z), "#A9743F", bevel=0.006)
        for k in range(6):
            x = -1.75 + k * 0.7
            kk = kinds[(k + t) % 4]
            tr = box("btray", (0.58, 0.32, 0.025), (x, 2.26, z + 0.04), "#7A4E25", bevel=0.006)
            for m in range(2 if kk in ("loaf", "baguette") else 3):
                if kk in ("loaf", "baguette"):
                    bread(kk, ((m - 0.5) * 0.22 if kk == "loaf" else 0, (m - 0.5) * 0.12 if kk == "baguette" else 0, 0.08 if kk == "loaf" else 0.055), tr, r=90 if kk == "loaf" else 0)
                else:
                    bread(kk, ((m - 1) * 0.19, 0, 0.055), tr)
    for x in (-2.1, 2.1):
        box("bpost", (0.06, 0.44, 1.7), (x, 2.28, 0.85), "#8E5F33", bevel=0.006)
    # 看板(パンの絵)
    sg = box("sign", (1.3, 0.05, 0.5), (0, 2.47, 2.25), "#FFF7E6", bevel=0.01)
    box("sign_f", (1.4, 0.04, 0.6), (0, 0.02, 0), "#8E5F33", sg, bevel=0.01)
    box("sign_b", (0.5, 0.04, 0.2), (0, -0.03, -0.03), "#C98A4B", sg, bevel=0.04)
    box("sign_b2", (0.4, 0.04, 0.08), (0, -0.035, 0.09), "#E0AD6B", sg, bevel=0.03)
    # つり下げの明かり
    for x in (-1.3, 0.0, 1.3):
        box("cord", (0.015, 0.015, 1.0), (x, 0.9, 3.0), "#4A4038", bevel=0)
        cyl("lamp", 0.17, 0.16, (x, 0.9, 2.45), "#FFE2A8", verts=12, emit=1.6)
    # カウンター(右奥)
    cx, cy = 1.2, 1.2
    box("counter", (1.7, 0.56, 0.60), (cx, cy, 0.30), "#B98858", bevel=0.012)
    box("counter_t", (1.8, 0.64, 0.05), (cx, cy, 0.625), "#F0E2C6", bevel=0.01)
    box("counter_s", (1.7, 0.02, 0.12), (cx, cy - 0.285, 0.40), "#FF9F4D", bevel=0)
    rg = box("register", (0.30, 0.30, 0.20), (cx + 0.52, cy, 0.75), "#4A4A52", bevel=0.015)
    box("reg_s", (0.22, 0.03, 0.14), (0, -0.10, 0.17), "#9FD8C8", rg, bevel=0, rot=(-20, 0, 0), emit=0.4)
    tray((cx - 0.45, cy - 0.02, 0.665), ["melon", "bun", "melon"], w=0.6)
    # 島の台(手前左)
    ix, iy = -0.9, -0.3
    box("island", (1.25, 0.62, 0.46), (ix, iy, 0.23), "#B98858", bevel=0.012)
    box("island_t", (1.35, 0.72, 0.05), (ix, iy, 0.485), "#F0E2C6", bevel=0.01)
    tray((ix - 0.33, iy, 0.525), ["loaf", "loaf"], w=0.56)
    return (cx, cy), (ix, iy)


def supermarket():
    """スーパーのレジ。カウンターは (0, 0.4)、奥の棚 y=2.7。"""
    for i in range(-7, 8):
        for j in range(-9, 7):
            box("tile", (0.5, 0.5, 0.1), (i * 0.5, j * 0.5, -0.05), "#E9E7E0" if (i + j) % 2 else "#D9DEE0", bevel=0.005)
    box("wall_b", (8, 0.12, 3.6), (0, 3.0, 1.8), "#EEF3F6", bevel=0)
    box("wall_l", (0.12, 9, 3.6), (-3.2, -0.5, 1.8), "#E8EEF2", bevel=0)
    box("band", (8, 0.14, 0.35), (0, 2.99, 2.55), "#FF9F4D", bevel=0)
    # 奥の商品棚
    rnd = random.Random(7)
    cols = ["#E8604C", "#F2B84B", "#5BA86B", "#4C8FD0", "#F0E6D2", "#B77BC0", "#F28CA0", "#6FC3C9"]
    for t, z in enumerate((0.25, 0.75, 1.25, 1.75)):
        box("sshelf", (5.6, 0.45, 0.05), (-0.2, 2.7, z), "#D9DEE2", bevel=0.006)
        x = -2.9
        while x < 2.5:
            w = rnd.choice((0.16, 0.2, 0.24))
            h = rnd.choice((0.22, 0.28, 0.34))
            box("item", (w, 0.26, h), (x + w / 2, 2.66, z + 0.025 + h / 2), rnd.choice(cols), bevel=0.012)
            x += w + 0.03
    for x in (-3.0, 2.6):
        box("spost", (0.06, 0.47, 2.2), (x, 2.7, 1.1), "#C3CACF", bevel=0.006)
    # レジ台
    box("lane", (1.9, 0.62, 0.58), (0, 0.4, 0.29), "#E8E4DC", bevel=0.012)
    box("lane_f", (1.9, 0.02, 0.14), (0, 0.085, 0.36), "#FF9F4D", bevel=0)
    box("belt", (1.15, 0.44, 0.02), (-0.32, 0.4, 0.59), "#3A3A40", bevel=0)
    rg = box("register", (0.34, 0.32, 0.24), (0.66, 0.46, 0.70), "#4A4A52", bevel=0.015)
    box("reg_s", (0.26, 0.03, 0.17), (0, 0.11, 0.2), "#9FD8C8", rg, bevel=0, rot=(20, 0, 0), emit=0.4)
    # かご
    bk = box("basket", (0.42, 0.30, 0.04), (-0.45, 0.38, 0.62), "#D9534B", bevel=0.008)
    for (dx, dy, hgt) in ((-0.19, 0, 0.16), (0.19, 0, 0.16)):
        box("bk_s", (0.03, 0.30, hgt), (dx, dy, hgt / 2), "#D9534B", bk, bevel=0)
    for dy in (-0.14, 0.14):
        box("bk_s", (0.42, 0.03, 0.16), (0, dy, 0.08), "#D9534B", bk, bevel=0)
    box("g1", (0.12, 0.10, 0.20), (-0.09, 0.02, 0.12), "#5BA86B", bk, bevel=0.012)
    box("g2", (0.10, 0.10, 0.14), (0.07, -0.04, 0.09), "#F2B84B", bk, bevel=0.012)
    cyl("g3", 0.05, 0.16, (0.08, 0.08, 0.14), "#F0E6D2", bk, verts=10)


CROWD_HAIR = [("#A39A92", "#8C837B"), ("#5A463A", "#463529"), ("#2F2A28", "#1F1B1A"), ("#8A6E57", "#6E5542"), ("#C9C3BC", "#AFA9A2")]
CROWD_TOP = ["#8FB7D9", "#B9A7D9", "#9CCBA8", "#E7B8C8", "#E8D08A", "#9FC9C9", "#D9B596"]
CROWD_PANTS = ["#5A6273", "#6E5F52", "#48566B", "#7A6A5E"]


def crowd_look(rnd, work):
    h = rnd.choice(CROWD_HAIR)
    return dict(hair=h[0], hair_dark=h[1], top=rnd.choice(CROWD_TOP), inner=None, pants=rnd.choice(CROWD_PANTS),
                shoes="#6A5545", glasses="#5A4634" if rnd.random() < 0.25 else None, cheek="#F2A79B", mouth="#B5574F",
                style=rnd.choice(["bob", "bob", "long", "bun", "short"]), apron="#FF9F4D" if work else None)


CUSTOMERS = [
    dict(hair="#5A463A", hair_dark="#463529", top="#8FB7D9", inner=None, pants="#5A6273", shoes="#6A5545", glasses=None,
         cheek="#F2A79B", mouth="#B5574F", style="long"),
    dict(hair="#2F2A28", hair_dark="#1F1B1A", top="#9CCBA8", inner=None, pants="#6E5F52", shoes="#3A322D", glasses=None,
         cheek="#F0B39E", mouth="#8E4A40", style="short"),
    dict(hair="#C9C3BC", hair_dark="#AFA9A2", top="#B9A7D9", inner=None, pants="#48566B", shoes="#6A5545", glasses="#5A4634",
         cheek="#F2A79B", mouth="#B5574F", style="bun"),
]
