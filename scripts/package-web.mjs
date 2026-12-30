/* 把 app/ 打包成可直接上传到任意 HTTPS 静态托管的 PWA 压缩包。
   用法：npm run build:web */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import archiver from 'archiver';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const appDir = path.join(ROOT, 'app');
const outDir = path.join(ROOT, 'dist', 'web');
const outFile = path.join(outDir, 'CET6-Web-PWA.zip');
fs.mkdirSync(outDir, { recursive: true });

const output = fs.createWriteStream(outFile);
const archive = archiver('zip', { zlib: { level: 9 } });
const done = new Promise((resolve, reject) => {
  output.on('close', resolve);
  output.on('error', reject);
  archive.on('error', reject);
  archive.on('warning', reject);
});

archive.pipe(output);
archive.glob('**/*', {
  cwd: appDir,
  dot: false,
  ignore: ['server.js', '**/.DS_Store', '**/Thumbs.db']
});
archive.append([
  'CET-6 全题型学习 · 网页版 PWA',
  '',
  '部署方法：把本压缩包解压后的全部文件上传到任意 HTTPS 静态网站（Cloudflare Pages、Netlify、Vercel、对象存储静态站点等）。',
  '不要只上传 index.html：assets/、data/、audio/、icons/、sw.js 和 manifest.webmanifest 必须保持相对位置。',
  '首次打开后，应用壳与题库会离线缓存；音频在首次播放后会整段缓存，之后可离线拖动播放。',
  '在电脑 Chrome/Edge 或 Android Chrome 中可“安装应用”；iPhone/iPad Safari 用“添加到主屏幕”。',
  '',
  '自定义域名或任何 HTTPS 地址都可以使用；直接双击 index.html（file://）无法安装 PWA，请使用压缩包里的 server.js 或部署到 HTTPS 后再打开。',
  ''
].join('\r\n'), { name: '部署说明.txt' });
await archive.finalize();
await done;
const kb = (fs.statSync(outFile).size / 1024 / 1024).toFixed(1);
console.log(`PWA 包已生成：${path.relative(ROOT, outFile)}（${kb} MB）`);
