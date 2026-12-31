/* 真实浏览器与 Electron 的界面冒烟测试。
   默认自动启动 app/server.js；也可用 CET6_URL 指向已运行的服务。
   用法：npm run test:ui */
import fs from 'node:fs';
import crypto from 'node:crypto';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { chromium, _electron as electron } from 'playwright-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP_PKG_VERSION = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8')).version;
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
const wordAudioRequests = [];
/* 50ms 静音 WAV：拦截在线单词发音请求，避免测试依赖外网且可断言请求地址 */
const SILENT_WAV = (() => {
  const dataLen = 400;
  const buf = Buffer.alloc(44 + dataLen);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + dataLen, 4); buf.write('WAVE', 8);
  buf.write('fmt ', 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(8000, 24); buf.writeUInt32LE(8000, 28); buf.writeUInt16LE(1, 32); buf.writeUInt16LE(8, 34);
  buf.write('data', 36); buf.writeUInt32LE(dataLen, 40); buf.fill(128, 44);
  return buf;
})();

async function newPage(context) {
  const page = await context.newPage();
  await page.route(/dictvoice/, async (route) => {
    wordAudioRequests.push(route.request().url());
    await route.fulfill({ status: 200, contentType: 'audio/wav', body: SILENT_WAV });
  });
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

async function enterFirstCard(page, selector = '[data-paper]') {
  await page.locator(selector).first().click();
  await page.waitForSelector('#enterMask.show');
  await page.locator('#enterMask [data-enter="ok"]').click();
}

async function selectWordInBlock(page, blockSelector, minLen = 6) {
  return page.evaluate(({ blockSelector, minLen }) => {
    const block = document.querySelector(blockSelector);
    if (!block) return '';
    if (block.scrollIntoView) block.scrollIntoView({ block: 'center', inline: 'nearest' });
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
    let node = null, word = '', offset = -1;
    const re = new RegExp('[A-Za-z]{' + minLen + ',}');
    while (walker.nextNode()) {
      const cur = walker.currentNode;
      const parent = cur.parentElement;
      if (parent && parent.closest && parent.closest('.anno')) continue;
      const m = (cur.nodeValue || '').match(re);
      if (m) { node = cur; word = m[0]; offset = m.index; break; }
    }
    if (!node) return '';
    const range = document.createRange();
    range.setStart(node, offset);
    range.setEnd(node, offset + word.length);
    const box = range.getBoundingClientRect();
    const vh = window.innerHeight || 800;
    if (box.top < 80 || box.bottom > vh - 160) {
      const card = node.parentElement && node.parentElement.closest ? node.parentElement.closest('.passage-card, .qpanel') : null;
      const cardScrollable = card && /(auto|scroll)/.test(getComputedStyle(card).overflowY) && card.scrollHeight > card.clientHeight;
      if (cardScrollable) card.scrollTop += box.top - vh / 2;
      else window.scrollBy(0, box.top - vh / 3);
    }
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
    node.parentElement.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
    return word;
  }, { blockSelector, minLen });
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
    ok((await page.title()).includes('六级真题通') || (await page.title()).includes('CET-6'), '页面标题正确');
    ok(await page.locator('.sidebar').isVisible(), '桌面端显示侧边栏');
    ok(!(await page.locator('#mobileTab').isVisible()), '桌面端隐藏手机底部栏');
    for (const r of ROUTES) {
      await gotoRoute(page, r);
      ok(await page.locator('#view .page-head h1').count() > 0, `路由 ${r} 正常渲染`);
    }
    await ctx.close();
  }

  /* ---------------- 套卷卡片确认框 ---------------- */
  section('套卷卡片 → 确认框 → 进入练习');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    const cases = [
      { route: 'listening', card: '[data-paper]', titleText: '进入听力练习', okText: '确认进入', target: '.audio-bar' },
      { route: 'reading', card: '[data-paper]', titleText: '选词填空', okText: '确认进入', target: '.practice-layout' },
      { route: 'translation', card: '[data-paper]', titleText: '进入翻译练习', okText: '确认进入', target: 'textarea.answer' },
      { route: 'writing', card: '[data-paper]', titleText: '进入写作练习', okText: '确认进入', target: 'textarea.answer' },
      { route: 'jingting', card: '[data-jtset]', titleText: '进入听力精听', okText: '确认进入', target: '.jt-layout' },
      { route: 'exam', card: '[data-paper]', titleText: '开始整卷模拟', okText: '确认开始', target: '.exam-top' }
    ];
    for (const c of cases) {
      await gotoRoute(page, c.route);
      await page.waitForSelector(c.card);
      const card = page.locator(c.card).first();
      const cardText = (await card.innerText()).split('\n')[0].trim();
      await card.click();
      await page.waitForSelector('#enterMask.show');
      const title = await page.locator('#enterTitle').innerText();
      const desc = await page.locator('#enterDesc').innerText();
      const okText = await page.locator('#enterOk').innerText();
      ok(title.includes(c.titleText), `${c.route} 点击套卷弹出「${title}」确认框`);
      ok(desc.includes(cardText.slice(0, 8)), `${c.route} 确认框显示所选套卷：${cardText}`);
      ok(okText === c.okText, `${c.route} 确认按钮文案正确（${okText}）`);
      ok(await page.locator('#enterMask [data-enter="cancel"]').isVisible(), `${c.route} 确认框有「取消」按钮`);

      await page.locator('#enterMask [data-enter="cancel"]').click();
      await page.waitForTimeout(120);
      ok(!(await page.locator('#enterMask').evaluate((el) => el.classList.contains('show'))), `${c.route} 取消后关闭确认框`);
      ok(await page.locator(c.target).count() === 0, `${c.route} 取消后没有进入练习页`);

      await card.click();
      await page.waitForSelector('#enterMask.show');
      await page.locator('#enterMask [data-enter="ok"]').click();
      await page.waitForSelector(c.target);
      ok(true, `${c.route} 确认后直接进入练习页`);
    }
    await ctx.close();
  }

  /* ---------------- 选词填空：原文 / 词库 / 整卷模拟划词 ---------------- */
  section('选词填空：原文、词库与整卷模拟划词标注');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/reading', { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    await page.locator('[data-subtype="cloze"]').click();
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('.practice-layout');
    ok(await page.locator('.passage-card [data-block="z"]').count() === 1, '选词填空原文带 data-block（可划词标注）');
    ok(await page.locator('.wordbank [data-block^="w:"]').count() === 15, '词库 15 个选项都带 data-block（可划词标注）');

    /* 跨空位选一段：起点在空位前的文本，终点在空位后的文本 */
    const spanInfo = await page.evaluate(() => {
      const block = document.querySelector('.passage-card [data-block="z"]');
      const btn = block.querySelector('[data-blank="26"]');
      if (!btn) return { error: 'no blank' };
      const nodes = [];
      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const cur = walker.currentNode;
        const parent = cur.parentElement;
        if (parent && parent.closest && (parent.closest('[data-blank]') || parent.closest('.anno'))) continue;
        nodes.push({ node: cur, before: !!(cur.compareDocumentPosition(btn) & Node.DOCUMENT_POSITION_FOLLOWING) });
      }
      const before = nodes.filter((x) => x.before).pop();
      const after = nodes.find((x) => !x.before);
      if (!before || !after) return { error: 'no surrounding text' };
      const startOff = Math.max(0, before.node.nodeValue.length - 12);
      const endOff = Math.min(after.node.nodeValue.length, 24);
      const range = document.createRange();
      range.setStart(before.node, startOff);
      range.setEnd(after.node, endOff);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      const common = range.commonAncestorContainer;
      const el = common.nodeType === 3 ? common.parentNode : common;
      el.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
      return { selected: sel.toString(), hasBlankContext: !!btn };
    });
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    ok(!spanInfo.error && spanInfo.selected.length > 10, '选词填空原文跨空位选中文字后可弹出标注工具条');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="hl-yellow"]').click();
      await page.waitForSelector('.passage-card [data-block="z"] .anno.hl.c-yellow');
    }
    const noteCheck = await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem('cet6.full.v2') || '{}');
      const key = Object.keys(s.notes || {}).find((k) => k.endsWith('|z'));
      const note = key ? s.notes[key][0] : null;
      const paper = key ? window.CET6_PAPERS.find((p) => p.paper_id === key.split('|')[0]) : null;
      const raw = paper && paper.reading && paper.reading.banked_cloze ? paper.reading.banked_cloze.passage : '';
      const rawSlice = note ? raw.slice(note.start, note.end) : '';
      const block = document.querySelector('.passage-card [data-block="z"]');
      const anno = block ? block.querySelector('.anno') : null;
      return {
        hasNote: !!note,
        matchesRaw: !!note && rawSlice === note.text,
        containsPlaceholder: rawSlice.includes('___26___'),
        blanks: block ? block.querySelectorAll('[data-blank]').length : 0,
        annoHasBlankButton: anno ? !!anno.querySelector('[data-blank]') : false
      };
    });
    ok(noteCheck.hasNote && noteCheck.matchesRaw && noteCheck.containsPlaceholder, '跨空位划线的偏移按原文占位符换算，标注落在正确原文位置');
    ok(noteCheck.blanks === 10 && noteCheck.annoHasBlankButton, '划线后 10 个空位仍可点击，标注内的空位按钮保留');

    await page.locator('.passage-card [data-blank="26"]').click();
    await page.waitForTimeout(150);
    ok(await page.locator('.passage-card .blank.active').count() === 1, '划线后点击空位仍可选中');

    /* 词库选项（button）里的文字可选中并单独保存标注 */
    const bankWord = await selectWordInBlock(page, '.wordbank [data-block="w:A"]', 6);
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    ok(!!bankWord, '词库选项 A 的文字可被选中');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="style-wave"]').click();
      await page.waitForTimeout(150);
    }
    const bankNote = await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem('cet6.full.v2') || '{}');
      const key = Object.keys(s.notes || {}).find((k) => k.endsWith('|w:A'));
      return { key: !!key, style: key ? s.notes[key][0].style : '', answered: (document.querySelector('.progress-text') || {}).textContent || '' };
    });
    ok(bankNote.key && bankNote.style === 'wave', '词库选项可划线并按 w:A 单独保存');
    ok(bankNote.answered.includes('已答 0 / 10'), '拖选词库选项文字不会误触填空');

    await page.locator('.wordbank [data-word="C"]').click();
    await page.waitForTimeout(150);
    ok((await page.locator('.progress-text').innerText()).includes('已答 1 / 10'), '普通点击词库仍能填入空格');

    /* 原文与词库里的单词都能标记进生词本 */
    const passageWord = await selectWordInBlock(page, '.passage-card [data-block="z"]', 8);
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="word"]').click();
      await page.waitForTimeout(150);
    }
    const passageVocab = await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem('cet6.full.v2') || '{}');
      return (s.vocab || []).find((v) => v.block === 'z') || null;
    });
    ok(!!passageWord && !!passageVocab && passageVocab.word === passageWord.toLowerCase()
      && passageVocab.sentence.toLowerCase().includes(passageVocab.word),
      '选词填空原文可标记生词并记录所在句子');

    const bankVocabWord = await selectWordInBlock(page, '.wordbank [data-block="w:B"]', 6);
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="word"]').click();
      await page.waitForTimeout(150);
    }
    const bankVocab = await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem('cet6.full.v2') || '{}');
      return (s.vocab || []).find((v) => v.block === 'w:B') || null;
    });
    ok(!!bankVocabWord && !!bankVocab && bankVocab.word === bankVocabWord.toLowerCase(), '词库选项可标记生词');
    await gotoRoute(page, 'vocab');
    ok((await page.locator('#view').innerText()).includes('选词填空词库 B'), '生词本来源显示选词填空词库 B');

    /* 整卷模拟里的选词填空同样可划词 */
    await gotoRoute(page, 'exam');
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('.exam-top');
    await page.locator('[data-action="exam-next"]').click();
    await page.waitForTimeout(200);
    await page.locator('[data-action="exam-next"]').click();
    await page.waitForSelector('.subtabs');
    ok(await page.locator('.passage-card [data-block="z"]').count() === 1
      && await page.locator('.wordbank [data-block^="w:"]').count() === 15,
      '整卷模拟的选词填空原文与词库也可划词标注');
    const examWord = await selectWordInBlock(page, '.passage-card [data-block="z"]', 6);
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    ok(!!examWord, '整卷模拟的选词填空原文可选中文字');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="style-line"]').click();
      await page.waitForTimeout(200);
    }
    const examState = await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem('cet6.full.v2') || '{}');
      const active = s.exam && s.exam.active;
      const key = active ? Object.keys(s.notes || {}).find((k) => k === active.paperId + '|z') : null;
      const list = key ? s.notes[key] : [];
      return { active: !!active, lineNotes: list.filter((n) => n.style === 'line').length };
    });
    ok(examState.active && examState.lineNotes > 0, '整卷模拟的选词填空划线可保存且模拟保持进行中');
    await ctx.close();
  }

  /* ---------------- 翻译参考译文 / 精听划词标注 ---------------- */
  section('翻译与精听：划词标注和生词');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/translation', { waitUntil: 'load' });
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('textarea.answer');
    await page.locator('textarea.answer').fill('In recent years, more and more Chinese young people choose to learn traditional crafts with great enthusiasm and patience.');
    await page.locator('[data-action="tr-submit"]').click();
    await page.waitForSelector('[data-block="tr:en"]');
    const trWord1 = await selectWordInBlock(page, '[data-block="tr:en"]', 6);
    await page.waitForSelector('#selBar.show');
    ok(!!trWord1, '翻译参考译文可选词：' + trWord1);
    ok(await page.locator('#selBar [data-note="word"]').isVisible(), '翻译参考译文选词后出现「标记生词」按钮');
    ok(await page.locator('#selBar .sel-style').count() >= 3 && await page.locator('#selBar .sel-dot.hl').count() >= 5, '翻译参考译文出现划线与荧光笔工具');
    await page.locator('#selBar .sel-dot.hl.c-yellow').click();
    await page.waitForTimeout(180);
    ok(await page.locator('[data-block="tr:en"] .anno.hl').count() > 0, '翻译参考译文可应用荧光笔标注');
    const trWord2 = await selectWordInBlock(page, '[data-block="tr:en"]', 6);
    await page.waitForSelector('#selBar.show');
    await page.locator('#selBar [data-note="word"]').click();
    await page.waitForTimeout(180);
    const trVocab = await page.evaluate(() => (JSON.parse(localStorage.getItem('cet6.full.v2')).vocab || []).filter(v => v.block === 'tr:en'));
    ok(!!trWord2 && trVocab.length === 1 && trVocab[0].word === trWord2.toLowerCase(), '翻译参考译文的生词可加入生词本：' + trWord2);
    await gotoRoute(page, 'vocab');
    ok((await page.locator('#view').innerText()).includes('翻译参考译文'), '生词本来源显示「翻译参考译文」');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/jingting', { waitUntil: 'load' });
    await page.waitForSelector('[data-jtset]');
    await enterFirstCard(page, '[data-jtset]');
    await page.waitForSelector('.jt-layout');
    await page.evaluate(() => { document.querySelector('#jtAudio').dataset.keep = 'yes'; });
    const jtWord = await selectWordInBlock(page, '[data-block="jt:en:0"]', 6);
    await page.waitForSelector('#selBar.show');
    ok(!!jtWord, '精听英文句子可选词：' + jtWord);
    ok(await page.locator('#selBar [data-note="word"]').isVisible(), '精听选词后出现「标记生词」按钮');
    await page.locator('#selBar .sel-dot.hl.c-green').click();
    await page.waitForTimeout(180);
    ok(await page.locator('[data-block="jt:en:0"] .anno.hl').count() > 0, '精听英文句子可应用荧光笔标注');
    ok(await page.evaluate(() => document.querySelector('#jtAudio').dataset.keep === 'yes'), '精听标注时保持原播放器不重渲染');
    ok(await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('cet6.full.v2')).notes || {}).some(k => k.indexOf('|jt:en:0') >= 0)), '精听标注写入本机记录');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/jingting', { waitUntil: 'load' });
    await page.waitForSelector('[data-jtset="2024-06-2"]');
    await page.locator('[data-jtset="2024-06-2"]').click();
    await page.waitForSelector('#enterMask.show');
    await page.locator('#enterMask [data-enter="ok"]').click();
    await page.waitForSelector('.jt-layout');
    const navLabels = await page.locator('.jt-sec').evaluateAll((els) => els.map((el) => el.textContent.trim()));
    for (const need of ['Section A · 长对话', '对话 1', '对话 2', 'Section B · 短文', '短文 1', '短文 2', 'Section C · 讲座/讲话', '讲座 1', '讲座 2', '讲座 3']) {
      ok(navLabels.includes(need), `2024-06-2 精听本套导航含「${need}」`);
    }
    const expectedStart = await page.evaluate(() => {
      const set = window.CET6_JINGTING.filter((s) => s.id === '2024-06-2')[0];
      const sec = set.sections.filter((s) => s.label === '对话 2')[0];
      return { start: sec.start, s: set.segments[sec.start].s, en: set.segments[sec.start].en };
    });
    await page.locator('.jt-sec', { hasText: /^对话 2$/ }).click();
    await page.waitForTimeout(500);
    ok(expectedStart.en.includes('Thomas Benjamin Grimm'), '2024-06-2 的对话 2 正文起句正确');
    ok(await page.locator('.jt-sent.active').getAttribute('data-seg') === String(expectedStart.start), '点击「对话 2」后高亮第 ' + (expectedStart.start + 1) + ' 句');
    const jtTime = await page.evaluate(() => document.querySelector('#jtAudio').currentTime);
    ok(Math.abs(jtTime - expectedStart.s) < 1.5, '点击「对话 2」后音频跳到第二篇对话起点（' + jtTime.toFixed(1) + 's）');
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
    await enterFirstCard(page);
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
    const mobileBar = await page.locator('#selBar').boundingBox();
    ok(await page.locator('#selBar').evaluate((el) => getComputedStyle(el).position === 'fixed'), '手机端标注工具条改为底部固定面板');
    ok(!!mobileBar && !!tabBox && mobileBar.y + mobileBar.height <= tabBox.y + 1 && mobileBar.x >= 0 && mobileBar.x + mobileBar.width <= 390.5,
      '手机端标注工具条停靠在底部标签栏上方，避开系统选词浮条与选区手柄');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="style-wave"]').click();
      await page.waitForTimeout(150);
      ok(await page.locator('.passage-card .anno.wave').count() > 0, '触屏工具条可应用波浪线标注');
    }

    /* 手机端选词填空：原文与词库都要能划词 */
    await page.locator('[data-action="reading-setup"]').click();
    await page.waitForSelector('[data-subtype="cloze"]');
    await page.locator('[data-subtype="cloze"]').click();
    await enterFirstCard(page);
    await page.waitForSelector('.practice-layout');
    const mobilePassageWord = await selectWordInBlock(page, '.passage-card [data-block="z"]', 8);
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    ok(!!mobilePassageWord, '手机端选词填空原文可选中文字');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="style-line"]').click();
      await page.waitForTimeout(150);
    }
    ok(await page.locator('.passage-card [data-block="z"] .anno.line').count() > 0, '手机端选词填空原文可划线');
    const mobileBankWord = await selectWordInBlock(page, '.wordbank [data-block="w:A"]', 6);
    await page.waitForSelector('#selBar.show', { timeout: 3000 }).catch(() => {});
    ok(!!mobileBankWord, '手机端词库选项可选中文字');
    if (await page.locator('#selBar').evaluate((el) => el.classList.contains('show'))) {
      await page.locator('#selBar [data-note="style-wave"]').click();
      await page.waitForTimeout(150);
    }
    ok(await page.locator('.wordbank [data-block="w:A"] .anno.wave').count() > 0, '手机端词库选项可划线');
    ok((await page.locator('.progress-text').innerText()).includes('已答 0 / 10'), '手机端拖选词库选项不会误触填空');

    await page.evaluate(() => { location.hash = '#/listening'; });
    await page.waitForSelector('[data-paper]');
    await page.locator('[data-paper]').first().click();
    await page.waitForSelector('#enterMask.show');
    const dialogBox = await page.locator('#enterMask .enter-dialog').boundingBox();
    ok(!!dialogBox && dialogBox.x >= 0 && dialogBox.x + dialogBox.width <= 390.5, '手机端确认框完整显示在可视区域内');
    ok(await page.locator('#enterMask [data-enter="cancel"]').isVisible() && await page.locator('#enterMask [data-enter="ok"]').isVisible(), '手机端确认框有取消和确认按钮');
    await page.locator('#enterMask [data-enter="cancel"]').click();
    await page.waitForTimeout(160);
    ok(!(await page.locator('#enterMask').evaluate((el) => el.classList.contains('show'))), '手机端点「取消」后留在套题目录');
    await enterFirstCard(page);
    await page.waitForSelector('.audio-bar');
    await assertNoOverflow(page, '听力做题页');

    await page.evaluate(() => { location.hash = '#/jingting'; });
    await page.waitForSelector('[data-jtset]');
    await enterFirstCard(page, '[data-jtset]');
    await page.waitForSelector('.jt-layout');
    const mobileJtWord = await selectWordInBlock(page, '[data-block="jt:en:0"]', 6);
    await page.waitForSelector('#selBar.show');
    ok(!!mobileJtWord && await page.locator('#selBar [data-note="word"]').isVisible(), '手机端精听选词后出现标注工具条');
    await page.locator('#selBar .sel-close').click();
    await assertNoOverflow(page, '精听做题页');
    ok(!(await page.locator('.jt-keys').isVisible()), '手机端精听不显示快捷键提醒');
    ok(await page.locator('.jt-player').evaluate((el) => getComputedStyle(el).position === 'sticky'), '手机端精听控制栏启用吸顶跟随');
    ok(await page.locator('.jt-player').evaluate((el) => el.classList.contains('collapsed')), '手机端精听控制栏默认收起为迷你条');
    const collapsedBox = await page.locator('.jt-player').boundingBox();
    ok(!!collapsedBox && collapsedBox.height <= 100, '收起态控制栏高度紧凑（≤100px）：' + (collapsedBox ? Math.round(collapsedBox.height) : 'null') + 'px');
    ok(!(await page.locator('[data-jt="loop"]').isVisible()), '收起态隐藏循环/遮罩等功能键，把屏幕留给句子');
    ok(await page.locator('.jt-navsel').isVisible(), '手机端精听控制栏带 Section / 篇目 选择器');
    await page.evaluate(() => window.scrollTo(0, 760));
    await page.waitForTimeout(250);
    const stickyBox = await page.locator('.jt-player').boundingBox();
    ok(!!stickyBox && stickyBox.y >= 40 && stickyBox.y <= 110 && stickyBox.height <= 100, '向下滚动时迷你控制栏停在顶部且不挡句子：y=' + (stickyBox ? Math.round(stickyBox.y) : 'null') + ' h=' + (stickyBox ? Math.round(stickyBox.height) : 'null'));
    await page.locator('.jt-expand').click();
    await page.waitForTimeout(200);
    ok(await page.locator('[data-jt="loop"]').isVisible(), '点「展开」后显示完整功能键（含单句循环）');
    const expandedBox = await page.locator('.jt-player').boundingBox();
    ok(!!expandedBox && expandedBox.height <= 200, '展开态控制栏保持紧凑（≤200px）：' + (expandedBox ? Math.round(expandedBox.height) : 'null') + 'px');
    await page.locator('[data-jt="loop"]').click();
    ok(await page.locator('[data-jt="loop"]').evaluate((el) => el.classList.contains('on')), '点「展开」后可直接点击功能键（单句循环）');
    await page.locator('[data-jt="loop"]').click();
    /* 手机端导航下拉：滚动到句子后直接跳到指定篇目 */
    const navOpt = await page.evaluate(() => {
      const sel = document.querySelector('.jt-navsel');
      if (!sel) return null;
      const opts = Array.from(sel.options).map((o) => ({ v: o.value, t: o.textContent }));
      const target = opts.find((o) => /讲座 2/.test(o.t)) || opts[opts.length - 1];
      return { count: opts.length, target };
    });
    ok(!!navOpt && navOpt.count >= 5, '导航下拉列出套内全部篇目：' + (navOpt ? navOpt.count : 0) + ' 项');
    await page.locator('.jt-navsel').selectOption(navOpt.target.v);
    await page.waitForTimeout(600);
    const afterNav = await page.evaluate(() => {
      const row = document.querySelector('.jt-sent.active');
      return { seg: row ? row.dataset.seg : '', sel: document.querySelector('.jt-navsel').value };
    });
    ok(afterNav.seg === navOpt.target.v && afterNav.sel === navOpt.target.v, '选择篇目后直接跳到该篇开头（第 ' + (parseInt(navOpt.target.v, 10) + 1) + ' 句）');
    await page.evaluate(() => window.scrollTo(0, 760));
    await page.waitForTimeout(200);
    await page.locator('.jt-collapse').click();
    await page.waitForTimeout(200);
    const collapsedAgain = await page.locator('.jt-player').boundingBox();
    ok(!!collapsedAgain && collapsedAgain.height <= 100, '点「收起」恢复迷你条，不挡句子');
    await page.evaluate(() => window.scrollTo(0, 0));

    await page.evaluate(() => { location.hash = '#/translation'; });
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('textarea.answer');
    await assertNoOverflow(page, '翻译做题页');

    await page.evaluate(() => { location.hash = '#/writing'; });
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('textarea.answer');
    await assertNoOverflow(page, '写作做题页');

    await page.evaluate(() => { location.hash = '#/exam'; });
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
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
    await gotoRoute(page, 'listening');
    await page.locator('[data-paper]').first().click();
    await page.waitForSelector('#enterMask.show');
    await assertNoOverflow(page, '320px 进入确认框');
    const narrowDialog = await page.locator('#enterMask .enter-dialog').boundingBox();
    ok(!!narrowDialog && narrowDialog.x >= 0 && narrowDialog.x + narrowDialog.width <= 320.5, '320px 下确认框不超出屏幕');
    await page.locator('#enterMask [data-enter="cancel"]').click();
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

  /* ---------------- 应用内更新（页面交互） ---------------- */
  section('应用内更新：按钮 / 确认框 / 进度');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await newPage(ctx);
    await page.addInitScript(() => {
      window.__CET6_NO_AUTO_UPDATE = true;
      window.__updateMode = 'available';
      window.__updateResolve = null;
      window.__updateInstallResolve = null;
      window.__updateOpts = null;
      window.__updateProgress = null;
      window.CET6_UPDATE = {
        check: () => {
          if (window.__updateMode === 'latest') {
            return Promise.resolve({ ok: true, current: '2.1.0', latest: '2.1.0', available: false });
          }
          if (window.__updateMode === 'error') {
            return Promise.resolve({ ok: false, error: '模拟网络异常' });
          }
          return Promise.resolve({
            ok: true, current: '2.1.0', latest: '9.9.9', available: true,
            notes: ['更新说明第一条', '更新说明第二条'], size: 10485760
          });
        },
        downloadAndInstall: (opts) => { window.__updateOpts = opts; return new Promise((resolve) => { window.__updateResolve = resolve; }); },
        installReady: () => new Promise((resolve) => { window.__updateInstallResolve = resolve; }),
        onProgress: (cb) => { window.__updateProgress = cb; return () => {}; }
      };
    });
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    ok(await page.locator('#updateBtn').isVisible(), '桌面侧边栏有「检查更新」按钮');
    await page.locator('#updateBtn').click();
    await page.waitForSelector('#updateMask.show');
    ok((await page.locator('#updateTitle').innerText()).includes('v9.9.9'), '检查更新后确认框显示新版本号');
    ok((await page.locator('#updateDesc').innerText()).includes('v2.1.0') && (await page.locator('#updateDesc').innerText()).includes('10.0 MB'), '确认框显示当前版本与更新包大小');
    ok(await page.locator('#updateNotes li').count() === 2, '确认框展示更新说明');
    ok((await page.locator('.update-hint').innerText()).includes('断点续传'), '更新确认框说明多源与断点续传');
    await page.locator('#updateCancel').click();
    await page.waitForTimeout(150);
    ok(!(await page.locator('#updateMask').evaluate((el) => el.classList.contains('show'))), '点「稍后」关闭更新确认框');
    await page.evaluate(() => { window.__updateMode = 'latest'; });
    await page.locator('#updateBtn').click();
    await page.waitForTimeout(200);
    ok((await page.locator('#toast').innerText()).includes('当前已是最新版本'), '无新版本时提示已是最新');
    await page.evaluate(() => { window.__updateMode = 'error'; });
    await page.locator('#updateBtn').click();
    await page.waitForTimeout(200);
    ok((await page.locator('#toast').innerText()).includes('检查更新失败'), '检查失败时给出提示');
    await page.evaluate(() => { window.__updateMode = 'available'; });
    await page.locator('#updateBtn').click();
    await page.waitForSelector('#updateMask.show');
    ok((await page.locator('#updateGo').innerText()) === '后台下载更新', '更新确认框提供后台下载按钮');
    await page.locator('#updateGo').click();
    await page.waitForTimeout(150);
    ok(await page.evaluate(() => window.__updateOpts && window.__updateOpts.deferInstall === true), '更新下载使用延后安装模式');
    ok(!(await page.locator('#updateMask').evaluate((el) => el.classList.contains('show'))), '开始下载后自动关闭弹窗，不阻塞使用');
    ok((await page.locator('#updateBtn').innerText()).includes('下载中'), '侧边栏显示后台下载状态');
    await page.evaluate(() => { window.__updateProgress({ received: 5242880, total: 10485760, percent: 50, threads: 8, speed: 225280 }); });
    ok((await page.locator('#updateBtn').innerText()).includes('50%'), '关闭弹窗后更新入口继续显示下载百分比');
    await page.locator('#updateBtn').click();
    await page.waitForSelector('#updateMask.show');
    ok(await page.locator('#updateGo').isDisabled(), '后台下载中重新打开弹窗仍显示下载状态');
    ok((await page.locator('#updateProgressText').innerText()).includes('50%'), '下载进度文本随事件更新到 50%');
    ok((await page.locator('#updateProgressBar').evaluate((el) => el.style.width)) === '50%', '下载进度条宽度更新到 50%');
    ok((await page.locator('#updateProgressText').innerText()).includes('8 连接')
      && (await page.locator('#updateProgressText').innerText()).includes('220 KB/s'), '下载进度显示并发连接数与速度');
    ok((await page.locator('#updateCancel').innerText()) === '后台下载', '下载中关闭按钮文案为后台下载');
    await page.locator('#updateCancel').click();
    await page.waitForTimeout(100);
    ok(!(await page.locator('#updateMask').evaluate((el) => el.classList.contains('show'))), '下载中可关闭弹窗继续做题');
    await page.evaluate(() => { window.__updateResolve({ ok: true, downloaded: true, installReady: true }); });
    await page.waitForTimeout(200);
    ok((await page.locator('#updateBtn').innerText()).includes('安装更新'), '下载完成但未自动安装，入口提示安装更新');
    ok((await page.locator('#toast').innerText()).includes('已下载完成'), '后台下载完成提示不打断当前操作');
    await page.locator('#updateBtn').click();
    await page.waitForSelector('#updateMask.show');
    ok((await page.locator('#updateGo').innerText()) === '安装并重启', '下载完成后再由用户点击安装并重启');
    ok((await page.locator('#updateProgressText').innerText()).includes('下载完成'), '更新确认框显示更新已下载完成');
    await page.locator('#updateGo').click();
    await page.waitForTimeout(150);
    ok((await page.locator('#updateProgressText').innerText()).includes('安装程序'), '点击安装后提示正在启动安装程序');
    await page.evaluate(() => { window.__updateInstallResolve({ ok: true, installing: true }); });
    await page.waitForTimeout(200);
    ok((await page.locator('#updateProgressText').innerText()).includes('自动重启'), '安装程序启动后提示完成后自动重启');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
    const page = await newPage(ctx);
    await page.addInitScript(() => { window.__CET6_NO_AUTO_UPDATE = true; });
    await ctx.route('**/update.json*', (route) => route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ version: '9.9.9', notes: ['网页更新说明'] })
    }));
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    await page.locator('#mobileTab [data-more-open]').click();
    await page.waitForTimeout(320);
    ok(await page.locator('#mobileUpdateBtn').isVisible(), '手机「更多」面板有「检查更新」入口');
    ok(await page.locator('#mobileSyncBtn').isVisible(), '手机「更多」面板有「云同步」入口');
    await page.locator('#mobileUpdateBtn').click();
    await page.waitForSelector('#updateMask.show');
    ok((await page.locator('#updateTitle').innerText()).includes('v9.9.9'), 'PWA 模式检查到网页 update.json 的新版本');
    ok((await page.locator('#updateNotes').innerText()).includes('网页更新说明'), 'PWA 更新确认框展示说明');
    ok((await page.locator('#updateCancel').innerText()) === '稍后', 'PWA 更新确认框有取消按钮');
    await page.locator('#updateCancel').click();
    await ctx.close();
  }

  /* ---------------- 坚果云 / WebDAV 云同步 ---------------- */
  section('WebDAV 云同步：配置 / 合并 / 自动上传');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await newPage(ctx);
    await page.addInitScript(() => {
      window.__davStore = {};
      window.__davDirs = {};
      window.__davRequests = [];
      window.__davAuth = null;
      window.CET6_SYNC = {
        request: (opts) => {
          window.__davRequests.push({ method: opts.method, url: opts.url });
          window.__davAuth = { user: opts.username, pass: opts.password };
          const pathname = new URL(opts.url).pathname;
          if (window.__davAuth.user !== 'tester@example.com' || window.__davAuth.pass !== 'app-secret') {
            return Promise.resolve({ ok: true, status: 401, body: 'unauthorized' });
          }
          const parentDir = pathname.slice(0, pathname.lastIndexOf('/') + 1);
          if (opts.method === 'MKCOL') {
            window.__davDirs[pathname] = true;
            return Promise.resolve({ ok: true, status: 201, body: '' });
          }
          if (opts.method === 'GET') {
            if (Object.prototype.hasOwnProperty.call(window.__davStore, pathname)) {
              return Promise.resolve({ ok: true, status: 200, body: window.__davStore[pathname] });
            }
            /* 坚果云在父目录尚未创建时对文件 GET 返回 409，而不是 404 */
            return Promise.resolve({ ok: true, status: window.__davDirs[parentDir] || pathname === '/dav/' ? 404 : 409, body: '' });
          }
          if (opts.method === 'PUT') {
            if (!window.__davDirs[parentDir]) return Promise.resolve({ ok: true, status: 409, body: '' });
            window.__davStore[pathname] = opts.body;
            return Promise.resolve({ ok: true, status: 201, body: '' });
          }
          return Promise.resolve({ ok: false, error: 'unsupported method' });
        }
      };
    });
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    ok(await page.locator('#syncBtn').isVisible(), '桌面侧边栏有「云同步」按钮');

    /* 先在本地产生一条练习记录（同步后应被上传到云端） */
    await page.evaluate(() => { location.hash = '#/reading'; });
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('.practice-layout');
    await page.locator('[data-word]').first().click();
    await page.locator('[data-action="reading-submit"]').click();
    await page.waitForSelector('.result-banner');

    await page.locator('#syncBtn').click();
    await page.waitForSelector('#syncMask.show');
    ok((await page.locator('#syncUrl').inputValue()).includes('dav.jianguoyun.com/dav/'), '同步对话框默认填入坚果云 WebDAV 地址');
    ok((await page.locator('#syncPath').inputValue()) === 'CET6-Study/sync.json', '同步对话框默认云端路径为 CET6-Study/sync.json');
    const passHelp = await page.locator('#syncPassHelp').innerText();
    ok(passHelp.includes('下载并安装坚果云客户端') && passHelp.includes('设置') && passHelp.includes('第三方应用管理') && passHelp.includes('关联'), '应用密码下方补充客户端安装与第三方应用管理关联步骤');
    await page.fill('#syncUser', 'tester@example.com');
    await page.fill('#syncPass', 'wrong-pass');
    await page.locator('#syncTestBtn').click();
    await page.waitForTimeout(250);
    ok((await page.locator('#syncStatus').innerText()).includes('账号或应用密码不正确'), '错误的应用密码会被识别并提示');
    await page.fill('#syncPass', 'app-secret');
    await page.locator('#syncTestBtn').click();
    await page.waitForTimeout(250);
    ok((await page.locator('#syncStatus').innerText()).includes('连接成功') && (await page.locator('#syncStatus').innerText()).includes('首次同步时自动创建'), '云端目录尚未创建（HTTP 409）时测试连接仍判定成功，并提示首次同步会自动创建');
    ok(await page.evaluate(() => Object.keys(window.__davDirs).length === 0), '测试连接只读，不会提前在云端创建目录');
    await page.locator('#syncGo').click();
    await page.waitForFunction(() => document.getElementById('syncStatus').textContent.indexOf('上次同步') >= 0, null, { timeout: 8000 });
    const auth = await page.evaluate(() => window.__davAuth);
    ok(auth.user === 'tester@example.com' && auth.pass === 'app-secret', '同步请求携带坚果云账号与应用密码');
    const firstRemote = await page.evaluate(() => JSON.parse(window.__davStore['/dav/CET6-Study/sync.json']));
    ok(firstRemote.app === 'cet6-study' && firstRemote.schema === 1 && firstRemote.version === APP_PKG_VERSION, '云端写入带版本信息的同步文件');
    ok(firstRemote.state.attempts.length >= 1 && Object.keys(firstRemote.state.wrong).length >= 1, '本地练习记录与错题已上传到云端');
    const localAttemptId = firstRemote.state.attempts[0].id;

    /* 模拟另一台设备写入云端：合并后本地应出现远端记录，同时保留本地记录 */
    await page.evaluate((localId) => {
      const key = '/dav/CET6-Study/sync.json';
      const payload = JSON.parse(window.__davStore[key]);
      payload.state.attempts.push({ id: 'remote-attempt-1', type: 'listening', paperId: '2024-06-1', correct: 20, total: 25, ts: Date.now() + 1000 });
      payload.state.wrong['2024-06-1|listening|1'] = { paperId: '2024-06-1', module: 'listening', no: 1, my: 'A', answer: 'B', ts: Date.now() + 1000 };
      payload.state.selfEval['2024-06-1|translation'] = 'good';
      payload.state.vocab.push({ id: 'remote-vocab-1', word: 'serendipity', paperId: '2024-06-1', block: 'c:0', sentence: 'A moment of serendipity changed everything.', ts: Date.now() + 1000, mastered: false });
      payload.state.notes['2024-06-1|c:0'] = [{ id: 'remote-note-1', start: 1, end: 6, style: 'line', color: 'red', text: 'remote', ts: Date.now() + 1000 }];
      payload.state.jtPos['2024-06-1'] = 123.4;
      payload.state.jtPos['2019-06-1'] = 55.5;
      payload.state.exam.reports.push({ id: 'remote-report-1', paperId: '2024-06-1', score: 500, ts: Date.now() + 1000 });
      window.__davStore[key] = JSON.stringify(payload);
    }, localAttemptId);
    await page.locator('#syncGo').click();
    await page.waitForFunction(() => document.getElementById('syncStatus').textContent.indexOf('上次同步') >= 0, null, { timeout: 8000 });
    await page.waitForTimeout(250);
    const merged = await page.evaluate(() => JSON.parse(localStorage.getItem('cet6.full.v2')));
    ok(merged.attempts.some((a) => a.id === localAttemptId) && merged.attempts.some((a) => a.id === 'remote-attempt-1'), '同步后本地同时保留本地与另一台设备的练习记录');
    ok(merged.wrong['2024-06-1|listening|1'] && merged.selfEval['2024-06-1|translation'] === 'good', '错题与自评已合并');
    ok(merged.vocab.some((v) => v.word === 'serendipity') && (merged.notes['2024-06-1|c:0'] || []).some((n) => n.id === 'remote-note-1'), '生词本与划线标注已合并');
    ok(merged.jtPos['2024-06-1'] === 123.4 && merged.jtPos['2019-06-1'] === 55.5, '精听进度已合并');
    ok(merged.exam.reports.some((r) => r.id === 'remote-report-1'), '模考报告已合并');
    const mergedRemote = await page.evaluate(() => JSON.parse(window.__davStore['/dav/CET6-Study/sync.json']));
    ok(mergedRemote.state.attempts.some((a) => a.id === 'remote-attempt-1') && mergedRemote.state.attempts.some((a) => a.id === localAttemptId), '合并后的记录已写回云端，两端一致');

    /* 自动同步：本地再次保存后，防抖结束会自动上传 */
    await page.locator('#syncCancel').click();
    await page.waitForTimeout(150);
    if (await page.locator('[data-action="reading-new"]').count()) await page.locator('[data-action="reading-new"]').click();
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('.practice-layout');
    await page.locator('[data-word]').first().click();
    await page.locator('[data-action="reading-submit"]').click();
    await page.waitForSelector('.result-banner');
    await page.waitForTimeout(3600);
    const autoRemote = await page.evaluate(() => JSON.parse(window.__davStore['/dav/CET6-Study/sync.json']));
    ok(autoRemote.state.attempts.length > mergedRemote.state.attempts.length, '保存记录后无需手动点击，自动同步会上传新记录');
    await ctx.close();
  }

  /* ---------------- Electron 桌面应用（源码运行） ---------------- */
  section('Electron 桌面应用');
  {
    const electronPath = (await import('electron')).default;
    const pkgVersion = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8')).version;
    const electronProfile = fs.mkdtempSync(path.join(os.tmpdir(), 'cet6-electron-test-'));
    const electronApp = await electron.launch({
      executablePath: electronPath,
      args: [ROOT, '--user-data-dir=' + electronProfile],
      env: { ...process.env, ELECTRON_DISABLE_SECURITY_WARNINGS: 'true' }
    });
    const win = await electronApp.firstWindow();
    await win.waitForSelector('#view .page', { timeout: 20000 });
    ok((await win.title()).includes('六级真题通') || (await win.title()).includes('CET-6'), 'Electron 窗口标题正确');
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
    fs.rmSync(electronProfile, { recursive: true, force: true });

    /* 应用内更新：本地 HTTP 测试源 + dry-run，完整走通检查、下载、进度、SHA-256 校验，不启动安装器 */
    const updateBuf = crypto.randomBytes(1024 * 1024);
    const updateSha = crypto.createHash('sha256').update(updateBuf).digest('hex');
    let baseHttp = '';
    let rangeHits = 0;
    const serveUpdateBuf = (req, res) => {
      const range = req.headers.range;
      if (range) {
        const m = /^bytes=(\d+)-(\d*)$/.exec(range);
        if (!m) { res.writeHead(416); res.end(); return; }
        const start = Number(m[1]);
        const end = m[2] ? Math.min(Number(m[2]), updateBuf.length - 1) : updateBuf.length - 1;
        if (start > end || start >= updateBuf.length) { res.writeHead(416); res.end(); return; }
        rangeHits++;
        res.writeHead(206, {
          'Content-Type': 'application/octet-stream',
          'Content-Length': end - start + 1,
          'Content-Range': 'bytes ' + start + '-' + end + '/' + updateBuf.length
        });
        res.end(updateBuf.subarray(start, end + 1));
        return;
      }
      res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'Content-Length': updateBuf.length });
      res.end(updateBuf);
    };
    const updateServer = http.createServer((req, res) => {
      if (req.url === '/update.json' || req.url === '/bad.json') {
        const manifest = {
          version: '9.9.9',
          publishedAt: '2026-12-30',
          notes: ['测试更新说明'],
          assets: {
            'windows-x64': {
              name: 'test-update.exe',
              url: baseHttp + '/update.bin',
              mirrors: [baseHttp + '/mirror.bin'],
              sha256: req.url === '/bad.json' ? '0'.repeat(64) : updateSha,
              size: updateBuf.length
            }
          }
        };
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(manifest));
      } else if (req.url === '/update.bin' || req.url === '/mirror.bin') {
        serveUpdateBuf(req, res);
      } else {
        res.writeHead(404);
        res.end('not found');
      }
    });
    await new Promise((resolve) => updateServer.listen(0, '127.0.0.1', resolve));
    baseHttp = 'http://127.0.0.1:' + updateServer.address().port;
    const launchUpdateTest = async (manifestPath) => {
      const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'cet6-update-test-'));
      const app = await electron.launch({
        executablePath: electronPath,
        args: [ROOT, '--user-data-dir=' + profile],
        env: {
          ...process.env,
          ELECTRON_DISABLE_SECURITY_WARNINGS: 'true',
          CET6_UPDATE_URL: baseHttp + manifestPath,
          CET6_UPDATE_DRY_RUN: '1'
        }
      });
      const w = await app.firstWindow();
      await w.waitForSelector('#view .page', { timeout: 20000 });
      return { app, w, profile };
    };
    const t1 = await launchUpdateTest('/update.json');
    try {
      ok(await t1.w.evaluate(() => !!(window.CET6_UPDATE && window.CET6_UPDATE.check && window.CET6_UPDATE.downloadAndInstall && window.CET6_UPDATE.installReady)), 'Electron preload 暴露受控更新与暂存安装 API，页面拿不到 Node');
      const checked = await t1.w.evaluate(() => window.CET6_UPDATE.check());
      ok(checked && checked.ok && checked.available && checked.latest === '9.9.9' && checked.current === pkgVersion, 'Electron 主进程读取更新清单并判断有新版本');
      ok(Array.isArray(checked.notes) && checked.notes[0] === '测试更新说明', 'Electron 更新清单返回更新说明');
      await t1.w.evaluate(() => { window.__updEvents = []; window.CET6_UPDATE.onProgress((p) => window.__updEvents.push(p)); });
      const installed = await t1.w.evaluate(() => window.CET6_UPDATE.downloadAndInstall({ deferInstall: true }));
      ok(installed && installed.ok && installed.dryRun && installed.bytes === updateBuf.length, 'Electron 下载更新包并完成 SHA-256 校验（dry-run 不启动安装器）');
      const readyInstall = await t1.w.evaluate(() => window.CET6_UPDATE.installReady());
      ok(readyInstall && readyInstall.ok && readyInstall.dryRun, 'Electron 已下载更新包可延后调用暂存安装 API（dry-run）');
      const evs = await t1.w.evaluate(() => window.__updEvents);
      ok(evs.length > 0 && evs[evs.length - 1].percent === 100, 'Electron 下载过程上报了进度事件');
      ok(evs.some((e) => e.threads > 1), 'Electron 多连接分块下载会上报并发连接数');
      ok(rangeHits > 1, 'Electron 使用 HTTP Range 分块下载更新包');
    } finally {
      await t1.app.close();
      fs.rmSync(t1.profile, { recursive: true, force: true });
    }
    const t2 = await launchUpdateTest('/bad.json');
    try {
      const checked2 = await t2.w.evaluate(() => window.CET6_UPDATE.check());
      ok(checked2 && checked2.ok && checked2.available, '哈希错误的清单仍能检测到新版本');
      const badResult = await t2.w.evaluate(() => window.CET6_UPDATE.downloadAndInstall());
      ok(badResult && !badResult.ok && /校验失败/.test(badResult.error || ''), 'SHA-256 不一致时拒绝安装并返回错误');
    } finally {
      await t2.app.close();
      fs.rmSync(t2.profile, { recursive: true, force: true });
    }
    await new Promise((resolve) => updateServer.close(resolve));

    /* Electron 主进程真实 WebDAV 请求（本地模拟坚果云） */
    const davStore = {};
    const davServer = http.createServer((req, res) => {
      if (!req.url.startsWith('/dav/')) { res.writeHead(404); res.end(); return; }
      const expected = 'Basic ' + Buffer.from('tester@example.com:app-secret').toString('base64');
      if (req.headers.authorization !== expected) { res.writeHead(401); res.end('unauthorized'); return; }
      if (req.method === 'MKCOL') { res.writeHead(201); res.end(); return; }
      if (req.method === 'GET') {
        const val = davStore[req.url];
        if (val === undefined) { res.writeHead(404); res.end(); } else { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(val); }
        return;
      }
      if (req.method === 'PUT') {
        const chunks = [];
        req.on('data', (c) => chunks.push(c));
        req.on('end', () => {
          davStore[req.url] = Buffer.concat(chunks).toString('utf8');
          res.writeHead(201);
          res.end();
        });
        return;
      }
      res.writeHead(405);
      res.end();
    });
    await new Promise((resolve) => davServer.listen(0, '127.0.0.1', resolve));
    const davBase = 'http://127.0.0.1:' + davServer.address().port + '/dav/';
    const davProfile = fs.mkdtempSync(path.join(os.tmpdir(), 'cet6-dav-test-'));
    const davApp = await electron.launch({
      executablePath: electronPath,
      args: [ROOT, '--user-data-dir=' + davProfile],
      env: { ...process.env, ELECTRON_DISABLE_SECURITY_WARNINGS: 'true' }
    });
    try {
      const w = await davApp.firstWindow();
      await w.waitForSelector('#view .page', { timeout: 20000 });
      ok(await w.evaluate(() => !!(window.CET6_SYNC && typeof window.CET6_SYNC.request === 'function')), 'Electron preload 暴露云同步 WebDAV API');
      const putRes = await w.evaluate((base) => window.CET6_SYNC.request({ method: 'PUT', url: base + 'CET6-Test/sync.json', username: 'tester@example.com', password: 'app-secret', body: JSON.stringify({ hello: 'world' }) }), davBase);
      ok(putRes.ok && putRes.status === 201, 'Electron 主进程通过 WebDAV 上传同步文件');
      const getRes = await w.evaluate((base) => window.CET6_SYNC.request({ method: 'GET', url: base + 'CET6-Test/sync.json', username: 'tester@example.com', password: 'app-secret', body: '' }), davBase);
      ok(getRes.ok && getRes.status === 200 && JSON.parse(getRes.body).hello === 'world', 'Electron 主进程通过 WebDAV 读取同步文件');
      const badAuth = await w.evaluate((base) => window.CET6_SYNC.request({ method: 'GET', url: base + 'CET6-Test/sync.json', username: 'tester@example.com', password: 'wrong', body: '' }), davBase);
      ok(badAuth.ok && badAuth.status === 401, 'WebDAV 错误密码返回 401');
      const badUrl = await w.evaluate(() => window.CET6_SYNC.request({ method: 'GET', url: 'http://example.com/x', username: 'a', password: 'b', body: '' }));
      ok(badUrl.ok === false && /https/.test(badUrl.error || ''), '非本机的 http WebDAV 地址会被拒绝');
      await w.locator('#syncBtn').click();
      await w.waitForSelector('#syncMask.show');
      await w.fill('#syncUrl', davBase);
      await w.fill('#syncUser', 'tester@example.com');
      await w.fill('#syncPass', 'app-secret');
      await w.fill('#syncPath', 'CET6-Desktop/sync.json');
      await w.locator('#syncTestBtn').click();
      await w.waitForFunction(() => document.getElementById('syncStatus').textContent.indexOf('连接成功') >= 0, null, { timeout: 8000 });
      await w.locator('#syncGo').click();
      await w.waitForFunction(() => document.getElementById('syncStatus').textContent.indexOf('上次同步') >= 0, null, { timeout: 8000 });
      const stored = davStore['/dav/CET6-Desktop/sync.json'];
      ok(!!stored && JSON.parse(stored).app === 'cet6-study' && Array.isArray(JSON.parse(stored).state.attempts), 'Electron 界面配置 WebDAV 后可完成测试连接与立即同步');
    } finally {
      await davApp.close();
      fs.rmSync(davProfile, { recursive: true, force: true });
      await new Promise((resolve) => davServer.close(resolve));
    }
  }
  /* ---------------- 划词释义与生词本「释义」 ---------------- */
  section('划词释义 / 生词本「释义」');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/reading', { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    await page.locator('[data-subtype="cloze"]').click();
    await page.waitForSelector('[data-paper]');
    await enterFirstCard(page);
    await page.waitForSelector('.practice-layout');
    const picked = await page.evaluate(() => {
      const block = document.querySelector('.passage-card [data-block="z"]');
      const D = window.CET6_DICT || { w: {}, f: {} };
      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const cur = walker.currentNode;
        const parent = cur.parentElement;
        if (parent && parent.closest && parent.closest('.anno, [data-blank]')) continue;
        const re = /[A-Za-z]{5,}/g;
        let m;
        while ((m = re.exec(cur.nodeValue || ''))) {
          const lw = m[0].toLowerCase();
          if (!D.w[lw] || !D.w[lw][0] || D.f[lw]) continue;
          const range = document.createRange();
          range.setStart(cur, m.index);
          range.setEnd(cur, m.index + m[0].length);
          const sel = window.getSelection();
          sel.removeAllRanges();
          sel.addRange(range);
          parent.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
          return m[0];
        }
      }
      return '';
    });
    ok(!!picked, '在原文中选中可查词典的单词：' + picked);
    await page.waitForSelector('#selBar.show', { timeout: 3000 });
    ok(await page.locator('#selBar [data-note="tr"]').isVisible(), '选中单词后悬浮条出现「释义」按钮');
    await page.locator('#selBar [data-note="tr"]').click();
    await page.waitForSelector('#wordPop.show');
    const pop = await page.evaluate(() => {
      const el = document.getElementById('wordPop');
      return {
        word: (el.querySelector('.def-word') || {}).textContent || '',
        ph: (el.querySelector('.def-ph') || {}).textContent || '',
        senses: el.querySelectorAll('.def-senses li').length,
        speak: !!el.querySelector('[data-speak]'),
        add: !!el.querySelector('[data-pop-add]')
      };
    });
    ok(pop.word === picked.toLowerCase() && pop.ph.length > 2, '释义弹层显示单词与音标');
    ok(pop.senses > 0, '释义弹层显示词性释义');
    ok(pop.speak && pop.add, '释义弹层带发音按钮与「加入生词本」');
    await page.locator('#wordPop [data-speak]').click();
    await page.waitForTimeout(400);
    ok(wordAudioRequests.some((u) => u.indexOf('dictvoice') >= 0 && u.indexOf('audio=' + encodeURIComponent(picked.toLowerCase())) >= 0), '点击发音按钮优先请求在线真人发音（有道 dictvoice）');
    await page.locator('#wordPop [data-pop-add]').click();
    await page.waitForFunction(() => !document.getElementById('wordPop').classList.contains('show'));
    ok(true, '加入生词本后释义弹层收起');
    await gotoRoute(page, 'vocab');
    ok(await page.locator('.vocab-item').count() === 1, '生词本出现刚加入的单词');
    ok(!(await page.locator('.vocab-def').isVisible()) && await page.locator('.vocab-def .def-senses').count() === 0, '生词本默认不展开释义');
    const header = await page.evaluate(() => {
      const item = document.querySelector('.vocab-item');
      return {
        ph: (item.querySelector('.vocab-ph') || {}).textContent || '',
        speak: !!item.querySelector('.vocab-term [data-speak]'),
        dupHead: !!item.querySelector('.vocab-def .def-word')
      };
    });
    ok(header.ph.length > 2 && header.speak && !header.dupHead, '音标与发音按钮直接跟在单词后，无需展开释义');
    await page.locator('[data-vocab-def]').click();
    await page.waitForSelector('.vocab-def .def-senses');
    const expanded = await page.evaluate(() => {
      const item = document.querySelector('.vocab-item');
      return {
        senses: item.querySelectorAll('.vocab-def .def-senses li').length,
        dupHead: !!item.querySelector('.vocab-def .def-head'),
        btn: (item.querySelector('[data-vocab-def]') || {}).textContent || ''
      };
    });
    ok(expanded.senses > 0 && !expanded.dupHead, '点击「释义」只展开词性释义，不重复显示音标');
    ok(expanded.btn.indexOf('收起') >= 0, '展开后按钮变为「收起释义」');
    await page.locator('[data-vocab-def]').click();
    await page.waitForTimeout(120);
    ok(!(await page.locator('.vocab-def').isVisible()), '再次点击收起释义');

    /* 分类视图与 TXT 导出 */
    ok(await page.locator('[data-vgroup]').count() === 3, '生词本提供全部 / 按套题 / 按题型三种视图');
    await page.locator('[data-vgroup="topic"]').click();
    await page.waitForSelector('.vocab-group');
    ok((await page.locator('.vocab-group-head h3').first().innerText()).includes('选词填空'), '按题型分类显示「选词填空」分组');
    ok(await page.locator('.vocab-item').count() === 0 && await page.locator('[data-vgroup-all]').isVisible(), '分类视图默认收纳分组并显示「全部展开」');
    await page.locator('.vocab-group-head').first().click();
    await page.waitForSelector('.vocab-group .vocab-item');
    ok(await page.locator('.vocab-group .vocab-item').count() === 1, '点击分组标题展开该组生词');
    await page.locator('.vocab-group-head').first().click();
    await page.waitForFunction(() => !document.querySelector('.vocab-item'));
    ok(true, '再次点击分组标题收起该组');
    await page.locator('[data-vgroup="paper"]').click();
    await page.waitForSelector('.vocab-group');
    const groupTitle = await page.locator('.vocab-group-head h3').first().innerText();
    ok(groupTitle.length > 3 && /年/.test(groupTitle), '按套题分类显示套卷标题：' + groupTitle);
    ok(await page.locator('.vocab-item').count() === 0, '按套题分类同样默认收纳');
    const [download] = await Promise.all([
      page.waitForEvent('download'),
      page.locator('[data-vocab-export]').click()
    ]);
    const dlPath = await download.path();
    const dlText = fs.readFileSync(dlPath, 'utf8');
    ok(/^CET6-生词本-.*\.txt$/.test(download.suggestedFilename()), '导出 TXT 下载文件名正确：' + download.suggestedFilename());
    ok(dlText.indexOf('六级真题通 · 生词本') >= 0 && dlText.indexOf(picked.toLowerCase()) >= 0 && dlText.indexOf('释义：') >= 0, '导出的 TXT 含标题、单词与释义');
    ok(dlText.indexOf('====================') >= 0 && dlText.indexOf('来源：') >= 0, '按当前分类导出带分组标题与来源');
    await ctx.close();
  }

  /* ---------------- 听力精听：单句循环切换与循环间隔 ---------------- */
  section('听力精听：单句循环切换与间隔');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/jingting', { waitUntil: 'load' });
    await page.waitForSelector('[data-jtset]');
    await page.locator('[data-jtset]').first().click();
    await page.waitForSelector('#enterMask.show');
    await page.locator('#enterMask [data-enter="ok"]').click();
    await page.waitForSelector('.jt-layout');
    await page.waitForTimeout(900);
    const jt = await page.evaluate(() => {
      const a = document.querySelector('#jtAudio');
      const s = window.CET6_JINGTING.find((x) => a.src.endsWith(x.audio));
      const segs = s.segments;
      let ov = -1;
      for (let i = 0; i < segs.length - 2; i++) {
        if (segs[i].e > segs[i + 1].s + 0.1 && segs[i + 1].e - segs[i + 1].s >= 0.6 && segs[i + 1].e - segs[i + 1].s <= 2.5) { ov = i; break; }
      }
      return { ov, segs: segs.map((x) => ({ s: x.s, e: x.e })), n: segs.length };
    });
    ok(jt.ov >= 0, '找到与上一句时间重叠的句子用于回归');
    const bi = jt.ov + 1;
    await page.locator('[data-jt="loop"]').click();
    await page.evaluate(() => {
      const a = document.querySelector('#jtAudio');
      window.__lp = [];
      ['pause', 'play'].forEach((n) => a.addEventListener(n, () => window.__lp.push({ n, ms: performance.now() })));
    });
    await page.locator(`.jt-sent[data-seg="${bi}"]`).click();
    await page.waitForTimeout(2600);
    const st = await page.evaluate(() => {
      const a = document.querySelector('#jtAudio');
      return { t: a.currentTime, active: (document.querySelector('.jt-sent.active') || {}).dataset?.seg, paused: a.paused };
    });
    ok(st.active === String(bi), '单句循环时点击与上一句重叠的句子：循环目标切到被点击的句子（第 ' + (bi + 1) + ' 句）');
    ok(st.t >= jt.segs[bi].s - 0.4 && st.t <= jt.segs[bi].e + 0.4, '循环始终在被点击句子的时间范围内反复播放');
    const gaps = await page.evaluate(() => {
      const ev = window.__lp; const res = [];
      for (let i = 0; i < ev.length; i++) {
        if (ev[i].n !== 'pause') continue;
        const pl = ev.slice(i + 1).find((x) => x.n === 'play');
        if (pl) res.push(Math.round(pl.ms - ev[i].ms));
      }
      return res;
    });
    ok(gaps.length >= 1 && gaps.every((g) => g >= 400 && g <= 700), '单句循环每遍之间有约 0.5 秒短暂停顿：' + gaps.join(' / ') + ' ms');
    const di = Math.min(jt.n - 1, bi + 25);
    await page.locator(`.jt-sent[data-seg="${di}"]`).click();
    await page.waitForTimeout(1000);
    const st2 = await page.evaluate(() => {
      const a = document.querySelector('#jtAudio');
      return { t: a.currentTime, active: (document.querySelector('.jt-sent.active') || {}).dataset?.seg, paused: a.paused };
    });
    ok(st2.active === String(di) && st2.t >= jt.segs[di].s - 0.5 && st2.t <= jt.segs[di].e + 0.5 && !st2.paused, '循环中点击另一句：立即切换到新句继续单句循环');
    await ctx.close();
  }

  /* ---------------- 听力精听：遮罩原文与中文对照 ---------------- */
  section('听力精听：遮罩原文与中文对照');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/jingting', { waitUntil: 'load' });
    await page.waitForSelector('[data-jtset]');
    await page.locator('[data-jtset]').first().click();
    await page.waitForSelector('#enterMask.show');
    await page.locator('#enterMask [data-enter="ok"]').click();
    await page.waitForSelector('.jt-layout');
    await page.waitForTimeout(500);
    const rowStyle = (idx) => page.evaluate((i) => {
      const row = document.querySelector(`.jt-sent[data-seg="${i}"]`);
      if (!row) return null;
      const en = row.querySelector('.jt-en'), zh = row.querySelector('.jt-zh');
      return { revealed: row.classList.contains('revealed'), blur: getComputedStyle(en).filter, zhDisplay: getComputedStyle(zh).display };
    }, idx);
    const idxA = 11, idxB = 12;
    await page.locator('[data-jt="mask"]').click();
    await page.waitForTimeout(150);
    let a = await rowStyle(idxA);
    ok(a.blur.indexOf('blur') >= 0, '遮罩原文：未揭开的句子英文模糊');
    ok(a.zhDisplay !== 'none', '遮罩原文不再隐藏中文对照');
    await page.locator(`.jt-sent[data-seg="${idxB}"]`).click();
    await page.waitForTimeout(300);
    let b = await rowStyle(idxB);
    ok(!b.revealed && b.blur.indexOf('blur') >= 0, '遮罩下点击句子只回听：该句保持遮罩');
    ok(await page.locator('.jt-sent.active').getAttribute('data-seg') === String(idxB), '点击遮罩句子仍正常切到该句播放');
    ok(await page.locator(`.jt-sent[data-seg="${idxB}"] .jt-reveal`).isVisible(), '遮罩模式下每句显示「看原文」按钮');
    await page.locator(`.jt-reveal[data-jt-reveal="${idxB}"]`).click();
    await page.waitForTimeout(150);
    b = await rowStyle(idxB);
    ok(b.revealed && b.blur === 'none', '点「看原文」按钮单独揭开该句');
    ok((await page.locator(`.jt-sent[data-seg="${idxB}"] .jt-reveal`).innerText()).indexOf('遮原文') >= 0, '揭开后按钮变为「遮原文」');
    ok(b.zhDisplay !== 'none', '揭开的句子保留中文释义');
    await page.locator('[data-jt="zh"]').click();
    await page.waitForTimeout(150);
    b = await rowStyle(idxB); a = await rowStyle(idxA);
    ok(b.zhDisplay === 'none' && a.zhDisplay === 'none', '遮罩模式下关闭中文对照：中文全部隐藏（含已揭开句子）');
    await page.locator('[data-jt="zh"]').click();
    await page.waitForTimeout(150);
    b = await rowStyle(idxB);
    ok(b.zhDisplay !== 'none', '重新打开中文对照：中文恢复显示');
    await page.locator(`.jt-reveal[data-jt-reveal="${idxB}"]`).click();
    await page.waitForTimeout(150);
    b = await rowStyle(idxB);
    ok(!b.revealed && b.blur.indexOf('blur') >= 0, '再点「遮原文」按钮可重新遮住该句');
    await page.locator(`.jt-reveal[data-jt-reveal="${idxB}"]`).click();
    await page.waitForTimeout(150);
    await page.locator('[data-jt="mask"]').click();
    await page.waitForTimeout(150);
    await page.locator('[data-jt="mask"]').click();
    await page.waitForTimeout(150);
    b = await rowStyle(idxB);
    ok(!b.revealed && b.blur.indexOf('blur') >= 0, '关闭再打开遮罩原文：之前揭开的句子重新被遮住');
    await ctx.close();
  }

  /* ---------------- 手机端：底部标注条 / 精听吸顶控制栏 / 单词发音 ---------------- */
  section('手机端：精听控制栏、快捷键提醒与单词发音');
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
    const page = await newPage(ctx);
    await page.goto(baseUrl + '#/reading', { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    await page.locator('[data-subtype="cloze"]').click();
    await enterFirstCard(page);
    await page.waitForSelector('.practice-layout');
    const picked = await page.evaluate(() => {
      const block = document.querySelector('.passage-card [data-block="z"]');
      const D = window.CET6_DICT || { w: {}, f: {} };
      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const cur = walker.currentNode;
        const parent = cur.parentElement;
        if (parent && parent.closest && parent.closest('.anno, [data-blank]')) continue;
        const re = /[A-Za-z]{5,}/g;
        let m;
        while ((m = re.exec(cur.nodeValue || ''))) {
          const lw = m[0].toLowerCase();
          if (!D.w[lw] || !D.w[lw][0] || D.f[lw]) continue;
          const range = document.createRange();
          range.setStart(cur, m.index);
          range.setEnd(cur, m.index + m[0].length);
          const sel = window.getSelection();
          sel.removeAllRanges();
          sel.addRange(range);
          parent.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
          return m[0];
        }
      }
      return '';
    });
    await page.waitForSelector('#selBar.show', { timeout: 3000 });
    ok(await page.locator('#selBar [data-note="tr"]').isVisible(), '手机端选词后出现「释义」按钮');
    await page.locator('#selBar [data-note="tr"]').click();
    await page.waitForSelector('#wordPop.show');
    const speakBtn = page.locator('#wordPop [data-speak]');
    ok(await speakBtn.isVisible(), '手机端没有系统 TTS 也显示单词发音按钮');
    const before = wordAudioRequests.length;
    await speakBtn.click();
    await page.waitForTimeout(500);
    ok(wordAudioRequests.length > before && wordAudioRequests[wordAudioRequests.length - 1].indexOf('audio=' + encodeURIComponent(picked.toLowerCase())) >= 0,
      '手机端点击发音播放网络真人发音：' + picked);
    await ctx.close();
  }

  /* ---------------- 主动推送更新（启动自动检查 + 多源兜底） ---------------- */
  section('自动检查更新：启动后主动推送、稍后不重复弹窗');
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await newPage(ctx);
    await page.addInitScript(() => {
      window.__autoChecks = 0;
      window.CET6_UPDATE = {
        check: () => {
          window.__autoChecks++;
          return Promise.resolve({ ok: true, current: '2.0.0', latest: '9.9.9', available: true, notes: ['自动推送更新说明'], size: 10485760 });
        },
        downloadAndInstall: () => Promise.resolve({ ok: true, downloaded: true, installReady: true }),
        installReady: () => Promise.resolve({ ok: true, installing: true }),
        onProgress: () => () => {}
      };
    });
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    ok(await page.evaluate(() => window.__autoChecks) === 0, '刚打开页面时不会立刻弹出更新打扰用户');
    await page.waitForSelector('#updateMask.show', { timeout: 6000 });
    ok((await page.locator('#updateTitle').innerText()).includes('v9.9.9'), '启动约 2.5 秒后自动检查并主动弹出新版本');
    ok((await page.locator('#updateNotes').innerText()).includes('自动推送更新说明'), '自动弹出的确认框展示更新说明');
    await page.locator('#updateCancel').click();
    await page.waitForTimeout(200);
    ok(!(await page.locator('#updateMask').evaluate((el) => el.classList.contains('show'))), '点「稍后」关闭自动弹窗');
    ok((await page.locator('#updateBtn').innerText()).includes('新版本'), '关闭后侧栏入口继续提示有新版本：' + (await page.locator('#updateBtn').innerText()));
    const prefs = await page.evaluate(() => JSON.parse(localStorage.getItem('cet6.update.v1') || '{}'));
    ok(prefs.dismissedVersion === '9.9.9' && !!prefs.lastCheck, '记住已稍后的版本与检查时间，避免反复弹窗');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await newPage(ctx);
    await page.addInitScript(() => {
      window.CET6_UPDATE = { check: () => Promise.resolve({ ok: false, error: '无法连接更新服务器' }), onProgress: () => () => {} };
    });
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    await page.waitForTimeout(3200);
    const toastText = await page.locator('#toast').innerText().catch(() => '');
    ok(toastText.indexOf('检查更新失败') < 0, '后台自动检查失败保持安静，不弹错误提示打扰用户');
    await page.locator('#updateBtn').click();
    await page.waitForTimeout(300);
    ok((await page.locator('#toast').innerText()).includes('检查更新失败') && (await page.locator('#toast').innerText()).includes('无法连接更新服务器'), '手动检查失败时明确提示具体原因');
    await ctx.close();
  }
  {
    /* 网页/PWA：同源 update.json 不可用时自动回退国内镜像，新版本照样主动弹窗 */
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, serviceWorkers: 'block' });
    const page = await newPage(ctx);
    await page.route(/update\.json/, (route) => {
      const url = route.request().url();
      /* 同源清单返回不可解析内容（模拟被劫持 / 损坏），应触发镜像回退且不产生控制台报错 */
      if (url.indexOf('127.0.0.1') >= 0) return route.fulfill({ status: 200, contentType: 'text/plain', body: 'not-json' });
      return route.fulfill({
        status: 200, contentType: 'application/json',
        headers: { 'access-control-allow-origin': '*' },
        body: JSON.stringify({ version: '9.9.9', notes: ['镜像清单'] })
      });
    });
    await page.goto(baseUrl, { waitUntil: 'load' });
    await page.waitForSelector('#view .page');
    await page.waitForSelector('#updateMask.show', { timeout: 9000 });
    ok((await page.locator('#updateTitle').innerText()).includes('v9.9.9'), '同源清单不可用时自动回退国内镜像并发现新版本');
    ok((await page.locator('#updateNotes').innerText()).includes('镜像清单'), '镜像清单的更新说明正常展示');
    await ctx.close();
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
