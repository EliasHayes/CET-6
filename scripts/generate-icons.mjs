/* 为「六级真题通」生成全部品牌图标与启动图。
   标识（蓝白主色，与界面 #3d5af1 一致）：圆角蓝底上一本立体翻开的书——
   左页 CE、右页 T6（字随书页倾斜），中间留书脊分割线，页顶小蓝条代表题库内容，
   页底渐变阴影 + 页厚叠层做出立体翻页感。
   一次运行同步桌面、PWA、Android、iOS。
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
const ANDROID_RES = path.join(ROOT, 'android', 'app', 'src', 'main', 'res');
const IOS_ASSETS = path.join(ROOT, 'ios', 'App', 'App', 'Assets.xcassets');
const HAS_NATIVE = fs.existsSync(ANDROID_RES) && fs.existsSync(IOS_ASSETS);
for (const dir of [BUILD, APP_ICONS, ASSETS]) fs.mkdirSync(dir, { recursive: true });

const CJK = "'Microsoft YaHei', 'PingFang SC', 'Segoe UI', Arial, sans-serif";
/* 字标用 Segoe UI Black（Windows 系统 UI 字体，现代无衬线、笔画干净）。 */
const LATIN = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif";

function defs() {
  return `<defs>
    <linearGradient id="cet-tile" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#5F79FF"/>
      <stop offset=".52" stop-color="#3D5AF1"/>
      <stop offset="1" stop-color="#2A3EC6"/>
    </linearGradient>
    <radialGradient id="cet-glow" cx=".2" cy=".1" r=".9">
      <stop offset="0" stop-color="#ffffff" stop-opacity=".30"/>
      <stop offset=".6" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cet-pageL" gradientUnits="userSpaceOnUse" x1="176" y1="0" x2="496" y2="0">
      <stop offset="0" stop-color="#FFFFFF"/><stop offset=".62" stop-color="#F4F7FF"/><stop offset="1" stop-color="#D3DFFF"/>
    </linearGradient>
    <linearGradient id="cet-pageR" gradientUnits="userSpaceOnUse" x1="528" y1="0" x2="848" y2="0">
      <stop offset="0" stop-color="#D3DFFF"/><stop offset=".38" stop-color="#F4F7FF"/><stop offset="1" stop-color="#FFFFFF"/>
    </linearGradient>
    <linearGradient id="cet-ink" gradientUnits="userSpaceOnUse" x1="0" y1="470" x2="0" y2="640">
      <stop offset="0" stop-color="#4C68FF"/><stop offset="1" stop-color="#2B41CC"/>
    </linearGradient>
  </defs>`;
}

const LEFT = 'M496,290 C430,244 310,228 206,240 C186,243 172,259 172,280 V660 C172,681 189,697 210,695 C306,685 414,704 496,756 Z';
const RIGHT = 'M528,290 C594,244 714,228 818,240 C838,243 852,259 852,280 V660 C852,681 835,697 814,695 C718,685 610,704 528,756 Z';

/* 左页：小蓝条 + CE，随左页向右下方倾斜；右页：小蓝条 + T6，镜像倾斜。 */
const LEFT_CONTENT = `
  <g transform="rotate(6.5 334 500)">
    <rect x="232" y="332" width="176" height="30" rx="15" fill="#C4D1FF"/>
    <rect x="232" y="390" width="120" height="30" rx="15" fill="#C4D1FF"/>
    <text x="334" y="628" text-anchor="middle" font-family="${LATIN}" font-weight="900" font-size="168" letter-spacing="2" fill="url(#cet-ink)">CE</text>
  </g>`;
const RIGHT_CONTENT = `
  <g transform="rotate(-6.5 690 500)">
    <rect x="616" y="332" width="176" height="30" rx="15" fill="#C4D1FF"/>
    <rect x="672" y="390" width="120" height="30" rx="15" fill="#C4D1FF"/>
    <text x="690" y="628" text-anchor="middle" font-family="${LATIN}" font-weight="900" font-size="168" letter-spacing="2" fill="url(#cet-ink)">T6</text>
  </g>`;

function bookArt() {
  return `<g transform="translate(512 512) scale(.97) translate(-512 -500)">
    <g transform="translate(0 46)" fill="#16246E" opacity=".26"><path d="${LEFT}"/><path d="${RIGHT}"/></g>
    <g transform="translate(0 20)" fill="#A9BCFF"><path d="${LEFT}"/><path d="${RIGHT}"/></g>
    <g transform="translate(0 8)" fill="#D2DDFF"><path d="${LEFT}"/><path d="${RIGHT}"/></g>
    <path d="${LEFT}" fill="url(#cet-pageL)"/><path d="${RIGHT}" fill="url(#cet-pageR)"/>
    <clipPath id="cet-clipL"><path d="${LEFT}"/></clipPath>
    <clipPath id="cet-clipR"><path d="${RIGHT}"/></clipPath>
    <g clip-path="url(#cet-clipL)">${LEFT_CONTENT}</g>
    <g clip-path="url(#cet-clipR)">${RIGHT_CONTENT}</g>
  </g>`;
}

function iconSvg({ bg = 'rounded', scale = 1, artOnly = false, backgroundOnly = false } = {}) {
  const fill = `<rect width="1024" height="1024" fill="url(#cet-tile)"/><rect width="1024" height="1024" fill="url(#cet-glow)"/>`;
  if (backgroundOnly) {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">${defs()}${fill}</svg>`;
  }
  let back = '';
  if (!artOnly) {
    if (bg === 'full') {
      back = fill;
    } else if (bg === 'circle') {
      back = `<clipPath id="cet-circle"><circle cx="512" cy="512" r="512"/></clipPath><g clip-path="url(#cet-circle)">${fill}</g>`;
    } else {
      back = `<rect x="48" y="48" width="928" height="928" rx="232" fill="url(#cet-tile)"/>
        <rect x="48" y="48" width="928" height="928" rx="232" fill="url(#cet-glow)"/>
        <rect x="50" y="50" width="924" height="924" rx="230" fill="none" stroke="#ffffff" stroke-opacity=".26" stroke-width="4"/>`;
    }
  }
  const art = bookArt();
  const content = scale === 1
    ? art
    : `<g transform="translate(512 512) scale(${scale}) translate(-512 -512)">${art}</g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">${defs()}${back}${content}</svg>`;
}

function splashSvg(dark) {
  const bg = dark ? '#0d1220' : '#f4f6fb';
  const ink = dark ? '#e8ecf6' : '#161d2f';
  const sub = dark ? '#9aa6c2' : '#59637a';
  const glow = dark ? '#151e3a' : '#e6ebff';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="2732" height="2732" viewBox="0 0 2732 2732">
    ${defs()}
    <rect width="2732" height="2732" fill="${bg}"/>
    <circle cx="2280" cy="260" r="720" fill="${glow}"/>
    <circle cx="340" cy="2520" r="860" fill="${glow}"/>
    <g transform="translate(1040 730) scale(.62)">
      <rect x="48" y="48" width="928" height="928" rx="232" fill="url(#cet-tile)"/>
      <rect x="48" y="48" width="928" height="928" rx="232" fill="url(#cet-glow)"/>
      <rect x="50" y="50" width="924" height="924" rx="230" fill="none" stroke="#ffffff" stroke-opacity=".26" stroke-width="4"/>
      ${bookArt()}
    </g>
    <text x="1366" y="1718" text-anchor="middle" font-family="${CJK}" font-size="144" font-weight="800" letter-spacing="12" fill="${ink}">六级真题通</text>
    <text x="1366" y="1840" text-anchor="middle" font-family="${CJK}" font-size="48" font-weight="500" letter-spacing="2" fill="${sub}">CET-6 · 52 套真题 · 离线学习</text>
  </svg>`;
}

async function render(svgText, size, outPath) {
  await sharp(Buffer.from(svgText)).resize(size, size).png({ compressionLevel: 9 }).toFile(outPath);
}

const roundedSvg = iconSvg({ bg: 'rounded' });
const fullBleedSvg = iconSvg({ bg: 'full' });
const maskableSvg = iconSvg({ bg: 'full', scale: .82 });
const foregroundSvg = iconSvg({ artOnly: true, scale: .72 });
const backgroundSvg = iconSvg({ backgroundOnly: true });

fs.writeFileSync(path.join(BUILD, 'icon.svg'), roundedSvg, 'utf8');
fs.writeFileSync(path.join(BUILD, 'icon-full.svg'), fullBleedSvg, 'utf8');
fs.writeFileSync(path.join(BUILD, 'icon-maskable.svg'), maskableSvg, 'utf8');

/* Electron / Windows / Linux 与 PWA */
await render(roundedSvg, 1024, path.join(BUILD, 'icon.png'));
await render(fullBleedSvg, 1024, path.join(ASSETS, 'icon-only.png'));
await render(foregroundSvg, 1024, path.join(ASSETS, 'icon-foreground.png'));
await render(backgroundSvg, 1024, path.join(ASSETS, 'icon-background.png'));
await render(splashSvg(false), 2732, path.join(ASSETS, 'splash.png'));
await render(splashSvg(true), 2732, path.join(ASSETS, 'splash-dark.png'));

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

/* ---------------- 原生工程（Android / iOS） ---------------- */
if (HAS_NATIVE) {
  const roundSvg = iconSvg({ bg: 'circle' });
  const androidLegacy = { mdpi: 48, hdpi: 72, xhdpi: 96, xxhdpi: 144, xxxhdpi: 192 };
  const androidAdaptive = { mdpi: 108, hdpi: 162, xhdpi: 216, xxhdpi: 324, xxxhdpi: 432 };
  for (const [density, size] of Object.entries(androidLegacy)) {
    const dir = path.join(ANDROID_RES, `mipmap-${density}`);
    await render(fullBleedSvg, size, path.join(dir, 'ic_launcher.png'));
    await render(roundSvg, size, path.join(dir, 'ic_launcher_round.png'));
  }
  for (const [density, size] of Object.entries(androidAdaptive)) {
    const dir = path.join(ANDROID_RES, `mipmap-${density}`);
    await render(foregroundSvg, size, path.join(dir, 'ic_launcher_foreground.png'));
    await render(backgroundSvg, size, path.join(dir, 'ic_launcher_background.png'));
  }
  const adaptiveXml = `<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />
</adaptive-icon>
`;
  for (const name of ['ic_launcher.xml', 'ic_launcher_round.xml']) {
    fs.writeFileSync(path.join(ANDROID_RES, 'mipmap-anydpi-v26', name), adaptiveXml, 'utf8');
  }

  /* Android 各方向 / 密度启动图：按既有文件名对应的画布裁剪绘制。 */
  const splashLight = Buffer.from(splashSvg(false));
  const splashDark = Buffer.from(splashSvg(true));
  for (const dirName of fs.readdirSync(ANDROID_RES)) {
    const dir = path.join(ANDROID_RES, dirName);
    const splashPath = path.join(dir, 'splash.png');
    if (!fs.statSync(dir).isDirectory() || !fs.existsSync(splashPath)) continue;
    const meta = await sharp(splashPath).metadata();
    const src = dirName.includes('night') ? splashDark : splashLight;
    await sharp(src).resize(meta.width, meta.height, { fit: 'cover', position: 'centre' }).png({ compressionLevel: 9 }).toFile(splashPath);
  }

  /* iOS：AppIcon 与启动图（含深色外观）。 */
  await render(fullBleedSvg, 1024, path.join(IOS_ASSETS, 'AppIcon.appiconset', 'AppIcon-512@2x.png'));
  const splashDir = path.join(IOS_ASSETS, 'Splash.imageset');
  if (fs.existsSync(splashDir)) {
    for (const name of fs.readdirSync(splashDir)) {
      if (!name.endsWith('.png')) continue;
      const dark = name.includes('dark');
      await render(splashSvg(dark), 2732, path.join(splashDir, name));
    }
  }
}

console.log('图标已生成：build/icon.{png,ico,icns}、app/icons/*、assets/*' + (HAS_NATIVE ? '、Android mipmap/启动图、iOS AppIcon/启动图' : ''));
