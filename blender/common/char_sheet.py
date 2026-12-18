"""主人公の見本(正面・斜め・横・後ろ)を1枚に出す。★1 で台本と一緒に確認してもらう。

blender -b -P char_sheet.py -- <動画のフォルダ> <見た目の名前> <出力png> [2つ目の見た目の名前]
- 見た目の名前: 動画のフォルダの shots.py か、共通の lib.py にある辞書の名前(例: TANAKA)
- 2つ目を渡すと、下の段に並べる(仕事着・相手役など)
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index("--") + 1:]
proj, out = os.path.abspath(a[0]), a[2]
names = [a[1]] + a[3:4]
sys.path.insert(0, HERE)
sys.path.insert(0, proj)
import lib  # noqa: E402

shots = importlib.import_module("shots")
lib.reset()
lib.BLOB_SHADOW = True
lib.setup_render(1920, 1080 if len(names) == 1 else 1500, samples=24, raytrace=False)
lib.box("floor", (14, 10, 0.1), (0, 0, -0.05), "#EFE7DA", bevel=0)
lib.box("wall", (14, 0.1, 8), (0, 2.0, 4), "#F6F1E7", bevel=0)
for row, nm in enumerate(names):
    look = getattr(shots, nm, None) or getattr(lib, nm)
    for i, yaw in enumerate((0, -35, -90, 180)):
        p = lib.character(f"c{row}{i}", look, loc=(-1.65 + i * 1.1, 0, row * 1.75), yaw=yaw)
        if i == 1:
            lib.rot(p["arm_l"], x=-25)
            lib.rot(p["head"], z=10)
    if row:
        lib.box("step", (5.2, 1.2, 0.06), (0, 0, row * 1.75 - 0.03), "#E6DCCB", bevel=0)
lib.sun()
lib.set_shadow("0")
zc = 0.64 + (len(names) - 1) * 0.875
lib.camera((0, -9.5 if len(names) == 1 else -13.0, zc + 0.56), (0, 0, zc), lens=70)
lib.render(out)
