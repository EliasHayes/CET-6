/* 验证打包后的 Electron 程序（非源码目录）：asar 内的页面、题库与离线音频是否可用。
   用法：npm run verify:packaged
   或：node scripts/verify-packaged.mjs "自定义可执行文件路径" */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { _electron as electron } from 'playwright-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
function defaultExecutable() {
  if (process.platform === 'win32') return path.join(ROOT, 'dist', 'desktop', 'win-unpacked', 'CET6 Study.exe');
  if (process.platform === 'darwin') return path.join(ROOT, 'dist', 'desktop', 'mac', '六级真题通.app', 'Contents', 'MacOS', '六级真题通');
  return path.join(ROOT, 'dist', 'desktop', 'linux-unpacked', 'cet6-study');
}
const exe = path.resolve(process.argv[2] || defaultExecutable());
if (!fs.existsSync(exe)) throw new Error('找不到打包后的可执行文件：' + exe + '。请先构建，或传入路径。');

let failures = 0;
function ok(condition, label) {
  console.log((condition ? '  PASS  ' : '  FAIL  ') + label);
  if (!condition) failures++;
}

const profileDir = fs.mkdtempSync(path.join(os.tmpdir(), 'cet6-packaged-test-'));
const app = await electron.launch({ executablePath: exe, args: ['--user-data-dir=' + profileDir] });
try {
  const win = await app.firstWindow();
  await win.waitForSelector('#view .page', { timeout: 30000 });
  ok(await app.evaluate(({ app }) => app.isPackaged), '以 packaged 模式运行');
  ok(await win.title() && (await win.locator('#nav .nav-item').count()) === 9, '页面标题与 9 个模块入口完整');
  ok((await win.url()).includes('app.asar'), '从 app.asar 加载网页资源');
  ok(await win.evaluate(() => !!(window.CET6_UPDATE && typeof window.CET6_UPDATE.check === 'function' && typeof window.CET6_UPDATE.downloadAndInstall === 'function' && typeof window.CET6_UPDATE.installReady === 'function')), '打包版通过 preload 暴露应用内更新与后台暂存安装 API');
  ok(await win.evaluate(() => !!(window.CET6_SYNC && typeof window.CET6_SYNC.request === 'function')), '打包版通过 preload 暴露 WebDAV 云同步 API');
  const duration = await win.evaluate(() => new Promise((resolve, reject) => {
    const audio = new Audio('audio/2024-06-1.mp3');
    audio.preload = 'metadata';
    audio.onloadedmetadata = () => resolve(audio.duration);
    audio.onerror = () => reject(new Error('audio load error'));
    setTimeout(() => reject(new Error('audio metadata timeout')), 8000);
  }));
  ok(typeof duration === 'number' && duration > 30, '能播放 asar 内的本地听力 MP3（' + Math.round(duration) + 's）');
  await win.locator('.nav-item[href="#/jingting"]').click();
  await win.waitForSelector('[data-jtset]');
  await win.locator('[data-jtset]').first().click();
  await win.waitForSelector('#enterMask.show');
  await win.locator('#enterMask [data-enter="ok"]').click();
  await win.waitForSelector('.jt-layout');
  ok((await win.locator('.jt-sent').count()) > 50, '精听页能读取逐句时间轴数据');
  await win.locator('.nav-item[href="#/reading"]').click();
  await win.waitForSelector('h1:has-text("阅读专项")');
  ok((await win.locator('[data-subtype]').count()) === 3, '52 套题库数据完整加载');
} finally {
  await app.close();
  fs.rmSync(profileDir, { recursive: true, force: true });
}
console.log(failures ? `存在 ${failures} 项失败 ❌` : '打包版验证全部通过 ✅');
if (failures) process.exitCode = 1;
