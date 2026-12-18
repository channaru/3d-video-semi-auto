"""画像を1枚に並べる(★2 の止め絵の一覧など)。

  python sheet.py <出力.jpg> <画像 or フォルダ> [画像 …] [--cols 5] [--h 640] [--labels s1,s2,…]

- フォルダを渡すと、中の jpg・png を名前の順に並べる
- PIL(Pillow)の入った Python で動かす
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("src", nargs="+")
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--h", type=int, default=640)
    ap.add_argument("--labels", default="")
    a = ap.parse_args()
    files = []
    for s in a.src:
        p = Path(s)
        files += sorted([q for q in p.iterdir() if q.suffix.lower() in (".jpg", ".png")]) if p.is_dir() else [p]
    labels = a.labels.split(",") if a.labels else []
    ims = []
    for f in files:
        im = Image.open(f).convert("RGB")
        ims.append(im.resize((round(im.width * a.h / im.height), a.h), Image.LANCZOS))
    w, pad = max(i.width for i in ims), 8
    rows = (len(ims) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (a.cols * (w + pad) + pad, rows * (a.h + pad) + pad), (20, 20, 20))
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\meiryob.ttc", 30)  # Windows 以外は下の標準フォントになる
    except OSError:
        font = ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = pad + (i % a.cols) * (w + pad), pad + (i // a.cols) * (a.h + pad)
        sheet.paste(im, (x, y))
        if i < len(labels):
            d.rectangle((x, y, x + 20 + 22 * len(labels[i]), y + 44), fill=(0, 0, 0))
            d.text((x + 8, y + 4), labels[i], font=font, fill=(255, 255, 255))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out, quality=90)
    print("saved", a.out, sheet.size)


if __name__ == "__main__":
    main()
