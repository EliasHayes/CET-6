/* 六级真题通 Electron 主进程
   Windows / macOS / Linux 共用；网页资源与手机端来自同一个 app/ 目录。 */
'use strict';

const { app, BrowserWindow, Menu, shell, ipcMain } = require('electron');
const crypto = require('crypto');
const fs = require('fs');
const https = require('https');
const http = require('http');
const path = require('path');
const { spawn } = require('child_process');
const { downloadUpdate } = require('./update-downloader');

const APP_ID = 'com.cet6.study';
const APP_NAME = '六级真题通';
/* 正式版从 GitHub 最新 Release 的 update.json 读取版本与安装包；本地测试可通过环境变量指向测试源。
   国内网络直连 GitHub 经常超时或失败，清单采用「GitHub 主源 + 国内可达镜像」并发竞速，任一成功即用。 */
const UPDATE_MANIFEST_URL = process.env.CET6_UPDATE_URL || 'https://github.com/EliasHayes/CET-6/releases/latest/download/update.json';
const GH_LATEST_MANIFEST = 'https://github.com/EliasHayes/CET-6/releases/latest/download/update.json';
const GH_RAW_MANIFEST = 'https://raw.githubusercontent.com/EliasHayes/CET-6/main/update.json';
const UPDATE_MANIFEST_PRIMARY = [
  GH_LATEST_MANIFEST,
  'https://gh-proxy.com/' + GH_LATEST_MANIFEST,
  'https://ghproxy.net/' + GH_LATEST_MANIFEST,
  'https://gh-proxy.com/' + GH_RAW_MANIFEST,
  GH_RAW_MANIFEST
];
const UPDATE_MANIFEST_FALLBACK = [
  'https://cdn.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json',
  'https://fastly.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json',
  'https://gcore.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json'
];
const UPDATE_ALLOW_HTTP = !!process.env.CET6_UPDATE_URL;
const UPDATE_DRY_RUN = process.env.CET6_UPDATE_DRY_RUN === '1';
let mainWindow = null;
let pendingUpdate = null;

if (process.platform === 'win32') app.setAppUserModelId(APP_ID);

/* ------------------------- 应用内更新 ------------------------- */

function parseVersion(v) {
  return String(v || '0').replace(/^v/i, '').split('.').map(function (x) { return parseInt(x, 10) || 0; });
}

function compareVersions(a, b) {
  const pa = parseVersion(a), pb = parseVersion(b);
  const n = Math.max(pa.length, pb.length);
  for (let i = 0; i < n; i++) {
    const x = pa[i] || 0, y = pb[i] || 0;
    if (x !== y) return x > y ? 1 : -1;
  }
  return 0;
}

function allowedUpdateUrl(url) {
  if (/^https:\/\//i.test(url)) return true;
  return UPDATE_ALLOW_HTTP && /^http:\/\//i.test(url);
}

function httpGetBuffer(url, redirects, onResponse, timeoutMs) {
  const timeout = Number(timeoutMs) > 0 ? Number(timeoutMs) : 45000;
  return new Promise(function (resolve, reject) {
    let settled = false;
    function fail(err) {
      if (settled) return;
      settled = true;
      reject(err instanceof Error ? err : new Error(String(err)));
    }
    if (!allowedUpdateUrl(url)) return fail(new Error('更新地址不受信任'));
    if (redirects > 8) return fail(new Error('更新地址重定向过多'));
    const mod = /^https:/i.test(url) ? https : http;
    const req = mod.get(url, {
      headers: { 'User-Agent': 'CET6-Study-Updater', 'Accept': '*/*', 'Cache-Control': 'no-cache' },
      timeout: timeout
    }, function (res) {
      const status = res.statusCode || 0;
      if (status >= 300 && status < 400 && res.headers.location) {
        res.resume();
        const next = new URL(res.headers.location, url).toString();
        httpGetBuffer(next, redirects + 1, onResponse, timeout).then(resolve, fail);
        return;
      }
      if (status !== 200) {
        res.resume();
        return fail(new Error('更新服务器返回 HTTP ' + status));
      }
      if (onResponse) onResponse(res);
      const chunks = [];
      let size = 0;
      res.on('data', function (c) { chunks.push(c); size += c.length; });
      res.on('end', function () {
        if (settled) return;
        settled = true;
        resolve(Buffer.concat(chunks, size));
      });
      res.on('error', fail);
    });
    req.on('timeout', function () { req.destroy(new Error('连接更新服务器超时')); });
    req.on('error', fail);
  });
}

function fetchManifestFrom(url, timeoutMs) {
  return httpGetBuffer(url, 0, null, timeoutMs || 7000).then(function (buf) {
    let data;
    try { data = JSON.parse(buf.toString('utf8')); }
    catch (e) { throw new Error('更新清单格式错误'); }
    if (!data || typeof data !== 'object' || !String(data.version || '').trim()) throw new Error('更新清单缺少版本号');
    return data;
  });
}

/* 并发请求同一组清单地址，谁先成功用谁；全部失败时抛出最后一个错误 */
function raceUpdateManifest(urls, timeoutMs) {
  return new Promise(function (resolve, reject) {
    let pending = urls.length;
    let settled = false;
    let lastError = null;
    if (!pending) { reject(new Error('没有可用的更新源')); return; }
    urls.forEach(function (url) {
      fetchManifestFrom(url, timeoutMs).then(function (manifest) {
        if (settled) return;
        settled = true;
        resolve(manifest);
      }, function (err) {
        lastError = err;
        pending -= 1;
        if (!settled && pending === 0) reject(lastError || new Error('无法连接更新服务器'));
      });
    });
  });
}

function fetchUpdateManifest() {
  if (process.env.CET6_UPDATE_URL) {
    /* 本地测试：单源重试（允许 http） */
    let lastError = null;
    function attempt(n) {
      return fetchManifestFrom(UPDATE_MANIFEST_URL, 45000).catch(function (err) {
        lastError = err;
        if (n >= 3) throw lastError;
        return new Promise(function (resolve) { setTimeout(resolve, 700 * n); }).then(function () { return attempt(n + 1); });
      });
    }
    return attempt(1);
  }
  const primary = raceUpdateManifest(UPDATE_MANIFEST_PRIMARY, 6000);
  const fallback = raceUpdateManifest(UPDATE_MANIFEST_FALLBACK, 7000);
  fallback.catch(function () { /* 主源失败时再取结果 */ });
  return primary.catch(function () {
    return fallback.catch(function () {
      throw new Error('无法连接更新服务器，请检查网络后重试（国内网络可稍后再试）');
    });
  });
}

function normalizeNotes(notes) {
  if (Array.isArray(notes)) return notes.map(String);
  if (typeof notes === 'string' && notes.trim()) return notes.split(/\r?\n/).map(function (s) { return s.trim(); }).filter(Boolean);
  return [];
}

function platformAsset(manifest) {
  const assets = (manifest && manifest.assets) || {};
  if (process.platform === 'win32') return assets['windows-x64'] || assets.windows || null;
  if (process.platform === 'darwin') return assets['macos-arm64'] || assets['macos-x64'] || null;
  return null;
}

async function checkForUpdate() {
  const manifest = await fetchUpdateManifest();
  const current = app.getVersion();
  const latest = String(manifest.version || '').replace(/^v/i, '');
  if (!latest) throw new Error('更新清单缺少版本号');
  const available = compareVersions(latest, current) > 0;
  const asset = platformAsset(manifest);
  pendingUpdate = null;
  if (available && asset && asset.url) {
    pendingUpdate = {
      version: latest,
      url: asset.url,
      mirrors: Array.isArray(asset.mirrors) ? asset.mirrors.map(String) : [],
      sha256: String(asset.sha256 || '').toLowerCase(),
      name: String(asset.name || 'update.bin'),
      size: Number(asset.size || 0)
    };
  }
  return {
    ok: true,
    current: current,
    latest: latest,
    available: available,
    notes: normalizeNotes(manifest.notes),
    publishedAt: manifest.publishedAt || '',
    unsupportedPlatform: available && !pendingUpdate,
    assetName: pendingUpdate ? pendingUpdate.name : '',
    size: pendingUpdate ? Number(asset.size || 0) : 0,
    dryRun: UPDATE_DRY_RUN
  };
}

function sha256File(file) {
  return new Promise(function (resolve, reject) {
    const hash = crypto.createHash('sha256');
    const stream = fs.createReadStream(file);
    stream.on('data', function (chunk) { hash.update(chunk); });
    stream.on('error', reject);
    stream.on('end', function () { resolve(hash.digest('hex')); });
  });
}

function launchInstaller(dest) {
  /* /S 静默安装；--updated 允许覆盖运行中的应用；--force-run 安装完成后自动重新打开。 */
  const child = spawn(dest, ['/S', '--updated', '--force-run'], { detached: true, stdio: 'ignore', windowsHide: false });
  child.on('error', function () { /* 交给下方超时退出后的用户手动重开 */ });
  child.unref();
  pendingUpdate = null;
  setTimeout(function () { app.quit(); }, 900);
  return { ok: true, installing: true };
}

async function installDownloadedUpdate() {
  if (!pendingUpdate || !pendingUpdate.installerPath) throw new Error('更新包尚未下载完成');
  const dest = pendingUpdate.installerPath;
  if (!fs.existsSync(dest)) throw new Error('更新包不存在，请重新检查更新');
  if (pendingUpdate.sha256) {
    const hash = await sha256File(dest);
    if (hash !== pendingUpdate.sha256) {
      try { fs.unlinkSync(dest); } catch (e) { /* ignore */ }
      throw new Error('更新包校验失败（SHA-256 不一致），已取消安装');
    }
  }
  if (UPDATE_DRY_RUN) return { ok: true, dryRun: true };
  return launchInstaller(dest);
}

async function downloadAndInstallUpdate(options) {
  options = options || {};
  if (!pendingUpdate) throw new Error('请先检查更新');
  if (process.platform !== 'win32') throw new Error('当前平台暂不支持应用内自动更新，请前往 GitHub Releases 下载');
  const dir = path.join(app.getPath('temp'), 'cet6-update', pendingUpdate.version);
  const dest = path.join(dir, pendingUpdate.name.replace(/[\\/:*?"<>|]/g, '_'));
  let result = null;
  if (pendingUpdate.sha256 && fs.existsSync(dest)) {
    try {
      if (await sha256File(dest) === pendingUpdate.sha256) {
        result = { bytes: fs.statSync(dest).size, total: fs.statSync(dest).size, mode: 'cached' };
      }
    } catch (e) { /* ignore and download again */ }
  }
  if (!result) {
    let lastSent = 0, lastBytes = 0, lastTime = Date.now(), lastSpeed = 0;
    result = await downloadUpdate(pendingUpdate, dest, {
      allowHttp: UPDATE_ALLOW_HTTP,
      onProgress: function (received, total, info) {
        if (!mainWindow || mainWindow.isDestroyed()) return;
        const now = Date.now();
        if (now - lastTime >= 300) {
          lastSpeed = Math.max(0, (received - lastBytes) / Math.max(1, now - lastTime) * 1000);
          lastBytes = received;
          lastTime = now;
        }
        if (now - lastSent < 150 && !(total && received >= total)) return;
        lastSent = now;
        mainWindow.webContents.send('cet6-update:progress', {
          received: received,
          total: total,
          percent: total ? Math.min(100, Math.round(received / total * 100)) : 0,
          speed: Math.round(lastSpeed),
          threads: info && info.threads ? info.threads : 1
        });
      }
    });
  }
  if (pendingUpdate.sha256) {
    const hash = await sha256File(dest);
    if (hash !== pendingUpdate.sha256) {
      try { fs.unlinkSync(dest); } catch (e) { /* ignore */ }
      try { fs.rmSync(dest + '.parts', { recursive: true, force: true }); } catch (e) { /* ignore */ }
      throw new Error('更新包校验失败（SHA-256 不一致），已取消安装');
    }
  }
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('cet6-update:progress', { received: result.bytes, total: result.total || result.bytes, percent: 100, verifying: true });
  }
  pendingUpdate.installerPath = dest;
  if (UPDATE_DRY_RUN) return { ok: true, dryRun: true, bytes: result.bytes, path: dest };
  if (options.deferInstall) return { ok: true, downloaded: true, installReady: true, version: pendingUpdate.version };
  return launchInstaller(dest);
}

/* ------------------------- 坚果云 / WebDAV 同步 ------------------------- */

function isTrustedDavUrl(url) {
  return /^https:\/\//i.test(url) || /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?(\/|$)/i.test(url);
}

function webdavRequest(opts, redirects) {
  redirects = redirects || 0;
  return new Promise(function (resolve) {
    try {
      opts = opts || {};
      const method = String(opts.method || 'GET').toUpperCase();
      const url = String(opts.url || '');
      if (['GET', 'PUT', 'MKCOL', 'PROPFIND', 'HEAD'].indexOf(method) < 0) throw new Error('不支持的请求方法');
      if (!isTrustedDavUrl(url)) throw new Error('WebDAV 地址必须是 https（本机测试地址除外）');
      const body = opts.body == null ? '' : String(opts.body);
      if (body.length > 30 * 1024 * 1024) throw new Error('同步数据过大');
      const u = new URL(url);
      const headers = {
        'User-Agent': 'CET6-Study-Sync',
        'Accept': 'application/json, */*',
        'Content-Type': 'application/json; charset=utf-8'
      };
      if (opts.username || opts.password) {
        headers.Authorization = 'Basic ' + Buffer.from(String(opts.username || '') + ':' + String(opts.password || ''), 'utf8').toString('base64');
      }
      if (body && method !== 'GET' && method !== 'HEAD') headers['Content-Length'] = Buffer.byteLength(body);
      const mod = u.protocol === 'https:' ? https : http;
      const req = mod.request(u, { method: method, headers: headers, timeout: 30000 }, function (res) {
        const status = res.statusCode || 0;
        if ([301, 302, 303, 307, 308].indexOf(status) >= 0 && res.headers.location) {
          res.resume();
          if (redirects >= 5) return resolve({ ok: false, error: 'WebDAV 重定向过多' });
          const next = new URL(res.headers.location, url).toString();
          return webdavRequest(Object.assign({}, opts, { url: next }), redirects + 1).then(function (r) { resolve(r); }, function (e) { resolve({ ok: false, error: (e && e.message) || String(e) }); });
        }
        const chunks = [];
        let size = 0;
        res.on('data', function (c) { size += c.length; if (size <= 30 * 1024 * 1024) chunks.push(c); });
        res.on('end', function () {
          if (size > 30 * 1024 * 1024) return resolve({ ok: false, error: '云端返回数据过大' });
          resolve({ ok: true, status: status, body: Buffer.concat(chunks).toString('utf8') });
        });
        res.on('error', function (e) { resolve({ ok: false, error: (e && e.message) || String(e) }); });
      });
      req.on('timeout', function () { req.destroy(new Error('连接 WebDAV 超时')); });
      req.on('error', function (e) { resolve({ ok: false, error: (e && e.message) || String(e) }); });
      if (body && method !== 'GET' && method !== 'HEAD') req.write(body);
      req.end();
    } catch (e) {
      resolve({ ok: false, error: (e && e.message) || String(e) });
    }
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1360,
    height: 900,
    minWidth: 360,
    minHeight: 560,
    show: false,
    title: APP_NAME,
    backgroundColor: '#f4f6fb',
    autoHideMenuBar: process.platform !== 'darwin',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      spellcheck: false,
      devTools: !app.isPackaged
    }
  });

  mainWindow.once('ready-to-show', () => mainWindow.show());
  mainWindow.on('closed', () => { mainWindow = null; });

  /* 学习 App 完全本地运行：只允许加载随包资源，禁止跳转到外部页面或新窗口。 */
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:\/\//i.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  mainWindow.webContents.on('will-navigate', (event, url) => {
    if (!/^file:/i.test(url)) {
      event.preventDefault();
      if (/^https?:\/\//i.test(url)) shell.openExternal(url);
    }
  });

  mainWindow.loadFile(path.join(__dirname, '..', 'app', 'index.html'));
  return mainWindow;
}

function buildMenu() {
  if (process.platform === 'darwin') {
    Menu.setApplicationMenu(Menu.buildFromTemplate([
      { role: 'appMenu' },
      { role: 'editMenu' },
      { role: 'viewMenu' },
      { role: 'windowMenu' }
    ]));
  } else {
    /* Windows/Linux 不显示菜单，但保留 Chromium 自带的复制、粘贴、缩放等快捷键。 */
    Menu.setApplicationMenu(null);
  }
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (!mainWindow) return;
    if (mainWindow.isMinimized()) mainWindow.restore();
    mainWindow.show();
    mainWindow.focus();
  });

  app.whenReady().then(() => {
    app.setName(APP_NAME);
    ipcMain.handle('cet6-update:check', async () => {
      try { return await checkForUpdate(); }
      catch (e) { return { ok: false, error: (e && e.message) || String(e) }; }
    });
    ipcMain.handle('cet6-update:install', async (_event, opts) => {
      try { return await downloadAndInstallUpdate(opts || {}); }
      catch (e) { return { ok: false, error: (e && e.message) || String(e) }; }
    });
    ipcMain.handle('cet6-update:install-ready', async () => {
      try { return await installDownloadedUpdate(); }
      catch (e) { return { ok: false, error: (e && e.message) || String(e) }; }
    });
    ipcMain.handle('cet6-sync:request', async (_event, opts) => webdavRequest(opts || {}));
    buildMenu();
    createWindow();
    app.on('activate', () => {
      if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
  });

  app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
  });
}
