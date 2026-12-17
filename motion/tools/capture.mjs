// 极简逐帧渲染器：打开 motion 版式页面 → 逐帧 seek GSAP 时间线 → 截图 → 管道给 ffmpeg。
// 与 HyperFrames 使用同一份模板约定（#root[data-width/height/duration] + window.__timelines.root）。
// 用法: node capture.mjs <index.html> <out.mp4> [fps=30] [crf=14]
import { spawn } from 'node:child_process';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(process.env.HF_DIR ? path.join(process.env.HF_DIR, 'package.json') : import.meta.url);
const puppeteer = require('puppeteer-core');

const [, , htmlPath, outPath, fpsArg = '30', crfArg = '14'] = process.argv;
const fps = +fpsArg;
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  headless: true,
  args: ['--no-sandbox', '--allow-file-access-from-files', '--hide-scrollbars', '--force-color-profile=srgb'],
});
const page = await browser.newPage();
await page.goto('file://' + path.resolve(htmlPath), { waitUntil: 'load' });
const meta = await page.evaluate(() => {
  const r = document.getElementById('root');
  return { w: +r.dataset.width, h: +r.dataset.height, d: +r.dataset.duration };
});
await page.setViewport({ width: meta.w, height: meta.h, deviceScaleFactor: 1 });
await page.evaluate(() => document.fonts.ready);
const total = Math.round(meta.d * fps);

const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', crfArg, '-preset', 'medium', '-movflags', '+faststart', outPath],
  { stdio: ['pipe', 'inherit', 'inherit'] });

for (let i = 0; i < total; i++) {
  const t = i / fps;
  await page.evaluate((t) => { window.__timelines.root.seek(t, false); }, t);
  await page.evaluate(() => document.fonts.ready);
  const buf = await page.screenshot({ type: 'png', clip: { x: 0, y: 0, width: meta.w, height: meta.h } });
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
}
ff.stdin.end();
await new Promise((r) => ff.on('close', r));
await browser.close();
console.log(JSON.stringify({ out: outPath, frames: total, size: [meta.w, meta.h], duration: meta.d }));
