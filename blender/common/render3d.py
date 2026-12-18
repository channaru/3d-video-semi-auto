"""3D のカットを順番に(1本ずつ)書き出して、Remotion 用の mp4 まで作る。3d-video-semi-auto スキルの道具。

  python render3d.py <動画> <モード> [カット名 …]        (PIL の入った Python。カット名を省くと全部)

モード:
  stills  各カットの止め絵を1枚ずつ(540px)。その止め絵を止めたままの仮の mp4 も作る → ★2 の確認用
  final   本番。720px・6サンプル・影の計算なし(足もとに丸い影)。1コマ約0.5秒
  preview 動きだけ確かめる軽い版。360px・1サンプル・影なし
  shadow  本物の影あり。720px・12サンプル・影は太陽だけ。1コマ約3秒(全部で約1時間)。PC が空いているときだけ

- <動画> は blender/<動画>/ のフォルダ名。そこの project.json に、出力フォルダ・Remotion の public の名前・カットの長さの json を書く
- 書き出しは必ず1本ずつ(同時に回すと、非力なPCでは全体が遅くなって固まる)
- コマは <出力>/frames(final)・frames_preview・frames_shadow、止め絵は <出力>/stills/<カット>.png
- mp4 は remotion-project/public/<public>/shots/<カット>.mp4(1080x1920・30fps)
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]  # プロジェクトのフォルダ
# Blender の場所: 環境変数 BLENDER → tools/blender/blender.exe → PATH の blender の順に探す
_local = ROOT / "tools" / "blender" / "blender.exe"
BLENDER = os.environ.get("BLENDER") or (str(_local) if _local.exists() else (shutil.which("blender") or "blender"))
MODES = {
    "stills": dict(dir="stills", opt=["w=540", "samples=6", "shadow=0", "blob=1"]),
    "final": dict(dir="frames", opt=["w=720", "samples=6", "shadow=0", "blob=1"]),
    "preview": dict(dir="frames_preview", opt=["w=360", "samples=1", "shadow=0", "blob=1"]),
    "shadow": dict(dir="frames_shadow", opt=["w=720", "samples=12", "shadow=sun", "blob=0"]),
}


def blender(proj, shot, out, opts):
    cmd = [str(BLENDER), "-b", "-P", str(HERE / "run_shot.py"), "--", str(proj), shot, str(out)] + opts
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    bad = [ln for ln in (r.stdout + r.stderr).splitlines() if "Traceback" in ln or "Error" in ln or ln.strip().startswith("File ")]
    if bad:
        print("\n".join(bad[-8:]), flush=True)
    return r.returncode == 0 and not any("Traceback" in b for b in bad)


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)


def main():
    if len(sys.argv) < 3 or sys.argv[2] not in MODES:
        print(__doc__)
        sys.exit(1)
    name, mode = sys.argv[1], sys.argv[2]
    proj = HERE.parent / name
    cfg = json.loads((proj / "project.json").read_text(encoding="utf-8"))
    shots = json.loads((ROOT / cfg["shots_json"]).read_text(encoding="utf-8"))
    out_root = ROOT / cfg["output"]
    pub = ROOT / "remotion-project" / "public" / cfg["public"] / "shots"
    pub.mkdir(parents=True, exist_ok=True)
    want = sys.argv[3:] or [s["name"] for s in shots]
    m = MODES[mode]
    vf = "scale=1080:1920:flags=lanczos,format=yuv420p"
    t_all = time.time()
    for s in shots:
        if s["name"] not in want:
            continue
        n, N = s["name"], s["frames"]
        t0 = time.time()
        if mode == "stills":
            png = out_root / "stills" / f"{n}.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            ok = blender(proj, n, png, m["opt"] + [f"still={s.get('still', N // 2)}"])
            done = len(list((out_root / "frames" / n).glob("f_*.jpg"))) >= N  # 本番のコマがあるなら、仮の mp4 で上書きしない
            if ok and png.exists() and not done:
                ffmpeg(["-loop", "1", "-framerate", "30", "-i", str(png), "-frames:v", str(N), "-vf", vf,
                        "-c:v", "libx264", "-crf", "20", "-g", "15", str(pub / f"{n}.mp4")])
        else:
            d = out_root / m["dir"] / n
            d.mkdir(parents=True, exist_ok=True)
            for old in d.glob("f_*.jpg"):  # 前のコマが残っていると飛ばされるので消す
                old.unlink()
            ok = blender(proj, n, d, m["opt"])
            got = len(list(d.glob("f_*.jpg")))
            ok = ok and got >= N
            if ok:
                ffmpeg(["-framerate", "30", "-i", str(d / "f_%04d.jpg"), "-frames:v", str(N), "-vf", vf,
                        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", "15", str(pub / f"{n}.mp4")])
            else:
                print(f"  コマが足りません: {got}/{N}", flush=True)
        print(f"{'OK' if ok else 'NG'} {n} {mode} {time.time() - t0:.0f}秒", flush=True)
    print(f"終わり({time.time() - t_all:.0f}秒)。mp4: {pub}", flush=True)


if __name__ == "__main__":
    main()
