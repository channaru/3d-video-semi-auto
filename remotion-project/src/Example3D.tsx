// お手本「もしも60歳から仕事を始めたら」
// 3D の絵(Blender で書き出した mp4)の上に、題・字幕・ふきだし・データ・CTA・音をのせる。
// 作り: 題は上に出しっぱなし/太ゴシック1つ/白+強調1色/字幕はまん中より少し下。
import React from "react";
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  BGM,
  BGM_FADE,
  BGM_SKIP,
  BGM_VOLUME,
  FPS,
  NARRATION,
  SFX,
  SFX_ON,
  SHOTS,
  shotStart,
  TOTAL_FRAMES,
  V,
} from "./example3DTiming";

const DIR = "example3d";
const FONT = "LINESeedJPX";
const WHITE = "#FFFFFF";
const ORANGE = "#FF9F4D";
const ORANGE_D = "#F07E14"; // 白い札の上で読める濃いオレンジ
const INK = "#2A201B";

// ---- 書体(手元のファイルを読む。ネットにつながなくても書き出せる)
if (typeof document !== "undefined") {
  for (const [file, weight] of [
    ["LINESeedJP-ExtraBold.ttf", "800"],
    ["LINESeedJP-Bold.ttf", "700"],
  ]) {
    const h = delayRender("font " + file);
    const ff = new FontFace(FONT, `url(${staticFile(`${DIR}/${file}`)})`, { weight });
    ff.load()
      .then(() => {
        document.fonts.add(ff);
        continueRender(h);
      })
      .catch(() => continueRender(h));
  }
}

const sec = (frame: number) => frame / FPS;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ふち取り(太い文字の外側に濃い茶のふち)
const outline = (px: number, color = INK) => {
  const s: string[] = [];
  const n = 16;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    s.push(`${(Math.cos(a) * px).toFixed(1)}px ${(Math.sin(a) * px).toFixed(1)}px 0 ${color}`);
  }
  s.push(`0 ${px + 4}px ${px + 8}px rgba(0,0,0,0.35)`);
  return s.join(",");
};

type Part = string | { o: string }; // {o:"…"} はオレンジ
const Parts: React.FC<{ parts: Part[]; accent?: string }> = ({ parts, accent = ORANGE }) => (
  <>
    {parts.map((p, i) =>
      typeof p === "string" ? <span key={i}>{p}</span> : <span key={i} style={{ color: accent }}>{p.o}</span>,
    )}
  </>
);

// ---- 3D の絵
const Shots: React.FC = () => {
  let f = 0;
  return (
    <>
      {SHOTS.map((s) => {
        const from = f;
        f += s.frames;
        return (
          <Sequence key={s.name} from={from} durationInFrames={s.frames} layout="none">
            <OffthreadVideo
              src={staticFile(`${DIR}/shots/${s.name}.mp4`)}
              muted
              style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }}
            />
          </Sequence>
        );
      })}
    </>
  );
};

// ---- 上の暗がり(題を読みやすくする)
const TopShade: React.FC = () => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      width: "100%",
      height: 780,
      background: "linear-gradient(to bottom, rgba(24,18,14,0.62) 0%, rgba(24,18,14,0.42) 45%, rgba(24,18,14,0) 100%)",
    }}
  />
);

// ---- 題:冒頭は大きく2行 → カット2から上に小さく出しっぱなし → CTA で消える
const Title: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame);
  const shrinkAt = shotStart("s2");
  const k = spring({ frame: frame - shrinkAt * fps, fps, config: { damping: 200 }, durationInFrames: 14 });
  const pop = spring({ frame, fps, config: { damping: 12, stiffness: 160 }, durationInFrames: 18 });
  const pulse = spring({ frame: frame - (V.hook2 - 0.05) * fps, fps, config: { damping: 9, stiffness: 200 }, durationInFrames: 20 });
  const out = interpolate(t, [shotStart("s8") - 0.05, shotStart("s8") + 0.2], [1, 0], clamp);
  const big = 1 - k;
  const size = interpolate(k, [0, 1], [104, 46]);
  const top = interpolate(k, [0, 1], [292, 286]);
  const st = interpolate(k, [0, 1], [10, 5]);
  if (out <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top,
        width: "100%",
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1.27,
        color: WHITE,
        textShadow: outline(st),
        opacity: out,
        transform: `scale(${interpolate(pop, [0, 1], [0.86, 1])})`,
        transformOrigin: "50% 40%",
        whiteSpace: "nowrap",
      }}
    >
      <span>もしも、</span>
      <span style={{ color: ORANGE, display: "inline-block", transform: `scale(${1 + 0.1 * big * Math.sin(Math.min(1, pulse) * Math.PI)})` }}>
        60歳から
      </span>
      {big > 0.5 ? <br /> : null}
      <span>仕事を始めたら…？</span>
    </div>
  );
};

// ---- 字幕(ナレーション):まん中より少し下。1行ずつ下からせり上がる
type Line = { at: number; parts: Part[]; size?: number };
const Caption: React.FC<{ lines: Line[]; until: number; bottom?: number }> = ({ lines, until, bottom = 1240 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame);
  if (t < lines[0].at - 0.12 || t >= until) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        width: "100%",
        bottom: 1920 - bottom,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        fontFamily: FONT,
        fontWeight: 800,
        color: WHITE,
      }}
    >
      {lines.map((l, i) => {
        const s = spring({ frame: frame - (l.at - 0.08) * fps, fps, config: { damping: 14, stiffness: 190 }, durationInFrames: 14 });
        const size = l.size ?? 86;
        return (
          <div
            key={i}
            style={{
              fontSize: size,
              lineHeight: 1.22,
              whiteSpace: "nowrap",
              textShadow: outline(9),
              opacity: t >= l.at - 0.08 ? 1 : 0,
              transform: `translateY(${interpolate(s, [0, 1], [34, 0])}px) scale(${interpolate(s, [0, 1], [0.9, 1])})`,
            }}
          >
            <Parts parts={l.parts} />
          </div>
        );
      })}
    </div>
  );
};

// ---- 店長のふきだし(白い札+しっぽ)
const Bubble: React.FC<{ lines: Line[]; until: number; tailX: number; bottom?: number }> = ({ lines, until, tailX, bottom = 1236 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame);
  const start = lines[0].at - 0.12;
  if (t < start || t >= until) return null;
  const s = spring({ frame: frame - start * fps, fps, config: { damping: 12, stiffness: 200 }, durationInFrames: 14 });
  return (
    <div style={{ position: "absolute", left: 0, width: "100%", bottom: 1920 - bottom, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          position: "relative",
          background: WHITE,
          borderRadius: 44,
          border: `7px solid ${INK}`,
          padding: "22px 44px 26px",
          boxShadow: "0 12px 0 rgba(42,32,27,0.28)",
          transform: `scale(${interpolate(s, [0, 1], [0.6, 1])})`,
          transformOrigin: `${tailX}% 0%`,
          fontFamily: FONT,
          fontWeight: 800,
          color: INK,
          textAlign: "center",
        }}
      >
        {/* しっぽ(上向き。店長のいる側) */}
        <div style={{ position: "absolute", left: `${tailX}%`, top: -40, width: 0, height: 0, marginLeft: -26, borderLeft: "26px solid transparent", borderRight: "26px solid transparent", borderBottom: `42px solid ${INK}` }} />
        <div style={{ position: "absolute", left: `${tailX}%`, top: -25, width: 0, height: 0, marginLeft: -18, borderLeft: "18px solid transparent", borderRight: "18px solid transparent", borderBottom: `30px solid ${WHITE}` }} />
        <div style={{ fontSize: 34, color: ORANGE_D, lineHeight: 1.1, marginBottom: 4 }}>店長</div>
        {lines.map((l, i) => (
          <div key={i} style={{ fontSize: l.size ?? 76, lineHeight: 1.22, whiteSpace: "nowrap", opacity: t >= l.at - 0.08 ? 1 : 0.0 }}>
            <Parts parts={l.parts} accent={ORANGE_D} />
          </div>
        ))}
      </div>
    </div>
  );
};

// ---- NO3 のデータ:60代女性の/2人に1人が/働く時代(左上に大きく)+出典
const DataBlock: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame);
  const a = shotStart("s3a");
  const b = shotStart("s3b");
  if (t < a || t >= b) return null;
  const s1 = spring({ frame: frame - (V.d1 - 0.08) * fps, fps, config: { damping: 200 }, durationInFrames: 10 });
  const s2 = spring({ frame: frame - (V.d2 - 0.08) * fps, fps, config: { damping: 9, stiffness: 180 }, durationInFrames: 20 });
  const s3 = spring({ frame: frame - (V.d3 - 0.08) * fps, fps, config: { damping: 200 }, durationInFrames: 10 });
  return (
    <>
      <div style={{ position: "absolute", left: 0, top: 372, width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 800, color: WHITE }}>
        <div style={{ fontSize: 72, lineHeight: 1.15, textShadow: outline(8), opacity: s1, transform: `translateY(${interpolate(s1, [0, 1], [20, 0])}px)` }}>
          60代女性の
        </div>
        <div
          style={{
            fontSize: 176,
            lineHeight: 1.12,
            color: ORANGE,
            textShadow: outline(13),
            opacity: t >= V.d2 - 0.08 ? 1 : 0,
            transform: `scale(${interpolate(s2, [0, 1], [0.5, 1])})`,
            whiteSpace: "nowrap",
          }}
        >
          <span>2</span>
          <span style={{ fontSize: 112 }}>人に</span>
          <span>1</span>
          <span style={{ fontSize: 112 }}>人</span>
          <span style={{ fontSize: 84, color: WHITE }}>が</span>
        </div>
        <div style={{ fontSize: 84, lineHeight: 1.2, textShadow: outline(9), opacity: s3, transform: `translateY(${interpolate(s3, [0, 1], [20, 0])}px)` }}>
          働く時代
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          width: "100%",
          top: 1198,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 25,
          color: WHITE,
          opacity: interpolate(t, [a + 0.1, a + 0.4], [0, 1], clamp),
          whiteSpace: "nowrap",
        }}
      >
        <span style={{ background: "rgba(30,22,18,0.72)", borderRadius: 10, padding: "7px 16px" }}>
          ※総務省「労働力調査」(2025年)をもとに算出。60〜69歳女性の就業率 約56%
        </span>
      </div>
    </>
  );
};

// ---- きらっとする星(ほめる場面)
const Sparkles: React.FC<{ at: number; spots: [number, number, number][] }> = ({ at, spots }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <>
      {spots.map(([x, y, size], i) => {
        const f = frame - (at + i * 0.09) * fps;
        if (f < 0 || f > 34) return null;
        const s = spring({ frame: f, fps, config: { damping: 10, stiffness: 200 }, durationInFrames: 14 });
        const o = interpolate(f, [18, 34], [1, 0], clamp);
        return (
          <svg key={i} width={size} height={size} viewBox="0 0 100 100" style={{ position: "absolute", left: x - size / 2, top: y - size / 2, opacity: o, transform: `scale(${s}) rotate(${f * 3}deg)` }}>
            <path d="M50 2 C54 34 66 46 98 50 C66 54 54 66 50 98 C46 66 34 54 2 50 C34 46 46 34 50 2 Z" fill="#FFE27A" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          </svg>
        );
      })}
    </>
  );
};

// ---- CTA:アプリのアイコンを大きく。public/example3d/icon.png を置いたら、下の <div> を <Img src={staticFile(`${DIR}/icon.png`)} …/> に替える
const CtaIcon: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = frame - (V.c2 - 0.12) * fps;
  if (f < 0) return null;
  const s = spring({ frame: f, fps, config: { damping: 10, stiffness: 170 }, durationInFrames: 22 });
  const bob = Math.sin((f / fps) * Math.PI * 1.1) * 7;
  const size = 350;
  return (
    <div style={{ position: "absolute", left: (1080 - size) / 2, top: 282 + bob, width: size, height: size, transform: `scale(${interpolate(s, [0, 1], [0.3, 1])}) rotate(${interpolate(s, [0, 1], [-10, 0])}deg)` }}>
      <div
        style={{ width: size, height: size, borderRadius: 80, border: "9px solid #FFFFFF", background: ORANGE, boxShadow: "0 18px 0 rgba(42,32,27,0.30), 0 30px 50px rgba(0,0,0,0.35)", boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontWeight: 800, fontSize: 92, color: WHITE }}
      >
        APP
      </div>
    </div>
  );
};

const Guides: React.FC = () => (
  <div style={{ position: "absolute", left: 65, top: 269, width: 950, height: 979, border: "3px solid #00FFFF", boxSizing: "border-box" }} />
);

export const Example3D: React.FC<{ guides?: boolean }> = ({ guides }) => {
  const frame = useCurrentFrame();
  const total = TOTAL_FRAMES;
  const bgmVol = (f: number) =>
    BGM_VOLUME * interpolate(f, [0, 8, total - BGM_FADE * FPS, total], [0.4, 1, 1, 0], clamp);
  const S = shotStart;
  return (
    <AbsoluteFill style={{ backgroundColor: "#F5EEE2" }}>
      <Shots />
      <TopShade />
      <Title />

      {/* NO2 店長:来週からお願いします */}
      <Bubble tailX={42} until={S("s3a")} lines={[{ at: V.tencho1, parts: ["来週から", { o: "お願いします" }], size: 72 }]} />

      {/* NO3 データ → 始めるのに、遅すぎることはありません。 */}
      <DataBlock />
      <Caption
        until={S("s4")}
        lines={[
          { at: V.n3a, parts: ["始めるのに、"] },
          { at: V.n3b, parts: [{ o: "遅すぎる" }, "ことは"], size: 86 },
          { at: 12.12, parts: ["ありません"] },
        ]}
      />

      {/* NO4 店長:田中さんは仕事が丁寧で助かるよ */}
      <Bubble
        tailX={78}
        until={S("s5")}
        lines={[
          { at: V.tencho2a, parts: ["田中さんは"], size: 70 },
          { at: V.tencho2b, parts: ["仕事が", { o: "丁寧" }, "で助かるよ"], size: 70 },
        ]}
      />

      {/* NO5 シニアの人は真面目でお店で重宝される */}
      <Caption
        until={S("s6")}
        lines={[
          { at: V.n5a, parts: ["シニアの人は", { o: "真面目" }, "で"], size: 80 },
          { at: V.n5b, parts: ["お店で", { o: "重宝" }, "される"] },
        ]}
      />
      <Sparkles at={V.n5b} spots={[[250, 640, 120], [850, 560, 150], [800, 900, 90]]} />

      {/* NO6 店長:田中さんと話したくて来る常連さんもいるんだよ */}
      <Bubble
        tailX={80}
        until={S("s7")}
        lines={[
          { at: V.tencho3a, parts: ["田中さんと話したくて"], size: 66 },
          { at: V.tencho3b, parts: ["来る", { o: "常連さん" }, "もいるんだよ"], size: 66 },
        ]}
      />

      {/* NO7 人生経験は、接客の強みになる */}
      <Caption
        until={S("s8")}
        lines={[
          { at: V.n7a, parts: [{ o: "人生経験" }, "は、"] },
          { at: V.n7b, parts: ["接客の", { o: "強み" }, "になる"] },
        ]}
      />
      <Sparkles at={V.n7b} spots={[[230, 600, 130], [860, 680, 110], [300, 930, 90]]} />

      {/* NO8 CTA */}
      <CtaIcon />
      <Caption
        until={V.c3 - 0.15}
        lines={[
          { at: V.c1, parts: ["60代からの仕事探しは"], size: 78 },
          { at: V.c2, parts: [{ o: "〇〇アプリ" }, "で"], size: 104 },
        ]}
      />
      <Caption
        until={V.end + 1}
        lines={[
          { at: V.c3, parts: [{ o: "シニア向け" }, "の"], size: 80 },
          { at: V.c4, parts: [{ o: "厳選" }, "されたお仕事が"], size: 80 },
          { at: V.c5, parts: ["載ってます"], size: 80 },
        ]}
      />

      {guides ? <Guides /> : null}

      {NARRATION ? <Audio src={staticFile(`${DIR}/${NARRATION}`)} /> : null}
      {BGM ? <Audio src={staticFile(`${DIR}/${BGM}`)} startFrom={Math.round(BGM_SKIP * FPS)} volume={bgmVol} /> : null}
      {SFX_ON
        ? SFX.map((s, i) => (
            <Sequence key={i} from={Math.max(0, Math.round(s.at * FPS))} layout="none">
              <Audio src={staticFile(`${DIR}/sfx/${s.file}`)} volume={s.volume} />
            </Sequence>
          ))
        : null}
      {frame < 0 ? null : null}
    </AbsoluteFill>
  );
};
