/* 生成桌面、PWA 与 Capacitor 使用的全部图标和启动图。
   用法：npm run icons */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import png2icons from 'png2icons';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BUILD = path.join(ROOT, 'build');
const APP_ICONS = path.join(ROOT, 'app', 'icons');
const ASSETS = path.join(ROOT, 'assets');
for (const dir of [BUILD, APP_ICONS, ASSETS]) fs.mkdirSync(dir, { recursive: true });

const FONT = "'Segoe UI', 'Microsoft YaHei', 'PingFang SC', Arial, sans-serif";

function svg({ rounded = true, fullBleed = false, scale = 1, artOnly = false, backgroundOnly = false } = {}) {
  const gradient = `
    <defs>
      <linearGradient id="cet6-bg" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#2e47df"/>
        <stop offset=".52" stop-color="#4e67ff"/>
        <stop offset="1" stop-color="#91a1ff"/>
      </linearGradient>
      <radialGradient id="cet6-glow" cx=".2" cy=".12" r=".85">
        <stop offset="0" stop-color="#ffffff" stop-opacity=".34"/>
        <stop offset=".55" stop-color="#ffffff" stop-opacity=".05"/>
        <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
      </radialGradient>
    </defs>`;
  const art = `
    <circle cx="830" cy="184" r="250" fill="#ffffff" opacity=".065"/>
    <path d="M64 690 C 240 780, 420 600, 600 690 S 870 780, 1024 690 L 1024 960 L 64 960 Z" fill="#ffffff" opacity=".055"/>
    <text x="500" y="634" text-anchor="middle" font-family="${FONT}" font-size="392" font-weight="800" letter-spacing="-20" fill="#ffffff">C6</text>
    <rect x="352" y="718" width="296" height="24" rx="12" fill="#ffffff" opacity=".92"/>
  `;
  if (backgroundOnly) {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">${gradient}<rect width="1024" height="1024" fill="url(#cet6-bg)"/><rect width="1024" height="1024" fill="url(#cet6-glow)"/></svg>`;
  }
  let bg = '';
  if (!artOnly) {
    bg = fullBleed || !rounded
      ? `<rect width="1024" height="1024" fill="url(#cet6-bg)"/><rect width="1024" height="1024" fill="url(#cet6-glow)"/>`
      : `<rect x="64" y="64" width="896" height="896" rx="224" fill="url(#cet6-bg)"/><rect x="64" y="64" width="896" height="896" rx="224" fill="url(#cet6-glow)"/><rect x="66" y="66" width="892" height="892" rx="222" fill="none" stroke="#ffffff" stroke-opacity=".2" stroke-width="4"/>`;
  }
  const content = scale === 1
    ? art
    : `<g transform="translate(512 512) scale(${scale}) translate(-512 -512)">${art}</g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">${gradient}${bg}${content}</svg>`;
}

async function render(svgText, size, outPath) {
  await sharp(Buffer.from(svgText)).resize(size, size).png({ compressionLevel: 9 }).toFile(outPath);
}

function splashSvg(dark) {
  const bg = dark ? '#0d1220' : '#f4f6fb';
  const ink = dark ? '#e8ecf6' : '#161d2f';
  const sub = dark ? '#9aa6c2' : '#59637a';
  const glow = dark ? '#151e3a' : '#e6ebff';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="2732" height="2732" viewBox="0 0 2732 2732">
    <defs>
      <linearGradient id="cet6-bg" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#2e47df"/><stop offset=".52" stop-color="#4e67ff"/><stop offset="1" stop-color="#91a1ff"/>
      </linearGradient>
    </defs>
    <rect width="2732" height="2732" fill="${bg}"/>
    <circle cx="2280" cy="260" r="720" fill="${glow}"/>
    <circle cx="340" cy="2520" r="860" fill="${glow}"/>
    <g transform="translate(1048 760) scale(.62)">
      <rect x="64" y="64" width="896" height="896" rx="224" fill="url(#cet6-bg)"/>
      <circle cx="830" cy="184" r="250" fill="#ffffff" opacity=".065"/>
      <path d="M64 690 C 240 780, 420 600, 600 690 S 870 780, 1024 690 L 1024 960 L 64 960 Z" fill="#ffffff" opacity=".055"/>
      <text x="500" y="634" text-anchor="middle" font-family="${FONT}" font-size="392" font-weight="800" letter-spacing="-20" fill="#ffffff">C6</text>
      <rect x="352" y="718" width="296" height="24" rx="12" fill="#ffffff" opacity=".92"/>
    </g>
    <text x="1366" y="1715" text-anchor="middle" font-family="${FONT}" font-size="128" font-weight="800" fill="${ink}">六级学习</text>
    <text x="1366" y="1835" text-anchor="middle" font-family="${FONT}" font-size="48" font-weight="500" letter-spacing="2" fill="${sub}">CET-6 · 52 套真题 · 离线学习</text>
  </svg>`;
}

const roundedSvg = svg({ rounded: true });
const fullBleedSvg = svg({ fullBleed: true, rounded: false });
const maskableSvg = svg({ fullBleed: true, rounded: false, scale: .82 });
const foregroundSvg = svg({ artOnly: true, scale: .7 });
const backgroundSvg = svg({ backgroundOnly: true });

fs.writeFileSync(path.join(BUILD, 'icon.svg'), roundedSvg, 'utf8');
fs.writeFileSync(path.join(BUILD, 'icon-full.svg'), fullBleedSvg, 'utf8');
fs.writeFileSync(path.join(BUILD, 'icon-maskable.svg'), maskableSvg, 'utf8');

/* Electron / Windows / Linux */
await render(roundedSvg, 1024, path.join(BUILD, 'icon.png'));
await render(fullBleedSvg, 1024, path.join(ASSETS, 'icon-only.png'));
await render(foregroundSvg, 1024, path.join(ASSETS, 'icon-foreground.png'));
await render(backgroundSvg, 1024, path.join(ASSETS, 'icon-background.png'));
await render(splashSvg(false), 2732, path.join(ASSETS, 'splash.png'));
await render(splashSvg(true), 2732, path.join(ASSETS, 'splash-dark.png'));

/* PWA */
await render(roundedSvg, 192, path.join(APP_ICONS, 'icon-192.png'));
await render(roundedSvg, 512, path.join(APP_ICONS, 'icon-512.png'));
await render(maskableSvg, 512, path.join(APP_ICONS, 'icon-maskable-512.png'));
await render(fullBleedSvg, 180, path.join(APP_ICONS, 'apple-touch-icon.png'));

/* Windows ICO：传入的 PNG 必须是正方形，png2icons 会生成多尺寸图标。 */
const icoInput = fs.readFileSync(path.join(BUILD, 'icon.png'));
const ico = png2icons.createICO(icoInput, png2icons.BILINEAR, 0, false, true);
if (!ico) throw new Error('生成 icon.ico 失败');
fs.writeFileSync(path.join(BUILD, 'icon.ico'), ico);

/* macOS ICNS（应用商店要求不透明、无圆角外透明区域的图标）。 */
const icnsInput = fs.readFileSync(path.join(ASSETS, 'icon-only.png'));
const icns = png2icons.createICNS(icnsInput, png2icons.BILINEAR, 0);
if (!icns) throw new Error('生成 icon.icns 失败');
fs.writeFileSync(path.join(BUILD, 'icon.icns'), icns);

console.log('图标已生成：build/icon.{png,ico,icns}、app/icons/*、assets/*');
