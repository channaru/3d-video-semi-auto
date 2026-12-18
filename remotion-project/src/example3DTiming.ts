// お手本「もしも60歳から仕事を始めたら」の合図(秒)。声の出だしに合わせて書く。
// 3D の絵は Blender(blender/example/shots.py)で作り、public/example3d/shots/<名前>.mp4 に置く。
// カットの長さ(フレーム)は example3DShots.json に書く(Blender と共通)。

import shotsJson from "./example3DShots.json";

export const FPS = 30;

// カット:名前とフレーム数(順に並べる)。Blender(blender/common/run_shot.py)も同じ json を読む
export const SHOTS: { name: string; frames: number }[] = shotsJson;
export const TOTAL_FRAMES = SHOTS.reduce((a, s) => a + s.frames, 0); // 1050 = 35.0 秒
export const shotStart = (name: string) => {
  let f = 0;
  for (const s of SHOTS) {
    if (s.name === name) return f / FPS;
    f += s.frames;
  }
  return 0;
};

// 声の出だし(秒)
export const V = {
  hook1: 0.31, // もしも、
  hook2: 1.25, // 60歳から仕事を始めたら…?
  tencho1: 4.24, // 来週からお願いします(〜5.67)
  d1: 6.21, // 60代女性の
  d2: 7.42, // 2人に1人が
  d3: 8.64, // 働く時代(〜9.36)
  n3a: 10.19, // 始めるのに
  n3b: 11.2, // 遅すぎることはありません(〜12.63)
  tencho2a: 13.3, // 田中さんは
  tencho2b: 14.0, // 仕事が丁寧で助かるよ(〜16.05)
  n5a: 16.62, // シニアの人は真面目で
  n5b: 18.38, // お店で重宝される(〜19.69)
  tencho3a: 20.24, // 田中さんと話したくて
  tencho3b: 21.82, // 来る常連さんもいるんだよ(〜23.42)
  n7a: 23.96, // 人生経験は
  n7b: 25.17, // 接客の強みになる(〜26.67)
  c1: 27.7, // 60代からの仕事探しは
  c2: 29.66, // 〇〇アプリで(〜30.45)
  c3: 31.23, // シニア向けの
  c4: 32.04, // 厳選されたお仕事が
  c5: 33.22, // 載ってます(〜33.75)
  end: 35.0,
};

// 音。public/example3d/ に置いたファイル名を書く(このお手本には音のファイルを入れていない)。
export const NARRATION: string | null = null; // 例: "narration.wav"
export const BGM: string | null = null; // 例: "bgm.mp3"
export const BGM_VOLUME = 0.15; // ナレーション(-18 LUFS)より約 16 dB 下が目安
export const BGM_SKIP = 0;
export const BGM_FADE = 1.2;

// 効果音(public/example3d/sfx/ に置く)。音のファイルを入れたら SFX_ON を true にする
export const SFX_ON = false;
export const SFX: { file: string; at: number; volume: number }[] = [
  { file: "pa.mp3", at: 0.0, volume: 0.5 }, // 題が出る
  { file: "piko.mp3", at: V.tencho1 - 0.1, volume: 0.3 }, // ふきだしが出る
  { file: "data1.mp3", at: V.d2 - 0.05, volume: 0.2 }, // データの数字
  { file: "kira1.mp3", at: V.n5b, volume: 0.3 }, // ほめる場面
  { file: "kiran1.mp3", at: V.c2 - 0.05, volume: 0.28 }, // アイコンが出る
];
