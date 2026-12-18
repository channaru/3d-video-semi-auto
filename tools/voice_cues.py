"""ナレーションの wav から「声の出だし」を取る(simple-video の手順 7)。

  01project/AI-video-edit/venv/Scripts/python.exe -X utf8 voice_cues.py <ナレーション.wav> [--out <フォルダ>] [--prompt "原稿の冒頭"] [--noise -38] [--min 0.18]

- 無音の区間(ffmpeg silencedetect)から「声のかたまり」の始まりと終わりを出す。合図(CUES)にはこの始まりを使う
- Whisper turbo の単語の時刻で、かたまりの中の言葉を確かめる。Whisper の時刻は文の頭で 0.2〜0.3 秒早いことがあるので、
  行の頭は無音の区間のほうを信じる。かたまりの途中の言葉(「という選択肢」など)は Whisper の時刻を使う
- 表を画面に出し、<out>/voice_cues.json に保存する
"""
import argparse
import json
import re
import subprocess
from pathlib import Path


def silences(wav, noise, min_len):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", f"silencedetect=n={noise}dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends))   # 終わりの無い最後の無音は入らない


def duration(wav):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--out")
    ap.add_argument("--prompt", default="")
    ap.add_argument("--noise", type=float, default=-38)
    ap.add_argument("--min", type=float, default=0.18)
    ap.add_argument("--no-whisper", action="store_true")
    a = ap.parse_args()
    wav = Path(a.wav)
    out = Path(a.out) if a.out else wav.parent
    out.mkdir(parents=True, exist_ok=True)
    total = duration(wav)

    sil = silences(wav, a.noise, a.min)
    # 声のかたまり = 無音と無音の間
    voiced, cur = [], 0.0
    for s, e in sil:
        if s - cur > 0.05:
            voiced.append([round(cur, 2), round(s, 2)])
        cur = e
    if total - cur > 0.05:
        voiced.append([round(cur, 2), round(total, 2)])

    words = []
    if not a.no_whisper:
        import whisper
        m = whisper.load_model("turbo")
        r = m.transcribe(str(wav), language="ja", word_timestamps=True, initial_prompt=a.prompt or None)
        for seg in r["segments"]:
            for w in seg.get("words", []):
                words.append({"start": round(w["start"], 2), "end": round(w["end"], 2), "word": w["word"]})

    print(f"長さ {total:.2f} 秒 / 声のかたまり {len(voiced)} 個(無音 {a.noise} dB・{a.min} 秒以上で区切り)\n")
    print("| 声の出だし | 終わり | 次までの間 | 言葉(Whisper) |")
    print("| --- | --- | --- | --- |")
    rows = []
    for i, (s, e) in enumerate(voiced):
        gap = (voiced[i + 1][0] - e) if i + 1 < len(voiced) else total - e
        # かたまりの中ほどに入る単語を拾う(Whisper は頭が早いので、単語のまん中で判定)
        inside = [w for w in words if s - 0.15 <= (w["start"] + w["end"]) / 2 <= e + 0.15]
        text = "".join(w["word"] for w in inside)
        rows.append({"start": s, "end": e, "gap_after": round(gap, 2), "text": text, "words": inside})
        print(f"| {s:.2f} | {e:.2f} | {gap:.2f} | {text} |")
    if words:
        print("\n単語の時刻(かたまりの途中の言葉に使う):")
        print(" ".join(f"{w['start']}:{w['word']}" for w in words))

    p = out / "voice_cues.json"
    p.write_text(json.dumps({"wav": str(wav), "duration": total, "voiced": rows, "words": words}, ensure_ascii=False, indent=1),
                 encoding="utf-8")
    print(f"\n保存: {p}")


if __name__ == "__main__":
    main()
