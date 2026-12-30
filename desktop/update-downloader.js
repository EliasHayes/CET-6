/* 应用内更新下载器：多连接分块、断点续传、自动选源与失败重试。
   只负责把文件完整写到目标路径；SHA-256 校验由主进程在下载完成后进行。 */
'use strict';

const fs = require('fs');
const http = require('http');
const https = require('https');
const path = require('path');

const CHUNK_SIZE = 2 * 1024 * 1024;
const PARALLEL = 8;
const PROBE_BYTES = 64 * 1024;
const PROBE_TIMEOUT = 15000;
const IDLE_TIMEOUT = 120000;
const MAX_ATTEMPTS = 2;

function allowedUrl(url, allowHttp) {
  if (typeof url !== 'string' || !url) return false;
  if (/^https:\/\//i.test(url)) return true;
  return !!allowHttp && /^http:\/\//i.test(url);
}

function unique(list) {
  const seen = {};
  const out = [];
  list.forEach(function (u) {
    if (typeof u !== 'string' || !u || seen[u]) return;
    seen[u] = 1;
    out.push(u);
  });
  return out;
}

function delay(ms) {
  return new Promise(function (resolve) { setTimeout(resolve, ms); });
}

function errorMessage(err) {
  return err && err.message ? err.message : String(err || '下载失败');
}

function requestStream(url, headers, allowHttp, redirects) {
  redirects = redirects || 0;
  return new Promise(function (resolve, reject) {
    if (!allowedUrl(url, allowHttp)) return reject(new Error('更新地址不受信任'));
    if (redirects > 10) return reject(new Error('更新地址重定向过多'));
    const mod = /^https:/i.test(url) ? https : http;
    const req = mod.get(url, {
      headers: Object.assign({
        'User-Agent': 'CET6-Study-Updater',
        'Accept': '*/*',
        'Connection': 'close'
      }, headers || {}),
      timeout: IDLE_TIMEOUT
    }, function (res) {
      const status = res.statusCode || 0;
      if (status >= 300 && status < 400 && res.headers.location) {
        res.resume();
        const next = new URL(res.headers.location, url).toString();
        requestStream(next, headers, allowHttp, redirects + 1).then(resolve, reject);
        return;
      }
      resolve({ req: req, res: res });
    });
    req.on('timeout', function () { req.destroy(new Error('下载连接超时（长时间无数据）')); });
    req.on('error', reject);
  });
}

function probeSource(url, expectedSize, allowHttp) {
  return new Promise(function (resolve, reject) {
    let settled = false;
    function done(err, value) {
      if (settled) return;
      settled = true;
      if (err) reject(err); else resolve(value);
    }
    requestStream(url, { Range: 'bytes=0-' + (PROBE_BYTES - 1) }, allowHttp, 0).then(function (pair) {
      const res = pair.res;
      const status = res.statusCode || 0;
      let rangeSupported = false;
      let total = 0;
      if (status === 206) {
        const m = /^bytes (\d+)-(\d+)\/(\d+|\*)$/.exec(res.headers['content-range'] || '');
        if (!m || m[1] !== '0') {
          res.resume();
          return done(new Error('下载源返回的分块范围不正确'));
        }
        rangeSupported = true;
        total = m[3] === '*' ? 0 : Number(m[3]);
      } else if (status === 200) {
        total = Number(res.headers['content-length'] || 0);
      } else {
        res.resume();
        return done(new Error('下载源返回 HTTP ' + status));
      }
      if (expectedSize && total && total !== expectedSize) {
        res.resume();
        return done(new Error('下载源文件大小不一致'));
      }
      let bytes = 0;
      const started = Date.now();
      const timer = setTimeout(function () {
        res.destroy(new Error('测速超时'));
        done(new Error('测速超时'));
      }, PROBE_TIMEOUT);
      res.on('data', function (chunk) {
        bytes += chunk.length;
        if (total && bytes >= total) {
          clearTimeout(timer);
          done(null, { url: url, bytes: bytes, total: total, rangeSupported: rangeSupported, speed: bytes / Math.max(1, Date.now() - started) });
          return;
        }
        if (bytes >= PROBE_BYTES) {
          clearTimeout(timer);
          res.destroy();
          done(null, { url: url, bytes: bytes, total: total, rangeSupported: rangeSupported, speed: bytes / Math.max(1, Date.now() - started) });
        }
      });
      res.on('end', function () {
        clearTimeout(timer);
        if (bytes > 0) done(null, { url: url, bytes: bytes, total: total, rangeSupported: rangeSupported, speed: bytes / Math.max(1, Date.now() - started) });
        else done(new Error('下载源没有返回数据'));
      });
      res.on('error', function (err) {
        clearTimeout(timer);
        if (bytes > 0) done(null, { url: url, bytes: bytes, total: total, rangeSupported: rangeSupported, speed: bytes / Math.max(1, Date.now() - started) });
        else done(err);
      });
    }, reject);
  });
}

async function probeSources(sources, expectedSize, allowHttp) {
  const results = await Promise.all(sources.map(function (url) {
    return probeSource(url, expectedSize, allowHttp).then(function (p) { return p; }, function (err) {
      return { url: url, error: errorMessage(err) };
    });
  }));
  const good = results.filter(function (p) { return !p.error; });
  if (!good.length) {
    const detail = results.map(function (p) { return p.error; }).join('；');
    throw new Error('所有下载源都无法连接：' + detail);
  }
  good.sort(function (a, b) { return b.speed - a.speed; });
  return { results: results, ordered: good.map(function (p) { return p.url; }) };
}

function parseContentRange(header) {
  const m = /^bytes (\d+)-(\d+)\/(\d+|\*)$/.exec(String(header || ''));
  if (!m) return null;
  return { start: Number(m[1]), end: Number(m[2]), total: m[3] === '*' ? 0 : Number(m[3]) };
}

async function downloadSingle(urls, dest, expectedSize, onProgress, allowHttp) {
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  let lastError = null;
  for (let ui = 0; ui < urls.length; ui++) {
    const url = urls[ui];
    for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
      try {
        let offset = fs.existsSync(dest) ? fs.statSync(dest).size : 0;
        if (expectedSize && offset > expectedSize) { fs.rmSync(dest, { force: true }); offset = 0; }
        const headers = offset > 0 ? { Range: 'bytes=' + offset + '-' } : {};
        const pair = await requestStream(url, headers, allowHttp, 0);
        const res = pair.res;
        const status = res.statusCode || 0;
        let total = expectedSize || 0;
        let append = false;
        if (status === 206) {
          const cr = parseContentRange(res.headers['content-range']);
          if (!cr || cr.start !== offset) { res.resume(); throw new Error('下载源返回的分块范围不正确'); }
          append = offset > 0;
          if (cr.total) total = cr.total;
        } else if (status === 200) {
          append = false;
          offset = 0;
          total = Number(res.headers['content-length'] || 0) || total;
        } else {
          res.resume();
          throw new Error('下载源返回 HTTP ' + status);
        }
        const out = fs.createWriteStream(dest, { flags: append ? 'a' : 'w' });
        let received = offset;
        await new Promise(function (resolve, reject) {
          let done = false;
          function finish(err) {
            if (done) return;
            done = true;
            if (err) { res.destroy(); out.destroy(); reject(err); }
            else resolve();
          }
          res.on('data', function (chunk) {
            received += chunk.length;
            if (onProgress) onProgress(received, total || received, { threads: 1, stream: true });
          });
          res.on('error', finish);
          res.on('aborted', function () { finish(new Error('下载连接中断')); });
          out.on('error', finish);
          out.on('finish', function () { finish(); });
          res.pipe(out);
        });
        if (expectedSize && received !== expectedSize) throw new Error('下载不完整：已接收 ' + received + ' / ' + expectedSize + ' 字节');
        return { bytes: received, total: total || received, mode: 'single' };
      } catch (err) {
        lastError = err;
        if (attempt < MAX_ATTEMPTS) await delay(700 * attempt);
      }
    }
  }
  throw new Error('下载更新包失败：' + errorMessage(lastError));
}

function chunkPath(partsDir, index) {
  return path.join(partsDir, 'part-' + index + '.bin');
}

async function downloadChunk(index, urls, partsDir, start, end, allowHttp, progress) {
  const expected = end - start + 1;
  const target = chunkPath(partsDir, index);
  const tmp = target + '.tmp';
  let lastError = null;
  for (let ui = 0; ui < urls.length; ui++) {
    const url = urls[ui];
    for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
      progress[index] = 0;
      try {
        fs.rmSync(tmp, { force: true });
        const pair = await requestStream(url, { Range: 'bytes=' + start + '-' + end }, allowHttp, 0);
        const res = pair.res;
        const status = res.statusCode || 0;
        if (status !== 206) {
          res.resume();
          throw new Error('下载源未返回 206 分块（HTTP ' + status + '）');
        }
        const cr = parseContentRange(res.headers['content-range']);
        if (!cr || cr.start !== start || cr.end !== end) {
          res.resume();
          throw new Error('下载源返回的分块范围不正确');
        }
        const out = fs.createWriteStream(tmp, { flags: 'w' });
        let received = 0;
        await new Promise(function (resolve, reject) {
          let done = false;
          function finish(err) {
            if (done) return;
            done = true;
            if (err) { res.destroy(); out.destroy(); reject(err); }
            else resolve();
          }
          res.on('data', function (chunk) {
            received += chunk.length;
            progress[index] = received;
            if (received > expected) finish(new Error('下载源返回了过多数据'));
          });
          res.on('error', finish);
          res.on('aborted', function () { finish(new Error('下载连接中断')); });
          out.on('error', finish);
          out.on('finish', function () { finish(); });
          res.pipe(out);
        });
        if (received !== expected) throw new Error('分块下载不完整');
        fs.renameSync(tmp, target);
        progress[index] = expected;
        return;
      } catch (err) {
        lastError = err;
        progress[index] = 0;
        fs.rmSync(tmp, { force: true });
        if (attempt < MAX_ATTEMPTS) await delay(900 * attempt);
      }
    }
  }
  throw new Error('分块下载失败：' + errorMessage(lastError));
}

async function downloadChunks(rangeUrls, dest, total, onProgress, allowHttp) {
  const partsDir = dest + '.parts';
  fs.mkdirSync(partsDir, { recursive: true });
  const count = Math.ceil(total / CHUNK_SIZE);
  const progress = new Array(count).fill(0);
  let completedBytes = 0;
  for (let i = 0; i < count; i++) {
    const expected = Math.min(CHUNK_SIZE, total - i * CHUNK_SIZE);
    const file = chunkPath(partsDir, i);
    if (fs.existsSync(file) && fs.statSync(file).size === expected) progress[i] = expected;
    else fs.rmSync(file, { force: true });
  }
  let abortError = null;
  let nextIndex = 0;
  const emit = function () {
    let sum = 0;
    for (let i = 0; i < progress.length; i++) sum += progress[i];
    if (onProgress) onProgress(sum, total, { threads: PARALLEL, stream: false });
  };
  const timer = setInterval(emit, 160);
  emit();
  const workers = [];
  for (let w = 0; w < Math.min(PARALLEL, count); w++) {
    workers.push((async function () {
      while (!abortError) {
        const i = nextIndex++;
        if (i >= count) return;
        const expected = Math.min(CHUNK_SIZE, total - i * CHUNK_SIZE);
        const existing = chunkPath(partsDir, i);
        if (fs.existsSync(existing) && fs.statSync(existing).size === expected) { progress[i] = expected; continue; }
        try {
          await downloadChunk(i, rangeUrls, partsDir, i * CHUNK_SIZE, i * CHUNK_SIZE + expected - 1, allowHttp, progress);
        } catch (err) {
          if (!abortError) abortError = err;
          return;
        }
      }
    })());
  }
  await Promise.all(workers);
  clearInterval(timer);
  if (abortError) throw abortError;
  const fh = await fs.promises.open(dest, 'w');
  try {
    for (let i = 0; i < count; i++) {
      const buf = await fs.promises.readFile(chunkPath(partsDir, i));
      await fh.write(buf, 0, buf.length, null);
    }
  } finally {
    await fh.close();
  }
  const finalSize = fs.statSync(dest).size;
  if (finalSize !== total) throw new Error('合并后的更新包大小不正确：' + finalSize + ' / ' + total);
  fs.rmSync(partsDir, { recursive: true, force: true });
  if (onProgress) onProgress(total, total, { threads: PARALLEL, stream: false });
  return { bytes: total, total: total, mode: 'parallel' };
}

async function downloadUpdate(asset, dest, options) {
  options = options || {};
  const allowHttp = !!options.allowHttp;
  const sources = unique([asset && asset.url].concat((asset && asset.mirrors) || [])).filter(function (u) { return allowedUrl(u, allowHttp); });
  if (!sources.length) throw new Error('没有可用的更新下载地址');
  const expectedSize = Number(asset.size) || 0;
  const probed = await probeSources(sources, expectedSize, allowHttp);
  const ordered = probed.ordered;
  let size = expectedSize;
  if (!size) {
    for (let i = 0; i < probed.results.length; i++) {
      if (!probed.results[i].error && probed.results[i].total) { size = probed.results[i].total; break; }
    }
  }
  const rangeUrls = ordered.filter(function (url) {
    const p = probed.results.find(function (x) { return x.url === url; });
    return p && !p.error && p.rangeSupported;
  });
  let parallelError = null;
  if (rangeUrls.length && size > 0) {
    try {
      const result = await downloadChunks(rangeUrls, dest, size, options.onProgress, allowHttp);
      return Object.assign(result, { sources: ordered });
    } catch (err) {
      parallelError = err;
    }
  }
  try {
    const result = await downloadSingle(ordered, dest, size, options.onProgress, allowHttp);
    fs.rmSync(dest + '.parts', { recursive: true, force: true });
    return Object.assign(result, { sources: ordered });
  } catch (err) {
    if (parallelError) throw new Error(errorMessage(parallelError) + '；备用单连接下载也失败：' + errorMessage(err));
    throw err;
  }
}

module.exports = {
  downloadUpdate: downloadUpdate,
  allowedUrl: allowedUrl
};
