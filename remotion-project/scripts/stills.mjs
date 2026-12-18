// 確認用:1回だけバンドルして、指定した秒のコマをまとめて書き出す
// 使い方: node scripts/stills.mjs <compositionId> <outDir> <guides:0|1> <秒,秒,...>
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";

const [, , id, outDir, guides, times] = process.argv;
const inputProps = { guides: guides === "1" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id, inputProps });
for (const s of times.split(",")) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(s) * composition.fps));
  const output = path.join(outDir, `t${String(Number(s).toFixed(2)).padStart(5, "0")}.jpg`);
  await renderStill({ composition, serveUrl, output, frame, inputProps, imageFormat: "jpeg", jpegQuality: 88 });
  console.log("ok", s, frame);
}
