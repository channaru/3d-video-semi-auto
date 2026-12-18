# 3D動画半自動(3d-video-semi-auto)

箱キャラの 3D 動画を、Blender(3D の絵)+ Remotion(文字・声・音)で作るための、Claude Code のスキルと道具一式。
確認は 2 回だけ(台本と主人公の見本・全カットの止め絵)で、あとは Claude が完成まで進める。

## 入っているもの

| 場所 | 中身 |
| --- | --- |
| `.claude/skills/3d-video-semi-auto/SKILL.md` | スキル本体(流れと決まり) |
| `blender/common/` | 箱キャラ・場面・書き出しの道具(Python) |
| `blender/example/` | お手本「もしも60歳から仕事を始めたら」(9 カット・35 秒)の場面と動き |
| `remotion-project/src/` | お手本の文字・音をのせる部分(Remotion) |
| `remotion-project/scripts/stills.mjs` | 見本コマをまとめて出す道具 |
| `tools/` | 声の出だしを取る・書き出した動画を点検する道具 |

入っていないもの:Blender 本体、Remotion の本体(node_modules)、書体、ナレーション・BGM・効果音、アプリのアイコン。自分で用意する。

## 準備

1. **このフォルダをそのまま、作業するフォルダに置く**(`.claude/skills/` が Claude Code から見える場所。フォルダの形は変えない)
2. **Blender 4.2 LTS** を入れる。次のどれかで見つかるようにする
   - `tools/blender/blender.exe` に置く(Windows のポータブル版 zip をほどく)
   - 環境変数 `BLENDER` に実行ファイルの場所を書く
   - `blender` に PATH を通す
3. **Remotion**:`remotion-project/` の中で Remotion のプロジェクトを作る(`npx create-video@latest` の空のひな形。すでにある場合はそのまま)。このフォルダの `src/`・`scripts/`・`public/` を重ねて置き、`src/Root.tsx` に次を足す
   ```tsx
   import { Example3D } from "./Example3D";
   import { TOTAL_FRAMES } from "./example3DTiming";
   // <Composition id="Example3D" component={Example3D} durationInFrames={TOTAL_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ guides: false }} />
   ```
   `tsconfig.json` の `compilerOptions` に `"resolveJsonModule": true` を足す。`@remotion/bundler`・`@remotion/renderer` も入れる(`stills.mjs` が使う)
4. **Python 3**(Pillow 入り)と **ffmpeg**(PATH に通す)。声の出だしを取るなら Whisper(`pip install openai-whisper`)も
5. 書体は LINE Seed JP(Google Fonts)を使う。`remotion-project/public/example3d/` に `LINESeedJP-ExtraBold.ttf`・`LINESeedJP-Bold.ttf` を置く(無くても標準の書体で動く)

## まず動かしてみる(お手本)

```
python blender/common/render3d.py example stills      # 全カットの止め絵(1 カット約 15 秒)
python blender/common/stills_sheet.py example Example3D output/example/止め絵.jpg
python blender/common/render3d.py example final       # 本番(全部で 10 分ほど)
cd remotion-project
npx remotion render Example3D ../output/example.mp4 --timeout=120000 --concurrency=2
```

お手本には音のファイルを入れていないので、音なしの動画ができる。ナレーション・BGM・効果音を `public/example3d/` に置いて、`example3DTiming.ts` の `NARRATION`・`BGM`・`SFX_ON` を書き換えると音が入る。

## 使い方

Claude Code で「3D動画半自動で〇〇の動画を作って」と頼む。台本と主人公の見本、全カットの止め絵の 2 回だけ確認が来る。

## 注意

- 書き出しは 1 本ずつ回す。同時に回すと、非力な PC では全体が遅くなって固まる
- Windows で作って確かめた。Mac・Linux では Blender の場所の指定と、`sheet.py` の書体(標準の書体になる)が違う
- お手本の文言はサンプル。アプリ名は「〇〇アプリ」、アイコンは仮の四角にしてある
