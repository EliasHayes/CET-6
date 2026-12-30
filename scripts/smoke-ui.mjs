/* 真实浏览器与 Electron 的界面冒烟测试。
   默认自动启动 app/server.js；也可用 CET6_URL 指向已运行的服务。
   用法：npm run test:ui */
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { chromium, _electron as electron } from 'playwright-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser'
].filter(Boolean);
const chromePath = CHROME_CANDIDATES.find((p) => fs.existsSync(p));
if (!chromePath) throw new Error('未找到 Chrome/Edge，请设置 CHROME_PATH');

let server = null;
let baseUrl = process.env.CET6_URL || '';
const PORT = Number(process.env.CET6_TEST_PORT || 8791);

async function waitForServer(url) {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch(url);
      if (res.ok) return;
    } catch (e) { /* retry */ }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error('本地测试服务器未启动');
}

if (!baseUrl) {
  server = spawn(process.execPath, [path.join(ROOT, 'app', 'server.js')], {
    env: { ...process.env, PORT: String(PORT) },
    stdio: ['ignore', 'pipe', 'pipe']
  });
  baseUrl = `http://127.0.0.1:${PORT}/index.html`;
  await waitForServer(baseUrl);
}

let passed = 0;
const failures = [];
function ok(condition, label) {
  if (condition) { passed++; console.log('  PASS  ' + label); }
  else { failures.push(label); console.log('  FAIL  ' + label); }
}
function section(title) { console.log('\n[' + title + ']'); }

const browser = await chromium.launch({ executablePath: chromePath, headless: true });
const browserErrors = [];

async function newPage(context) {
  const page = await context.newPage();
  page.on('pageerror', (err) => browserErrors.push('pageerror: ' + err.message));
  page.on('console', (msg) => { if (msg.type() === 'error') browserErrors.push('console: ' + msg.text()); });
  page.on('dialog', (dialog) => dialog.accept());
  return page;
}

async function gotoRoute(page, route) {
  await page.evaluate((r) => { location.hash = '#/' + r; }, route);
  await page.waitForTimeout(120);
  await page.waitForSelector('#view .page');
}

async function overflow(page) {
  return page.evaluate(() => ({
    innerWidth: window.innerWidth,
    scrollWidth: document.documentElement.scrollWidth,
    bodyScrollWidth: document.body.scrollWidth
  }));
}

async function assertNoOverflow(page, label) {
  const m = await overflow(page);
  ok(m.scrollWidth <= m.innerWidth + 2 && m.bodyScrollWidth <= m.innerWidth + 2,
    `${label} 无横向溢出（${m.scrollWidth}/${m.innerWidth}）`);
}

const ROUTES = ['home', 'listening', 'jingting', 'reading', 'translation', 'writing', 'exam', 'records', 'vocab'];

try {
  /* ---------------- 桌面浏览器 ---------------- */
  section('桌面浏览器 1440×900');
  {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    ok((await page.title()).includes('CET-6'), '页面标题正确');
    ok(await page.locator('.sidebar').isVisible(), '桌面端显示侧边栏');
    ok(!(await page.locator('#mobileTab').isVisible()), '桌面端隐藏手机底部栏');
    for (const r of ROUTES) {
      await gotoRoute(page, r);
      ok(await page.locator('#view .page-head h1').count() > 0, `路由 ${r} 正常渲染`);
    }
    await ctx.close();
  }

  /* ---------------- 手机浏览器 / PWA ---------------- */
  section('手机浏览器 390×844（触屏）');
  {
    const ctx = await browser.newContext({
      viewport: { width: 390, height: 844 }, deviceScaleFactor: 2,
      isMobile: true, hasTouch: true, serviceWorkers: 'allow'
    });
    const page = await newPage(ctx);
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    ok(await page.locator('#mobileTopbar').isVisible(), '手机顶栏显示');
    ok(!(await page.locator('.sidebar').isVisible()), '手机端隐藏桌面侧边栏');
    ok(await page.locator('#mobileTab').isVisible(), '底部标签栏显示');
    ok(await page.locator('#mobileTab .mobile-tab-item').count() === 5, '底部栏包含 4 个主入口 + 更多');
    const coarse = await page.evaluate(() => !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches));
    ok(coarse, '触屏指针媒体查询生效');

    await page.locator('#mobileTab a[href="#/reading"]').click();
    await page.waitForSelector('h1:has-text("阅读专项")');
    ok((await page.evaluate(() => location.hash)) === '#/reading', '底部「阅读」可导航');

    await page.locator('#mobileTab [data-more-open]').click();
    await page.waitForTimeout(350);
    ok(await page.locator('#mobileMore').evaluate((el) => el.classList.contains('open')), '「更多」面板可打开');
    await page.locator('#mobileMoreLinks a[href="#/records"]').click();
    await page.waitForSelector('h1:has-text("记录中心")');
    await page.waitForTimeout(350);
    ok(!(await page.locator('#mobileMore').evaluate((el) => el.classList.contains('open'))), '点击面板入口后面板关闭');
    ok((await page.evaluate(() => location.hash)) === '#/records', '「更多」入口可导航');

    const themeBefore = await page.evaluate(() => document.documentElement.dataset.theme);
    await page.locator('#mobileThemeBtn').click();
    const themeAfter = await page.evaluate(() => document.documentElement.dataset.theme);
    ok(themeBefore !== themeAfter, '手机顶栏可切换深浅色');

    for (const r of ROUTES) {
      await gotoRoute(page, r);
      await assertNoOverflow(page, `手机路由 ${r}`);
    }
    await ctx.close();
  }

  /* ---------------- 手机端做题页与标注 ---------------- */
  section('手机端做题页与触屏标注');
  {
    const ctx = await browser.newContext({
      viewport: { width: 390, height: 844 }, deviceScaleFactor: 2,
      isMobile: true, hasTouch: true
    });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/reading', { waitUntil: 'load' });
    await page.waitForSelector('h1:has-text("阅读专项")');
    await page.locator('[data-subtype="careful"]').click();
    await page.locator('[data-action="start-reading"]').click();
    await page.waitForSelector('.practice-layout');
    await assertNoOverflow(page, '仔细阅读做题页');
    const tabBox = await page.locator('#mobileTab').boundingBox();
    const mainPb = await page.locator('.main').evaluate((el) => parseFloat(getComputedStyle(el).paddingBottom));
    ok(mainPb >= 70, '主内容底部为固定标签栏留出空间');
    ok(tabBox && tabBox.y + tabBox.height <= 844.5, '底部标签栏固定在可视区域底部');

    /* 通过真实 DOM 选区触发 selectionchange，验证手机端点选标注条路径 */
    const created = await page.evaluate(() => {
      const block = document.querySelector('.passage-card [data-block]');
      if (!block) return false;
      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      let node = null;
      while (walker.nextNode()) {
        if (walker.currentNode.nodeValue.trim().length > 20) { node = walker.currentNode; break; }
      }
      if (!node) return false;
      const range = document.createRange();
      range.setStart(node, 1);
      range.setEnd(node, Math.min(node.nodeValue.length, 18));
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      return true;
    });
    ok(created, '可在文章中建立文字选区');
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    ok(await page.locator('#selBar').evaluate((el) => el.classList.contains('show')), '触屏选择文字后自动出现标注工具条');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="style-wave"]').click();
      await page.waitForTimeout(150);
      ok(await page.locator('.passage-card .anno.wave').count() > 0, '触屏工具条可应用波浪线标注');
    }

    await page.evaluate(() => { location.hash = '#/listening'; });
    await page.waitForSelector('[data-action="start-listening"]');
    await page.locator('[data-action="start-listening"]').click();
    await page.waitForSelector('.audio-bar');
    await assertNoOverflow(page, '听力做题页');

    await page.evaluate(() => { location.hash = '#/jingting'; });
    await page.waitForSelector('[data-action="jt-start"]');
    await page.locator('[data-action="jt-start"]').click();
    await page.waitForSelector('.jt-layout');
    await assertNoOverflow(page, '精听做题页');

    await page.evaluate(() => { location.hash = '#/translation'; });
    await page.waitForSelector('[data-action="tr-start"]');
    await page.locator('[data-action="tr-start"]').click();
    await page.waitForSelector('textarea.answer');
    await assertNoOverflow(page, '翻译做题页');

    await page.evaluate(() => { location.hash = '#/writing'; });
    await page.waitForSelector('[data-action="wr-start"]');
    await page.locator('[data-action="wr-start"]').click();
    await page.waitForSelector('textarea.answer');
    await assertNoOverflow(page, '写作做题页');

    await page.evaluate(() => { location.hash = '#/exam'; });
    await page.waitForSelector('[data-action="exam-start"]');
    await page.locator('[data-action="exam-start"]').click();
    await page.waitForSelector('.exam-top');
    await assertNoOverflow(page, '整卷模拟做题页');

    await ctx.close();
  }

  /* ---------------- 超窄屏 ---------------- */
  section('超窄屏 320×640');
  {
    const ctx = await browser.newContext({
      viewport: { width: 320, height: 640 }, deviceScaleFactor: 2,
      isMobile: true, hasTouch: true
    });
    const page = await newPage(ctx);
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    for (const r of ['home', 'reading', 'listening', 'exam', 'records']) {
      await gotoRoute(page, r);
      await assertNoOverflow(page, `320px 路由 ${r}`);
    }
    const tabItems = await page.locator('#mobileTab .mobile-tab-item').evaluateAll((els) => els.map((el) => el.getBoundingClientRect().width));
    ok(tabItems.every((w) => w >= 50), '320px 下底部每个标签仍有足够点击宽度');
    await ctx.close();
  }

  /* ---------------- PWA 安装与离线 ---------------- */
  section('PWA 安装条件与离线');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, serviceWorkers: 'allow' });
    const page = await newPage(ctx);
    await page.goto(baseUrl, { waitUntil: 'load' });
    const manifest = await page.evaluate(async () => {
      const href = document.querySelector('link[rel="manifest"]').href;
      const res = await fetch(href);
      return res.json();
    });
    ok(manifest.display === 'standalone', 'manifest 为 standalone');
    ok(manifest.icons && manifest.icons.some((i) => i.sizes === '512x512'), 'manifest 含 512 图标');
    const iconsOk = await page.evaluate(async (icons) => {
      for (const icon of icons) {
        const res = await fetch(icon.src);
        if (!res.ok) return false;
      }
      return true;
    }, manifest.icons.filter((i) => i.purpose !== 'maskable'));
    ok(iconsOk, 'manifest 引用的图标均可访问');

    const swReady = await page.evaluate(async () => {
      const reg = await navigator.serviceWorker.ready;
      return !!(reg && reg.active);
    });
    ok(swReady, 'Service Worker 已激活');
    await page.waitForTimeout(300);
    await page.reload({ waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    const controlled = await page.evaluate(() => !!(navigator.serviceWorker.controller));
    ok(controlled, '刷新后页面由 Service Worker 接管');

    const audio = await page.evaluate(async () => {
      const res = await fetch('audio/2019-06-1.mp3', { headers: { Range: 'bytes=0-99' } });
      const buf = await res.arrayBuffer();
      return { status: res.status, bytes: buf.byteLength, range: res.headers.get('content-range'), type: res.headers.get('content-type') };
    });
    ok(audio.status === 206 && audio.bytes === 100, '音频 Range 请求返回 206 与 100 字节');
    ok(/^bytes 0-99\/\d+$/.test(audio.range || '') && audio.type === 'audio/mpeg', '音频响应含 Content-Range 与 audio/mpeg');

    await ctx.setOffline(true);
    await page.reload({ waitUntil: 'load' });
    await page.waitForSelector('#view .page', { timeout: 10000 });
    ok((await page.locator('#view').innerText()).length > 100, '断网后页面仍可打开并渲染');
    const offlineAudio = await page.evaluate(async () => {
      const res = await fetch('audio/2019-06-1.mp3', { headers: { Range: 'bytes=0-99' } });
      return { status: res.status, bytes: (await res.arrayBuffer()).byteLength };
    });
    ok(offlineAudio.status === 206 && offlineAudio.bytes === 100, '断网后可播放已缓存音频的指定片段');
    await ctx.setOffline(false);
    await ctx.close();
  }

  /* ---------------- Electron 桌面应用（源码运行） ---------------- */
  section('Electron 桌面应用');
  {
    const electronPath = (await import('electron')).default;
    const electronApp = await electron.launch({
      executablePath: electronPath,
      args: [ROOT],
      env: { ...process.env, ELECTRON_DISABLE_SECURITY_WARNINGS: 'true' }
    });
    const win = await electronApp.firstWindow();
    await win.waitForSelector('#view .page', { timeout: 20000 });
    ok((await win.title()).includes('六级学习') || (await win.title()).includes('CET-6'), 'Electron 窗口标题正确');
    ok((await win.url()).startsWith('file:'), 'Electron 通过本地 file 协议加载，无本地端口占用');
    ok(await win.locator('.sidebar').isVisible() || (await win.evaluate(() => innerWidth)) <= 860, 'Electron 页面渲染成功');
    ok(await win.locator('#nav .nav-item').count() === 9, 'Electron 中 9 个模块入口齐全');
    await win.evaluate(() => localStorage.setItem('cet6.electron.probe', 'ok'));
    await win.reload({ waitUntil: 'load' });
    await win.waitForSelector('#view .page');
    ok((await win.evaluate(() => localStorage.getItem('cet6.electron.probe'))) === 'ok', 'Electron 的 localStorage 刷新后仍保留');
    const duration = await win.evaluate(() => new Promise((resolve, reject) => {
      const audio = new Audio('audio/2019-06-1.mp3');
      audio.preload = 'metadata';
      audio.onloadedmetadata = () => resolve(audio.duration);
      audio.onerror = () => reject(new Error('audio load error'));
      setTimeout(() => reject(new Error('audio metadata timeout')), 8000);
    }));
    ok(typeof duration === 'number' && duration > 30, 'Electron 能读取本地听力 MP3 元数据（' + Math.round(duration) + 's）');
    await electronApp.close();
  }
} finally {
  await browser.close();
  if (server) server.kill();
}

const ignorable = browserErrors.filter((e) => !/favicon|ERR_INTERNET_DISCONNECTED|Failed to load resource.*net::ERR/i.test(e));
if (ignorable.length) {
  console.log('\n浏览器报错（非预期）：');
  ignorable.forEach((e) => console.log('  ' + e));
}
ok(ignorable.length === 0, '全程无未预期的浏览器运行时报错');
console.log(`\n${failures.length ? '存在失败 ❌' : '全部通过 ✅'}  ${passed} 项通过，${failures.length} 项失败`);
if (failures.length) {
  console.log(failures.map((f) => ' - ' + f).join('\n'));
  process.exitCode = 1;
}
