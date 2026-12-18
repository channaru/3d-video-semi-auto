"""書き出した mp4 を点検する(simple-video の手順 9)。解像度・長さ・音量を測り、コマ一覧の jpg を作る。

  python -X utf8 check_render.py <動画.mp4> [--out <フォルダ>] [--n 18]

- 目安: 1080x1920・30fps / 音量 -18 LUFS 前後(-20〜-16)/ ピーク -1 dBFS より下
- コマ一覧(<out>/書き出し_コマ一覧.jpg)は Claude が Read で見て、文字のはみ出し・崩れ・場面の順を確かめる
"""
import argparse
import json
import re
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4")
    ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=18)
    a = ap.parse_args()
    mp4 = Path(a.mp4)
    out = Path(a.out) if a.out else mp4.parent
    out.mkdir(parents=True, exist_ok=True)

    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                        "-of", "json", str(mp4)], capture_output=True, text=True, encoding="utf-8")
    j = json.loads(r.stdout)
    dur = float(j["format"]["duration"])
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    has_audio = any(s["codec_type"] == "audio" for s in j["streams"])
    notes = []
    print(f"映像: {v['width']}x{v['height']} / {v['r_frame_rate']} fps / {dur:.2f} 秒")
    if (v["width"], v["height"]) != (1080, 1920):
        notes.append("解像度が 1080x1920 ではない")

    if has_audio:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
        peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
        i_val = float(lufs[-1]) if lufs else None
        p_val = float(peak[-1]) if peak else None
        print(f"音量: {i_val} LUFS / ピーク {p_val} dBFS")
        if i_val is not None and not (-20 <= i_val <= -16):
            notes.append("音量が -20〜-16 LUFS の外")
        if p_val is not None and p_val > -1:
            notes.append("ピークが -1 dBFS より上")
    else:
        print("音量: 音声なし")
        notes.append("音声が入っていない")

    cols = (a.n + 1) // 2
    sheet = out / "書き出し_コマ一覧.jpg"
    rate = a.n / dur
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", f"fps={rate:.5f},scale=216:-1,tile={cols}x2",
                    "-frames:v", "1", str(sheet)], check=True)
    print(f"コマ一覧: {sheet}({a.n} 枚、約 {dur / a.n:.1f} 秒ごと)")
    print("点検: " + (" / ".join(notes) if notes else "数値は問題なし(コマ一覧は目で見る)"))


if __name__ == "__main__":
    main()
