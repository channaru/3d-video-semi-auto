"""全カットの「文字入りの止め絵」を1枚に並べる(★2 で確認してもらう)。

  python stills_sheet.py <動画> <コンポジションID> <出力.jpg> [--guides]     (PIL の入った Python)

- 先に `render3d.py <動画> stills` で各カットの止め絵(と仮の mp4)を作っておく
- 各カットの止め絵のフレーム(json の still)と同じ時刻のコマを Remotion で出し、カット名を付けて並べる
- 出力は 確認用のフォルダ(例: drafts/YYMMDD_<タイトル>_止め絵.jpg) にする(完成したら消す)
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REMO = ROOT / "remotion-project"
FPS = 30


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    name, comp, out = sys.argv[1], sys.argv[2], sys.argv[3]
    guides = "1" if "--guides" in sys.argv else "0"
    cfg = json.loads((HERE.parent / name / "project.json").read_text(encoding="utf-8"))
    shots = json.loads((ROOT / cfg["shots_json"]).read_text(encoding="utf-8"))
    tmp = ROOT / cfg["output"] / "stills_text"
    tmp.mkdir(parents=True, exist_ok=True)
    for old in tmp.glob("t*.jpg"):
        old.unlink()
    times, f = [], 0
    for s in shots:
        times.append((f + s.get("still", s["frames"] // 2) - 1) / FPS)
        f += s["frames"]
    arg = ",".join(f"{t:.2f}" for t in times)
    r = subprocess.run(["node", "scripts/stills.mjs", comp, str(tmp), guides, arg], cwd=REMO, shell=True,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-1500:], r.stderr[-1500:])
        sys.exit(1)
    files = sorted(tmp.glob("t*.jpg"), key=lambda p: float(p.stem[1:]))
    labels = ",".join(s["name"] for s in shots)
    cols = 5 if len(files) > 4 else len(files)
    subprocess.run([sys.executable, "-X", "utf8", str(HERE / "sheet.py"), out] + [str(p) for p in files]
                   + ["--cols", str(cols), "--labels", labels], check=True)


if __name__ == "__main__":
    main()
