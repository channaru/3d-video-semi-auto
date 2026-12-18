"""Blender の中で動く入口。1カットを書き出す(ふだんは render3d.py から呼ぶ)。

blender -b -P run_shot.py -- <動画のフォルダ> <カット名> <出力先> [still=<フレーム>] [w=720] [samples=6]
                             [shadow=0|sun|1] [blob=1] [rt=0] [bake=1] [join=1] [f0=1] [f1=N]
- 動画のフォルダ(blender/<動画>/)の shots.py にある BUILD[カット名](N) で場面と動きを作る
- カットの長さ N は、project.json の shots_json(Remotion と同じ json)から読む
- 出力先: アニメのときはフォルダ(f_0001.jpg…)、still のときは png のパス
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index("--") + 1:]
proj, shot, out = os.path.abspath(a[0]), a[1], a[2]
opt = dict(x.split("=", 1) for x in a[3:])
sys.path.insert(0, HERE)
sys.path.insert(0, proj)
import lib  # noqa: E402

cfg = json.load(open(os.path.join(proj, "project.json"), encoding="utf-8"))
root = os.path.abspath(os.path.join(HERE, "..", ".."))  # プロジェクトのフォルダ
shots = json.load(open(os.path.join(root, cfg["shots_json"]), encoding="utf-8"))
N = {s["name"]: s["frames"] for s in shots}[shot]

W = int(opt.get("w", 720))
lib.reset()
lib.BLOB_SHADOW = opt.get("blob", "1") == "1"
lib.setup_render(W, W * 16 // 9, samples=int(opt.get("samples", 6)), raytrace=opt.get("rt", "0") == "1")
importlib.import_module("shots").BUILD[shot](N)
if opt.get("join", "1") == "1":
    lib.join_static()
if opt.get("bake", "1") == "1":
    lib.bake_modifiers()
lib.set_shadow(opt.get("shadow", "0"))
if "still" in opt:
    lib.render_anim(out, 1, N, still=min(N, int(opt["still"])))
else:
    lib.render_anim(out, int(opt.get("f0", 1)), int(opt.get("f1", N)))
