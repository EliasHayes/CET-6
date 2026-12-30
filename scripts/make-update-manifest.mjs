/* 生成应用内更新清单 dist/update.json，并同步 app/update.json（PWA 用）。
   每次发布新版本、上传完构建产物后运行；把 dist/update.json 作为 Release 资产上传。
   用法：npm run update:manifest */
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const pkg = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8'));
const version = pkg.version;
const tag = 'v' + version;
const appJs = fs.readFileSync(path.join(ROOT, 'app', 'assets', 'app.js'), 'utf8');
const m = appJs.match(/var APP_VERSION = '([^']+)'/);
if (!m || m[1] !== version) {
  throw new Error(`app/assets/app.js 的 APP_VERSION（${m ? m[1] : '缺失'}）与 package.json（${version}）不一致，请先同步版本号`);
}
const notes = JSON.parse(fs.readFileSync(path.join(ROOT, 'update-notes.json'), 'utf8'));
const publishedAt = new Date().toISOString().slice(0, 10);
/* 备用下载源：境外网络会优先选 GitHub 直连；国内网络自动选最快的可用源。
   所有安装包仍会用清单中的 SHA-256 校验，镜像只承担传输。 */
const MIRROR_PREFIXES = [
  'https://gh-proxy.com/',
  'https://ghproxy.net/'
];

function asset(rel, name) {
  const file = path.join(ROOT, rel, name);
  if (!fs.existsSync(file)) throw new Error('缺少构建产物：' + file);
  const buf = fs.readFileSync(file);
  const sha256 = crypto.createHash('sha256').update(buf).digest('hex');
  const url = `https://github.com/EliasHayes/CET-6/releases/download/${tag}/${name}`;
  return {
    name,
    url,
    mirrors: MIRROR_PREFIXES.map((prefix) => prefix + url),
    sha256,
    size: buf.length
  };
}

const manifest = {
  version,
  publishedAt,
  notes,
  assets: {
    'windows-x64': asset('dist/desktop', `CET6-Study-${version}-windows-x64-setup.exe`),
    android: asset('dist/android', `CET6-Study-${version}-android.apk`),
    pwa: asset('dist/web', 'CET6-Web-PWA.zip')
  }
};

fs.mkdirSync(path.join(ROOT, 'dist'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'dist', 'update.json'), JSON.stringify(manifest, null, 2) + '\n', 'utf8');
fs.writeFileSync(path.join(ROOT, 'app', 'update.json'), JSON.stringify({ version, publishedAt, notes }, null, 2) + '\n', 'utf8');
fs.writeFileSync(path.join(ROOT, 'update.json'), JSON.stringify(manifest, null, 2) + '\n', 'utf8');
console.log('已生成 dist/update.json、app/update.json、update.json，版本 ' + tag);
for (const [k, v] of Object.entries(manifest.assets)) console.log('  ' + k + ': ' + v.name + '  ' + v.sha256 + '  ' + v.size + ' bytes');
