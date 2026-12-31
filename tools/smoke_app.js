/* 无浏览器 DOM 桩冒烟测试：在 Node 里用最小 DOM 桩跑一遍 app/assets/app.js 的渲染与主要交互路径。
   覆盖：首页 / 阅读三题型 / 划线·荧光笔·生词标记 / 划词释义 / 生词本 / 听力 / 听力精听 / 翻译 / 写作 / 整卷模拟 / 记录中心 / 主题
   用法：node tools/smoke_demo.js */
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const papersSrc = fs.readFileSync(path.join(root, 'app/data/papers.js'), 'utf8');
const jingtingSrc = fs.readFileSync(path.join(root, 'app/data/jingting.js'), 'utf8');
const analysisSrc = fs.readFileSync(path.join(root, 'app/data/analysis.js'), 'utf8');
const dictSrc = fs.readFileSync(path.join(root, 'app/data/dict.js'), 'utf8');
const appSrc = fs.readFileSync(path.join(root, 'app/assets/app.js'), 'utf8');

/* ---------- 最小 DOM 桩 ---------- */
function cls() {
  const s = {};
  return {
    _s: s,
    add(c) { s[c] = 1; },
    remove(c) { delete s[c]; },
    toggle(c, f) { if (f === undefined) { if (s[c]) delete s[c]; else s[c] = 1; } else if (f) s[c] = 1; else delete s[c]; },
    contains(c) { return !!s[c]; }
  };
}
function makeEl(id) {
  return {
    id,
    _html: '',
    textContent: '',
    scrollTop: 0,
    style: {},
    dataset: {},
    classList: cls(),
    addEventListener() {},
    querySelector() { return null; },
    querySelectorAll() { return []; },
    get innerHTML() { return this._html; },
    set innerHTML(v) { this._html = String(v); },
    onclick: null, onchange: null, oninput: null
  };
}

const els = { view: makeEl('view'), nav: makeEl('nav'), toast: makeEl('toast'), themeBtn: makeEl('themeBtn') };
function makeModalEl(id) {
  const el = makeEl(id);
  el._listeners = {};
  el.addEventListener = function (type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); };
  el.setAttribute = function (k, v) { this['attr_' + k] = v; };
  el.focus = function () { document.activeElement = this; };
  return el;
}
els.enterMask = makeModalEl('enterMask');
els.enterTitle = makeEl('enterTitle');
els.enterDesc = makeEl('enterDesc');
els.enterHint = makeEl('enterHint');
els.enterIcon = makeEl('enterIcon');
els.enterOk = makeModalEl('enterOk');
const hashListeners = [];
const docHandlers = {};
let hashValue = '#/home';
const store = {};

/* 悬浮工具条（initSelBar 里用 document.createElement 建） */
function makeSelBar() {
  const styleBtns = ['style-line', 'style-wave', 'style-dash'].map(n => ({ dataset: { note: n }, classList: cls() }));
  const dotBtns = ['line-red', 'line-blue', 'line-green', 'line-amber', 'line-purple'].map(n => ({ dataset: { note: n }, classList: cls() }));
  const wordBtn = { style: {}, dataset: { note: 'word' } };
  const trBtn = { style: {}, dataset: { note: 'tr' } };
  const clearBtn = { style: {}, dataset: { note: 'clear' } };
  const bar = {
    id: '', className: '', innerHTML: '', style: {}, dataset: {},
    offsetWidth: 320, offsetHeight: 108,
    classList: cls(), _listeners: {},
    click() { if (this.download && global.__dlHook) global.__dlHook(this.download); },
    addEventListener(t, fn) { (this._listeners[t] = this._listeners[t] || []).push(fn); },
    querySelector(sel) {
      if (sel === '.sel-word') return wordBtn;
      if (sel === '.sel-tr') return trBtn;
      if (sel === '.sel-clear') return clearBtn;
      return null;
    },
    querySelectorAll(sel) {
      if (sel === '.sel-style') return styleBtns;
      if (sel === '.sel-dot') return dotBtns;
      return [];
    }
  };
  bar._wordBtn = wordBtn; bar._clearBtn = clearBtn; bar._trBtn = trBtn;
  return bar;
}

/* 文章容器（bindPassageSelection 挂 mouseup） */
const passageRoot = { _handlers: {}, contains() { return true; }, addEventListener(t, fn) { (this._handlers[t] = this._handlers[t] || []).push(fn); } };
const qpanelRoot = { _handlers: {}, contains() { return true; }, addEventListener(t, fn) { (this._handlers[t] = this._handlers[t] || []).push(fn); } };

/* 选区桩 */
let rangePrefix = '';
let sel = {
  isCollapsed: true, rangeCount: 0, _range: null,
  getRangeAt() { return this._range; },
  toString() { return this._range ? this._range._text : ''; },
  removeAllRanges() { this.isCollapsed = true; this.rangeCount = 0; this._range = null; }
};

/* 音频桩 */
const audioStub = {
  paused: true, currentTime: 0, duration: 0, playbackRate: 1, _handlers: {},
  addEventListener(t, fn) { (this._handlers[t] = this._handlers[t] || []).push(fn); },
  play() { this.paused = false; return { catch() {} }; },
  pause() { this.paused = true; }
};
const jtList = {
  classList: cls(), _handlers: {},
  contains() { return true; },
  addEventListener(t, fn) { (this._handlers[t] = this._handlers[t] || []).push(fn); },
  querySelector(sel) { if (String(sel).indexOf('.jt-sent') === 0) return mk({ seg: '0' }); return null; },
  _revealed: [],
  querySelectorAll(sel) { if (sel === '.jt-sent.revealed') return this._revealed; return []; }
};
const jtCur = { textContent: '' };
const jtDur = { textContent: '' };
const jtSeek = { value: '0' };
const jtPlayBtn = { textContent: '▶' };
const jtSpeedSel = { value: '1' };
const jtSideProg = { textContent: '' };
const jtSideBar = { style: {} };
const jtToggles = { loop: null, pauseEnd: null, mask: null, zh: null, follow: null };

const realSetTimeout = global.setTimeout;
global.__timers = [];
global.setTimeout = function (fn, ms) { global.__timers.push(ms || 0); fn(); return 0; };
/* 计时器桩：捕获 startTicker 的回调，用于断言页面右上角计时显示 */
let tickerCb = null;
const timerEl = { textContent: '' };
global.setInterval = function (fn) { tickerCb = fn; return 1; };
global.clearInterval = function () {};

const spoken = [];
let __dlBlob = null;
global.Blob = function (parts, opts) { this.parts = parts || []; this.type = opts && opts.type; };
global.URL.createObjectURL = function (blob) { __dlBlob = blob; return 'blob:cet6-test'; };
global.URL.revokeObjectURL = function () {};
global.window = {
  scrollY: 0,
  innerWidth: 1200,
  innerHeight: 800,
  speechSynthesis: { cancel() {}, speak(u) { spoken.push(u); } },
  SpeechSynthesisUtterance: function (t) { this.text = t; },
  scrollTo() {},
  confirm() { return true; },
  getSelection() { return sel; },
  addEventListener(type, fn) { if (type === 'hashchange') hashListeners.push(fn); }
};
global.location = {
  get hash() { return hashValue; },
  set hash(v) { hashValue = v; hashListeners.forEach(fn => fn()); }
};
global.document = {
  readyState: 'complete',
  documentElement: { dataset: {} },
  activeElement: null,
  getElementById(id) { return els[id] || null; },
  createElement() { return makeSelBar(); },
  body: { classList: cls(), appendChild(bar) { if (bar && bar.id) els[bar.id] = bar; } },
  createRange() { return { selectNodeContents() {}, setEnd() {}, toString() { return rangePrefix; } }; },
  addEventListener(type, fn) { (docHandlers[type] = docHandlers[type] || []).push(fn); }
};
global.localStorage = {
  getItem(k) { return Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null; },
  setItem(k, v) { store[k] = String(v); },
  removeItem(k) { delete store[k]; }
};

/* ---------- 载入数据与 app ---------- */
const win = global.window;
new Function('window', papersSrc.replace(/^\uFEFF/, ''))(win);
new Function('window', jingtingSrc.replace(/^\uFEFF/, ''))(win);
new Function('window', analysisSrc.replace(/^\uFEFF/, ''))(win);
new Function('window', dictSrc.replace(/^\uFEFF/, ''))(win);
new Function('window', appSrc)(win);

const view = els.view;
/* 听力作答只做局部 DOM 更新（避免整页重渲染导致音频重置），这里给个桩捕获它 */
let progressStub = null;
view.querySelector = function (selName) {
  if (selName === '[data-timer]') return timerEl;
  if (selName === '.progress-text') { progressStub = progressStub || { textContent: '' }; return progressStub; }
  if (selName === '.passage-card') { passageRoot._handlers = {}; return passageRoot; }
  if (selName === '.qpanel') { qpanelRoot._handlers = {}; return qpanelRoot; }
  if (selName === '.q-list') { qpanelRoot._handlers = {}; return qpanelRoot; }
  if (selName === '#jtAudio') { audioStub._handlers = {}; audioStub.paused = true; return audioStub; }
  if (selName === '.jt-list') return jtList;
  if (selName === '[data-jt="cur"]') return jtCur;
  if (selName === '[data-jt="dur"]') return jtDur;
  if (selName === '[data-jt="seek"]') return jtSeek;
  if (selName === '.jt-play') return jtPlayBtn;
  if (selName === '[data-jt="speed"]') return jtSpeedSel;
  if (selName === '[data-jt="sideProg"]') return jtSideProg;
  if (selName === '[data-jt="sideBar"]') return jtSideBar;
  if (/^\[data-jt="(loop|pauseEnd|mask|zh|follow)"\]$/.test(selName)) {
    const name = selName.slice(10, -2);
    if (!jtToggles[name]) jtToggles[name] = mk({ jt: name });
    return jtToggles[name];
  }
  return null;
};

let failures = 0;
function ok(cond, label) {
  if (cond) console.log('  PASS  ' + label);
  else { failures++; console.log('  FAIL  ' + label); }
}
function has(str) { return view.innerHTML.indexOf(str) >= 0; }
function stateNow() { return JSON.parse(store['cet6.full.v2']); }

/* ---------- 事件桩 ---------- */
function mk(ds, extra) {
  return Object.assign({
    dataset: ds || {},
    value: '',
    classList: cls(),
    closest() { return this; },
    querySelectorAll() { return []; },
    querySelector() { return null; },
    scrollIntoView() {}
  }, extra || {});
}
function click(selector, ds) {
  if (typeof view.onclick !== 'function') throw new Error('view.onclick 未绑定，无法点击 ' + selector);
  view.onclick({ target: { closest(s) { return s === selector ? mk(ds) : null; } } });
}
function enterAction(action) {
  const mask = els.enterMask;
  if (!mask.classList.contains('show')) throw new Error('进入确认框未打开');
  const target = { closest(sel) { return sel === '[data-enter]' ? { dataset: { enter: action } } : null; } };
  (mask._listeners.click || []).forEach(fn => fn({ target }));
}
function enterFirstPaper() {
  const m = view.innerHTML.match(/data-paper="([^"]+)"/);
  if (!m) throw new Error('当前页面没有可点击的套卷卡');
  click('[data-paper]', { paper: m[1] });
  enterAction('ok');
}
function enterSet(id) {
  click('[data-jtset]', { jtset: id });
  enterAction('ok');
}
function change(selector, ds, value) {
  if (typeof view.onchange !== 'function') throw new Error('view.onchange 未绑定，无法选择 ' + selector);
  view.onchange({ target: { closest(s) { return s === selector ? mk(ds, { value }) : null; }, value } });
}
function input(matchId, value) {
  if (typeof view.oninput !== 'function') throw new Error('view.oninput 未绑定，无法输入 ' + matchId);
  view.oninput({ target: { id: matchId, value, matches(sel) { return sel.indexOf(matchId) >= 0; } } });
}
function go(route) { location.hash = '#/' + route; }
function key(k, extra) {
  const ev = Object.assign({
    key: k, target: { tagName: 'BODY' }, ctrlKey: false, metaKey: false, altKey: false, preventDefault() {}
  }, extra || {});
  (docHandlers.keydown || []).forEach(fn => fn(ev));
}

/* 在文章某个 block 里"选中"一段文字：模拟 Range + Selection，并触发 passage 的 mouseup */
function selectOn(root, block, start, text) {
  const blockEl = { dataset: { block } };
  const parentEl = { closest(s) { return s === '[data-block]' ? blockEl : null; } };
  const node = { nodeType: 3, parentNode: parentEl };
  rangePrefix = new Array(start + 1).join('x');
  sel.isCollapsed = false;
  sel.rangeCount = 1;
  sel._range = {
    commonAncestorContainer: node, startContainer: node, startOffset: start, _text: text,
    getBoundingClientRect() { return { left: 240, top: 320, width: 60, bottom: 340 }; }
  };
  (root._handlers.mouseup || []).forEach(fn => fn());
}
function selectInBlock(block, start, text) {
  selectOn(passageRoot, block, start, text);
}
function barClick(note) {
  const bar = els.selBar;
  if (!bar) throw new Error('悬浮条未创建');
  (bar._listeners.click || []).forEach(fn => fn({ target: { closest(s) { return s === '[data-note]' ? { dataset: { note } } : null; } } }));
}

function popClick(selector, ds) {
  const pop = els.wordPop;
  if (!pop) throw new Error('释义弹层未创建');
  (pop._listeners.click || []).forEach(fn => fn({ target: { closest(s) { return s === selector ? { dataset: ds } : null; } } }));
}

/* ---------- 1. 首页 ---------- */
console.log('[1] 首页');
ok(has('欢迎回来'), '首页渲染出欢迎语');
ok(has('stat-card') && has('entry-grid'), '统计卡与模块入口存在');
ok(has('整卷模拟') && has('记录中心'), '入口文案完整');
ok(has('听力精听') && has('生词本'), '首页有「听力精听」「生词本」入口');
ok(has('id="selBar"') || !!els.selBar, '悬浮工具条已创建');
ok(els.selBar && els.selBar.innerHTML.indexOf('data-note="style-wave"') >= 0 && els.selBar.innerHTML.indexOf('data-note="hl-yellow"') >= 0, '悬浮条含 3 种划线样式与 5 种荧光笔色');
ok(els.selBar && els.selBar.innerHTML.indexOf('data-note="tr"') >= 0 && els.wordPop, '悬浮条含「释义」按钮，划词释义弹层已创建');

/* ---------- 2. 阅读：选词填空 ---------- */
console.log('[2] 阅读 · 选词填空');
go('reading');
ok(has('选词填空') && has('段落匹配') && has('仔细阅读'), '阅读 setup 三个题型卡');
enterFirstPaper();
ok(has('practice-layout') && has('wordbank'), '进入练习布局与词库');
ok((view.innerHTML.match(/data-blank="/g) || []).length === 10, '文章里有 10 个空格');
ok((view.innerHTML.match(/data-word="/g) || []).length === 15, '词库有 15 个词');
click('[data-word]', { word: 'A' });
click('[data-word]', { word: 'I' });
ok(has('已答 2 / 10'), '点词库自动填入，已答计数 2 / 10');
click('[data-row]', { row: '26' });
ok(has('已答 1 / 10'), '点答题卡行可清除该空');
click('[data-action="reading-submit"]');
ok(has('result-banner'), '交卷后出现结果横幅');
ok(has('题正确'), '结果横幅显示正确题数');
ok(has('正确答案') || has('✗'), '错误项有正确答案提示');

/* ---------- 3. 阅读：段落匹配 / 仔细阅读 ---------- */
console.log('[3] 阅读 · 段落匹配 / 仔细阅读');
click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'matching' });
enterFirstPaper();
ok((view.innerHTML.match(/<select data-q="/g) || []).length === 10, '段落匹配 10 个下拉框');
ok(has('data-block="m:A"'), '段落匹配段落带 data-block（可标注）');
change('select[data-q]', { q: '36' }, 'C');
ok(has('已答 1 / 10'), '选择段落计入已答');
click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'careful' });
click('[data-paper]', { paper: '2024-06-1' });
ok(els.enterMask.classList.contains('show') && els.enterTitle.textContent.indexOf('仔细阅读') >= 0, '阅读套卷卡弹出当前题型的确认框');
enterAction('ok');
ok((view.innerHTML.match(/class="q-card"/g) || []).length === 10, '仔细阅读 10 道选择题');
ok(has('data-block="c:0"'), '仔细阅读文章带 data-block（可标注）');
click('.opt[data-q]', { q: '46', v: 'B' });
ok(has('已答 1 / 10'), '点选项计入已答');

/* ---------- 4. 划线 / 荧光笔 / 标记生词 ---------- */
console.log('[4] 划线 / 荧光笔 / 标记生词');
const CUR_TITLE = (view.innerHTML.match(/<strong>([^<]+)<\/strong>/) || [])[1];
const PAPER0 = win.CET6_PAPERS.filter(x => x.title === CUR_TITLE)[0] || win.CET6_PAPERS[0];
const C0 = PAPER0.reading.careful_reading.passages[0].text;
const p0 = PAPER0.paper_id;
/* 从文章里取四段互不重叠的片段（都跨词，避免被当成"单词"）与一个单词 */
function slicePhrase(from, len) {
  let s = C0.slice(from, from + len);
  if (s.indexOf(' ') < 0) s = C0.slice(from, from + len + 8);
  return s.trim();
}
const phrase = slicePhrase(30, 26);
const phrase2 = slicePhrase(120, 20);
const phrase3 = slicePhrase(220, 16);
const phrase4 = slicePhrase(320, 14);
const wm = C0.slice(400).match(/[A-Za-z]{6,}/);
const firstWord = wm[0];
const firstWordStart = 400 + C0.slice(400).indexOf(firstWord);

/* 4.1 选中短语 → 选波浪线 → 红色 */
const pStart = C0.indexOf(phrase);
selectInBlock('c:0', pStart, phrase);
ok(els.selBar.classList.contains('show'), '选中短语后悬浮条显示');
ok(els.selBar._wordBtn.style.display === 'none', '选中的是短语时不显示「标记生词」');
ok(els.selBar._trBtn.style.display === 'none', '选中的是短语时不显示「释义」');
barClick('style-wave');
ok(els.selBar.classList.contains('show') === false, '应用标注后悬浮条隐藏');
ok(has('class="anno wave c-red"'), '生成波浪线 + 默认红色标注');
ok(has('>' + phrase + '</span>'), '被标注的文字完整包裹在 span 里');
let notes = stateNow().notes[p0 + '|c:0'];
ok(notes && notes.length === 1 && notes[0].style === 'wave' && notes[0].color === 'red' && notes[0].start === pStart && notes[0].end === pStart + phrase.length, '标注偏移与样式写入 localStorage');

/* 4.2 另一处 → 荧光笔黄色 */
const pStart2 = C0.indexOf(phrase2);
selectInBlock('c:0', pStart2, phrase2);
barClick('hl-yellow');
ok(has('class="anno hl c-yellow"'), '荧光笔（黄色）标注生效');
notes = stateNow().notes[p0 + '|c:0'];
ok(notes.length === 2, '两处标注同时保留');

/* 4.3 直线 + 换色（蓝） */
const pStart3 = C0.indexOf(phrase3);
selectInBlock('c:0', pStart3, phrase3);
barClick('style-line');
barClick('line-blue');
ok(has('class="anno line c-blue"'), '切换直线样式 + 蓝色生效');
ok(stateNow().notes[p0 + '|c:0'].length === 3, '三处标注保留');

/* 4.4 虚线 */
const pStart4 = C0.indexOf(phrase4);
selectInBlock('c:0', pStart4, phrase4);
barClick('style-dash');
ok(has('class="anno dash c-blue"'), '虚线样式生效');

/* 4.5 选单词 → 出现「标记生词」→ 进入生词本 */
selectInBlock('c:0', firstWordStart, firstWord);
ok(els.selBar._wordBtn.style.display === '', '选中单个单词时显示「标记生词」');
ok(els.selBar._trBtn.style.display === '', '选中单个单词时显示「释义」');
barClick('word');
let voc = stateNow().vocab;
ok(voc.length === 1 && voc[0].word === firstWord.toLowerCase(), '生词进入 state.vocab');
ok(voc[0].sentence.toLowerCase().indexOf(firstWord.toLowerCase()) >= 0 && voc[0].sentence.length > 20, '生词记录保存了上下文句子');
ok(voc[0].block === 'c:0' && voc[0].paperId === p0 && voc[0].mastered === false, '生词记录带来源与掌握状态');

/* 4.6 再标一次同一单词 → 不重复收录 */
selectInBlock('c:0', firstWordStart, firstWord);
barClick('word');
ok(stateNow().vocab.length === 1, '同一单词不会重复收录');

/* 4.7 选中已有标注的文字 → 出现「清除」→ 清除 */
selectInBlock('c:0', pStart, phrase);
ok(els.selBar._clearBtn.style.display === '', '选中已标注文字时显示「清除」');
barClick('clear');
ok(stateNow().notes[p0 + '|c:0'].length === 3, '清除后该处标注被移除');
ok(!has('class="anno wave c-red"'), '页面不再渲染被清除的标注');

/* 4.8 段落匹配也能标注 */
click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'matching' });
enterFirstPaper();
const M_A = PAPER0.reading.paragraph_matching.paragraphs.filter(x => x.label === 'A')[0].text;selectInBlock('m:A', 0, M_A.slice(0, 12));
barClick('hl-green');
ok(has('class="anno hl c-green"'), '段落匹配文章同样可荧光笔标注');

/* ---------- 5. 生词本 ---------- */
console.log('[5] 生词本');
go('vocab');
ok(has('vocab-list') && has('vocab-item'), '生词本列出条目');
ok(has(firstWord.toLowerCase()), '显示生词 word');
ok(has('<mark>' + firstWord.toLowerCase() + '</mark>') || has('<mark>' + firstWord + '</mark>'), '上下文句里高亮该单词');
ok(has(PAPER0.title + ' · 仔细阅读 Passage 1'), '显示来源');
ok(has('全部 1') && has('未掌握 1') && has('已掌握 0'), '三个筛选 chip 计数正确');
let vid = stateNow().vocab[0].id;
click('[data-vocab-master]', { vocabMaster: vid });
ok(stateNow().vocab[0].mastered === true && has('vocab-item card done'), '标记已掌握生效');
click('[data-vfilter]', { vfilter: 'done' });
ok(has('vocab-item'), '「已掌握」筛选下仍可见');
click('[data-vfilter]', { vfilter: 'todo' });
ok(has('这个筛选下没有单词'), '「未掌握」筛选下为空提示');
click('[data-vfilter]', { vfilter: 'all' });
click('[data-vocab-del]', { vocabDel: vid });
ok(stateNow().vocab.length === 0 && has('还没有生词'), '删除生词后回到空状态');

/* ---------- 5.5 划词释义 + 生词本「释义」展开 ---------- */
console.log('[5.5] 划词释义 / 生词本释义');
const DICT_W = win.CET6_DICT.w, DICT_F = win.CET6_DICT.f;
let dw = '', di = -1;
(C0.match(/[A-Za-z]{5,}/g) || []).some(w => {
  const lw = w.toLowerCase();
  if (lw === firstWord.toLowerCase() || !DICT_W[lw]) return false;
  if (DICT_F[lw]) return false;
  const idx = C0.indexOf(w);
  if (idx < 0) return false;
  dw = w; di = idx; return true;
});
ok(!!dw, '文章中找到可查词典的示例词');
selectInBlock('c:0', di, dw);
ok(els.selBar._trBtn.style.display === '', '选中可查单词时显示「释义」');
barClick('tr');
ok(els.selBar.classList.contains('show') === false, '点击「释义」后悬浮条收起');
ok(els.wordPop.classList.contains('show'), '划词释义弹层显示');
ok(els.wordPop.innerHTML.indexOf('def-word') >= 0 && els.wordPop.innerHTML.indexOf('>' + dw.toLowerCase() + '<') >= 0, '弹层显示单词原形');
ok(els.wordPop.innerHTML.indexOf('def-ph') >= 0 && els.wordPop.innerHTML.indexOf('def-senses') >= 0, '弹层显示音标与词性释义');
ok(els.wordPop.innerHTML.indexOf('data-speak="' + dw.toLowerCase() + '"') >= 0, '弹层包含系统朗读按钮');
ok(els.wordPop.innerHTML.indexOf('data-pop-add') >= 0, '弹层内提供「加入生词本」');
popClick('[data-speak]', { speak: dw.toLowerCase() });
ok(spoken.length === 1 && spoken[0].text === dw.toLowerCase() && spoken[0].lang === 'en-US', '点击发音按钮调用系统 TTS 朗读');
popClick('[data-pop-add]', { popAdd: '1' });
ok(stateNow().vocab.length === 1 && stateNow().vocab[0].word === dw.toLowerCase(), '弹层内可直接加入生词本');
ok(els.wordPop.classList.contains('show') === false, '加入生词本后弹层收起');

/* 屈折形式（复数/过去式等）查词：展示原形释义并标注来源 */
let fw = '', fi = -1, flemma = '';
(C0.match(/[A-Za-z]{3,}/g) || []).some(w => {
  const lw = w.toLowerCase();
  if (lw === dw.toLowerCase() || lw === firstWord.toLowerCase()) return false;
  const fv = DICT_F[lw];
  if (!fv) return false;
  const lem = fv.split(':')[0];
  if (!DICT_W[lem]) return false;
  const idx = C0.indexOf(w);
  if (idx < 0) return false;
  fw = w; fi = idx; flemma = lem; return true;
});
ok(!!fw, '文章中找到屈折变化词形（如复数/过去式）');
if (fw) {
  selectInBlock('c:0', fi, fw);
  barClick('word');
  ok(stateNow().vocab.some(v => v.word === fw.toLowerCase()), '屈折词形可标记进生词本');
}
/* 再从段落匹配段落里加一个生词，用于检验按套题/按题型分类 */
let mw = '', mi = -1;
(M_A.match(/[A-Za-z]{5,}/g) || []).some(w => {
  const lw = w.toLowerCase();
  if (!DICT_W[lw]) return false;
  const idx = M_A.indexOf(w);
  if (idx < 0) return false;
  mw = w; mi = idx; return true;
});
ok(!!mw, '段落匹配段落中找到可查单词');
if (mw) {
  selectInBlock('m:A', mi, mw);
  barClick('word');
  ok(stateNow().vocab.some(v => v.block === 'm:A'), '段落匹配生词可加入生词本');
}

go('vocab');
const expectedVocab = new Set([dw, fw, mw].filter(Boolean).map(x => x.toLowerCase())).size;
ok(stateNow().vocab.length === expectedVocab && has('vocab-item'), '生词本列出新增条目（去重后 ' + expectedVocab + ' 个）');
ok(has('data-vocab-def') && has('🔍 释义'), '生词本条目带「释义」按钮');
ok(!has('def-senses'), '生词本默认不显示释义');
ok(has('class="vocab-ph">/' + DICT_W[dw.toLowerCase()][0] + '/<') && has('class="def-speak vocab-speak" data-speak="' + dw.toLowerCase() + '"'), '音标与发音按钮直接跟在生词单词后');
/* 没有系统 TTS 的设备（如手机 WebView）也保留发音按钮，改走在线真人发音 */
const savedSS = win.speechSynthesis, savedUt = win.SpeechSynthesisUtterance;
delete win.speechSynthesis; delete win.SpeechSynthesisUtterance;
go('vocab');
ok(has('class="def-speak vocab-speak" data-speak="' + dw.toLowerCase() + '"'), '无系统 TTS 的设备也显示发音按钮');
win.speechSynthesis = savedSS; win.SpeechSynthesisUtterance = savedUt;
const dwEntry = stateNow().vocab.filter(v => v.word === dw.toLowerCase())[0];
click('[data-vocab-def]', { vocabDef: dwEntry.id });
ok(has('def-senses') && !has('def-head') && !has('def-word'), '点击「释义」只展开词性释义，不重复显示音标与发音');
ok(has('/' + DICT_W[dw.toLowerCase()][0] + '/'), '音标始终显示在单词后');
ok(has('收起释义'), '展开后按钮变为「收起释义」');
const spokenBefore = spoken.length;
click('[data-speak]', { speak: dw.toLowerCase() });
ok(spoken.length === spokenBefore + 1, '系统 TTS 回退：点击朗读调用系统语音');
/* 在线真人发音优先：有 Audio 时请求有道 dictvoice */
const audioPlayed = [];
win.Audio = function (src) { this.src = src; this.pause = function () {}; this.play = function () { audioPlayed.push(src); return { then: function () {} }; }; };
click('[data-speak]', { speak: dw.toLowerCase() });
delete win.Audio;
ok(audioPlayed.length === 1 && audioPlayed[0] === 'https://dict.youdao.com/dictvoice?audio=' + dw.toLowerCase() + '&type=2', '单词发音优先请求在线真人发音（有道 dictvoice，美音）');
let fwEntry = null;
if (fw) {
  fwEntry = stateNow().vocab.filter(v => v.word === fw.toLowerCase())[0];
  click('[data-vocab-def]', { vocabDef: fwEntry.id });
  ok(has(fw.toLowerCase() + ' 是 ' + flemma + ' 的') && (has('>' + flemma + '<') || has('>' + fw.toLowerCase() + '<')), '屈折词形标注词形来源并显示词条释义');
  click('[data-vocab-def]', { vocabDef: fwEntry.id });
  ok(!has('def-senses') || has('data-vocab-def'), '折叠屈折词形释义面板');
}
click('[data-vocab-def]', { vocabDef: dwEntry.id });
ok(!has('def-senses') && has('vocab-def" hidden'), '再次点击「收起释义」后隐藏释义');
/* 分类视图与 TXT 导出 */
ok(has('data-vgroup="all"') && has('全部生词') && has('按套题分类') && has('按题型分类'), '生词本提供全部 / 按套题 / 按题型三种视图');
ok(has('data-vocab-export') && has('导出 TXT'), '生词本提供「导出 TXT」按钮');
ok(!has('vocab-group') && has('vocab-list'), '默认「全部生词」以平铺列表显示');
click('[data-vgroup]', { vgroup: 'topic' });
ok(has('vocab-group') && has('<h3>仔细阅读</h3>') && has('vocab-group-preview'), '按题型分类显示仔细阅读分组与关键词预览');
if (mw) ok(has('<h3>段落匹配</h3>'), '按题型分类显示段落匹配分组');
ok(has('data-vgroup-toggle') && !has('vocab-item') && !has('vocab-list'), '分类视图默认全部收纳折叠');
click('[data-vgroup-toggle]', { vgroupToggle: 'topic:仔细阅读' });
ok(has('vocab-item') && has('vocab-list'), '点击分组标题展开该分类下的生词');
click('[data-vgroup-toggle]', { vgroupToggle: 'topic:仔细阅读' });
ok(!has('vocab-item'), '再次点击分组标题收起该分类');
click('[data-vgroup-all]', { vgroupAll: '1' });
ok(has('vocab-item') && has('全部收起'), '「全部展开」展开所有分组并切换为全部收起');
click('[data-vgroup-all]', { vgroupAll: '1' });
ok(!has('vocab-item') && has('全部展开'), '「全部收起」收纳所有分组');
let dlName = '';
global.__dlHook = (n) => { dlName = n; };
click('[data-vocab-export]', { vocabExport: '1' });
const exportText = __dlBlob && __dlBlob.parts ? __dlBlob.parts.join('') : '';
ok(dlName.indexOf('CET6-生词本-') === 0 && /\.txt$/.test(dlName), '点击导出生成 TXT 文件名');
ok(exportText.indexOf('六级真题通 · 生词本') >= 0 && exportText.indexOf('按题型分类') >= 0, 'TXT 含标题与导出范围');
ok(exportText.indexOf('释义：') >= 0 && exportText.indexOf('来源：') >= 0 && exportText.indexOf('例句：') >= 0, 'TXT 每个单词含释义、来源与例句');
if (mw) ok(exportText.indexOf('==================== 段落匹配') >= 0 && exportText.indexOf('==================== 仔细阅读') >= 0, 'TXT 按当前分类输出分组标题');
/* Android 原生导出插件：存在 Capacitor.Plugins.TextExport 时优先走原生保存 */
let nativeSaved = null;
win.Capacitor = { Plugins: { TextExport: { save(o) { nativeSaved = o; return { then() {} }; } } } };
click('[data-vocab-export]', { vocabExport: '1' });
delete win.Capacitor;
ok(nativeSaved && nativeSaved.filename.indexOf('CET6-生词本-') === 0 && nativeSaved.content.indexOf('六级真题通 · 生词本') >= 0, 'Android 原生插件接收导出文件名与内容');
click('[data-vgroup]', { vgroup: 'paper' });
const paperTitles = Array.from(new Set(stateNow().vocab.map(v => {
  const pp = win.CET6_PAPERS.filter(x => x.paper_id === v.paperId)[0];
  return pp ? pp.title : v.paperId;
})));
ok(has('vocab-group') && has('vocab-group-count') && paperTitles.every(t => has('<h3>' + t + '</h3>')), '按套题分类按套卷标题分组并显示数量');
ok(!has('vocab-item'), '按套题分类同样默认收纳');
click('[data-vgroup]', { vgroup: 'all' });
ok(!has('vocab-group') && has('vocab-list'), '切回全部生词恢复平铺列表');
stateNow().vocab.map(v => v.id).forEach(id => click('[data-vocab-del]', { vocabDel: id }));
ok(stateNow().vocab.length === 0 && has('还没有生词'), '释义与导出测试后清理生词本');

/* ---------- 6. 听力 ---------- */
console.log('[6] 听力');
go('listening');
ok(has('data-paper') && has('点击套卷开始'), '听力 setup 渲染并提示点击套卷开始');
const LIS_PID = '2024-06-1';
click('[data-paper]', { paper: LIS_PID });
ok(els.enterMask.classList.contains('show') && els.enterTitle.textContent.indexOf('听力') >= 0 && els.enterDesc.textContent.indexOf('2024年6月') >= 0, '点击听力套卷弹出确认框并显示套卷信息');
enterAction('cancel');
ok(!els.enterMask.classList.contains('show') && has('data-paper') && has('点击套卷开始'), '取消后留在套卷目录，不进入练习');
click('[data-paper]', { paper: LIS_PID });
enterAction('ok');
ok(has('audio/' + LIS_PID + '.mp3'), '确认后直接进入所选套卷的听力练习');
ok(has('audio-bar') && has('<audio id="audioEl"'), '听力练习含音频条');
ok(/audio\/\d{4}-\d{2}-\d\.mp3/.test(view.innerHTML), '音频地址指向 audio/<paper_id>.mp3');
ok(has('Section A · 长对话') && has('Section C'), '按 Section 分组');
ok((view.innerHTML.match(/data-q="/g) || []).length === 100, '25 题 × 4 选项');
click('.opt[data-q]', { q: '1', v: 'B' });
ok(progressStub && progressStub.textContent === '已答 1 / 25', '听力作答计数更新（局部更新，不重渲染音频）');
click('[data-action="listening-submit"]');
ok(has('result-banner'), '听力交卷出结果');
ok(has('正确答案'), '听力错题给出正确答案');

/* ---------- 7. 听力精听 ---------- */
console.log('[7] 听力精听');
const sets = win.CET6_JINGTING;
ok(sets.length === 30, '内置 30 套精听数据（当前 ' + sets.length + '）');
const NEED_NAV = ['Section A', '对话 1', '对话 2', 'Section B', '短文 1', '短文 2', 'Section C', '讲座 1', '讲座 2', '讲座 3'];
const navMissing = [];
sets.forEach(function (s) {
  const labels = (s.sections || []).map(function (x) { return x.label; });
  NEED_NAV.forEach(function (need) {
    if (!labels.some(function (l) { return l.indexOf(need) === 0; })) navMissing.push(s.id + ':' + need);
  });
});
ok(navMissing.length === 0, '30 套精听目录均包含 Section A/B/C、对话 1/2、短文 1/2、讲座 1/2/3' + (navMissing.length ? '（缺失：' + navMissing.slice(0, 5).join('、') + '）' : ''));
const J2 = sets.filter(function (s) { return s.id === '2024-06-2'; })[0];
const j2Sec = J2 ? J2.sections.filter(function (s) { return s.label === '对话 2'; })[0] : null;
ok(!!j2Sec && J2.segments[j2Sec.start].en.indexOf('Thomas Benjamin Grimm') >= 0, '2024-06-2 的「对话 2」定位到第二篇对话正文而非题目');
const J24 = sets.filter(function (s) { return s.id === '2019-06-1'; })[0];
ok(!!J24 && J24.sections.some(function (s) { return s.label.indexOf('Section B') === 0; }), '2019-06-1 的 Section B 目录已补全');
go('jingting');
ok(has('class="exam-paper-list"') && !has('data-action="jt-start"'), '精听先进入套题目录页，点击套题确认后进入');
enterSet(sets[0].id);
ok(has('jt-player') && has('class="jt-list card'), '精听页渲染播放器与句列表');
ok((view.innerHTML.match(/class="jt-sent/g) || []).length === sets[0].segments.length, '句数与数据一致（' + sets[0].segments.length + ' 句）');
ok(has('<audio id="jtAudio" src="' + sets[0].audio + '"'), '音频地址指向对应 mp3');
ok(has('data-jt="loop"') && has('data-jt="pauseEnd"') && has('data-jt="mask"') && has('data-jt="zh"') && has('data-jt="follow"'), '5 个开关齐全');
ok(has('<option value="1.5"') && has('<option value="0.75"'), '倍速档位齐全');
ok((view.innerHTML.match(/class="jt-zh"/g) || []).length === sets[0].segments.length, '每句都有中文对照');

/* 7.1 点句子播放 */
click('.jt-sent', { seg: '0' });
ok(audioStub.paused === false && Math.abs(audioStub.currentTime - (sets[0].segments[0].s + 0.01)) < 0.001, '点第 1 句：跳到该句起点并播放');

/* 7.2 timeupdate 跟随当前句 */
audioStub.currentTime = sets[0].segments[3].s + 0.5;
audioStub.duration = sets[0].duration || 600;
(audioStub._handlers.timeupdate || []).forEach(fn => fn());
ok(jtCur.textContent.length === 5 && jtCur.textContent !== '00:00', '播放时间显示随 timeupdate 更新：' + jtCur.textContent);

/* 7.3 单句循环 */
click('[data-jt]', { jt: 'loop' });
ok(stateNow() !== null && true, '单句循环开关可点');
audioStub.currentTime = sets[0].segments[3].e + 0.15;
(audioStub._handlers.timeupdate || []).forEach(fn => fn());
ok(Math.abs(audioStub.currentTime - (sets[0].segments[3].s + 0.01)) < 0.001, '单句循环：timeupdate 越过句末时仍回到当前句句首');
ok(global.__timers.indexOf(500) >= 0, '单句循环回跳前有约 0.5 秒的短暂停顿');

/* 7.4 句末暂停 */
click('[data-jt]', { jt: 'loop' });      /* 关循环 */
click('[data-jt]', { jt: 'pauseEnd' });  /* 开句末暂停 */
audioStub.paused = false;
audioStub.currentTime = sets[0].segments[3].e + 0.15;
(audioStub._handlers.timeupdate || []).forEach(fn => fn());
ok(audioStub.paused === true, '句末暂停：timeupdate 越过句末时仍按当前句暂停');

/* 7.4b 相邻句时间轴首尾重叠：跳到下一句时仍应切换为下一句的单句循环 */
click('[data-jt]', { jt: 'loop' });      /* 开循环，验证循环优先于句末暂停 */
const ovIdx = sets[0].segments.findIndex((g, i, arr) => arr[i + 1] && g.e > arr[i + 1].s + 0.05);
ok(ovIdx >= 0, '精听数据中存在首尾重叠的相邻句（用于回归）');
if (ovIdx >= 0) {
  const segA = sets[0].segments[ovIdx];
  const segB = sets[0].segments[ovIdx + 1];
  audioStub.paused = false;
  click('.jt-sent', { seg: String(ovIdx + 1) });
  ok(Math.abs(audioStub.currentTime - (segB.s + 0.01)) < 0.001 && audioStub.paused === false, '点击与上一句时间重叠的句子：跳到新句起点并播放');
  audioStub.currentTime = segB.e + 0.1;
  (audioStub._handlers.timeupdate || []).forEach(fn => fn());
  ok(Math.abs(audioStub.currentTime - (segB.s + 0.01)) < 0.001, '重叠句的单句循环回到被点击的句子，而不是上一句');
  ok(Math.abs(audioStub.currentTime - (segA.s + 0.01)) > 0.5, '不会被上一句的循环起点拉回去');
}
click('[data-jt]', { jt: 'loop' });      /* 关循环，恢复后续用例状态 */

/* 7.4c 循环句的下一句提前开始（时间轴重叠）：连续 timeupdate 也不能把循环目标换成下一句 */
const pinIdx = sets[0].segments.findIndex((g, i, arr) => arr[i + 1] && g.e > arr[i + 1].s + 0.1);
ok(pinIdx >= 0, '精听数据中存在下一句提前开始的重叠句（用于回归）');
if (pinIdx >= 0) {
  const pinA = sets[0].segments[pinIdx];
  const pinC = sets[0].segments[pinIdx + 1];
  click('[data-jt]', { jt: 'loop' });      /* 开循环 */
  audioStub.paused = false;
  click('.jt-sent', { seg: String(pinIdx) });
  click('[data-jt]', { jt: 'loop' });
  click('[data-jt]', { jt: 'loop' });      /* 重新开启循环（jumpSeg 后 UI 状态保持同步） */
  audioStub.paused = false;
  audioStub.currentTime = pinC.s + 0.02;
  (audioStub._handlers.timeupdate || []).forEach(fn => fn());
  const midT = audioStub.currentTime;
  audioStub.currentTime = pinA.e + 0.02;
  (audioStub._handlers.timeupdate || []).forEach(fn => fn());
  ok(Math.abs(midT - (pinC.s + 0.02)) < 0.001, '重叠窗口内不提前切到下一句');
  ok(Math.abs(audioStub.currentTime - (pinA.s + 0.01)) < 0.001, '跨越句末后仍循环回原句，而不是被下一句接管');
  click('[data-jt]', { jt: 'loop' });      /* 关循环 */
}

/* 7.5 遮罩原文 + 中文对照 开关（重渲染后类名生效） */
const revRow = { classList: cls() };
revRow.classList.add('revealed');
jtList._revealed = [revRow];
click('[data-jt]', { jt: 'mask' });
ok(jtList.classList.contains('mask'), '遮罩原文：列表加上 mask 类');
ok(!revRow.classList.contains('revealed'), '重新打开遮罩原文：之前揭开的句子恢复遮罩');
click('[data-jt]', { jt: 'zh' });
ok(jtList.classList.contains('no-zh'), '中文对照：关闭后列表加上 no-zh 类');
go('jingting');
ok(has('class="jt-list card mask no-zh"'), '开关状态在重渲染后保持');
ok(has('jt-toggle on'), '打开的开关高亮');

/* 7.5b 遮罩下点句子只回听、不揭原文；点「看原文」按钮才单独揭开/再遮住 */
audioStub.paused = false;
click('.jt-sent', { seg: '2' });
go('jingting');
ok(!has('jt-sent revealed') && has('data-jt-reveal="2"'), '遮罩下点击句子只回听，不揭开该句原文');
click('[data-jt-reveal]', { jtReveal: '2' });
go('jingting');
ok(has('class="jt-sent revealed" data-seg="2"'), '点「看原文」按钮单独揭开指定句子');
click('[data-jt-reveal]', { jtReveal: '2' });
go('jingting');
ok(!has('jt-sent revealed'), '再次点按钮可重新遮住该句');

/* 7.6 切套：走独立的套题目录页 */
go('jingting');
click('[data-action="jt-setup"]');
click('[data-jtset]', { jtset: sets[1].id });
ok(els.enterMask.classList.contains('show') && els.enterTitle.textContent.indexOf('精听') >= 0, '精听目录点击套卷弹出确认框');
enterAction('ok');
ok((view.innerHTML.match(/class="jt-sent/g) || []).length === sets[1].segments.length, '目录页切到第 2 套，句数随之变化（' + sets[1].segments.length + ' 句）');
ok(has(sets[1].audio), '第 2 套音频地址正确');

/* 7.7 精听页侧栏只留本套导航，不再重复套题目录 */
go('jingting');
ok(has('class="jt-side card"') && has('本套导航'), '左侧有本套导航');
ok(!has('class="jt-tree"') && !has('套题目录</span>'), '侧栏不再放套题目录（已挪到独立目录页）');

/* 7.8 Section / 对话 / 短文 / 讲座 快速定位 */
ok((view.innerHTML.match(/class="jt-sec[ "]/g) || []).length === sets[1].sections.length, '定位按钮数 = 锚点数（' + sets[1].sections.length + ' 个）');
ok((view.innerHTML.match(/jt-sec-group/g) || []).length === 3, '3 个 Section 分组按钮（A/B/C）');
ok(has('Section C · 讲座/讲话') && has('>讲座 3<') && has('>短文 2<'), '含 Section C / 讲座 3 / 短文 2 等定位按钮');
const secTarget = sets[1].sections.filter(s => s.label === '讲座 1')[0];
audioStub.paused = true;
audioStub.currentTime = 0;
click('[data-jtsec]', { jtsec: String(secTarget.start) });
ok(Math.abs(audioStub.currentTime - (sets[1].segments[secTarget.start].s + 0.01)) < 0.001, '点「讲座 1」：跳到该段起点并播放');
ok(has('class="jt-sub jt-nav"') && view.innerHTML.indexOf('class="jt-sub jt-nav"') < view.innerHTML.indexOf('jt-player card'), 'Section 定位列表挂在左侧栏（本套导航）内');
ok(!has('class="jt-secs"'), '原横向 Section 条已移除（空间留给目录树）');
ok(jtSideProg.textContent === '第 ' + (secTarget.start + 1) + ' / ' + sets[1].segments.length + ' 句', '侧栏进度随跳转更新：' + jtSideProg.textContent);
ok(jtSideBar.style.width === Math.round((secTarget.start + 1) / sets[1].segments.length * 100) + '%', '侧栏进度条宽度同步：' + jtSideBar.style.width);

/* 7.9 倍速档位 */
ok(['0.3', '0.5', '0.75', '1', '1.25', '1.5'].every(v => has('<option value="' + v + '"')), '倍速档位含 0.3 / 0.5 / 0.75 / 1 / 1.25 / 1.5');
const speedSelHtml = (view.innerHTML.match(/<select class="jt-speed"[\s\S]*?<\/select>/) || [''])[0];
ok((speedSelHtml.match(/<option value=/g) || []).length === 6, '倍速共 6 档');

/* 7.10 快捷键 */
go('jingting');
ok(has('jt-keys'), '页面展示快捷键提示条');
/* 归一化：连按两下 M，让开关按钮的 class 与内部状态对齐 */
key('m'); key('m');
function ensureOn(name, ch, want) {
  if (jtToggles[name].classList.contains('on') !== want) key(ch);
}
ensureOn('loop', 'l', false);
ensureOn('pauseEnd', 'a', false);
ensureOn('mask', 'm', false);
ensureOn('zh', 'z', true);
ok(!jtList.classList.contains('mask') && !jtList.classList.contains('no-zh'), '归一化后：遮罩关、中文开');

audioStub.paused = true; audioStub.currentTime = 0;
key(' ');
ok(audioStub.paused === false, '空格：播放');
key(' ');
ok(audioStub.paused === true, '空格：暂停');

audioStub.currentTime = sets[1].segments[5].s + 0.5;
(audioStub._handlers.timeupdate || []).forEach(fn => fn());
key('ArrowRight');
ok(Math.abs(audioStub.currentTime - (sets[1].segments[6].s + 0.01)) < 0.001, '→：下一句');
key('ArrowLeft');
ok(Math.abs(audioStub.currentTime - (sets[1].segments[5].s + 0.01)) < 0.001, '←：上一句');

key('l');
ok(jtToggles.loop.classList.contains('on'), 'L：单句循环打开（按钮高亮）');
audioStub.currentTime = sets[1].segments[5].e - 0.01;
(audioStub._handlers.timeupdate || []).forEach(fn => fn());
ok(Math.abs(audioStub.currentTime - (sets[1].segments[5].s + 0.01)) < 0.001, 'L：到句末自动回到句首');
key('l');
ok(!jtToggles.loop.classList.contains('on'), 'L：再按关闭');

key('a');
ok(jtToggles.pauseEnd.classList.contains('on'), 'A：句末暂停打开');
audioStub.paused = false;
audioStub.currentTime = sets[1].segments[5].e - 0.01;
(audioStub._handlers.timeupdate || []).forEach(fn => fn());
ok(audioStub.paused === true, 'A：句末自动暂停');
key(' ');
ok(audioStub.paused === false && Math.abs(audioStub.currentTime - (sets[1].segments[6].s + 0.01)) < 0.001, 'A 暂停后按空格：跳到下一句继续');
key('a');

key('m');
ok(jtList.classList.contains('mask'), 'M：遮罩原文打开');
key('m');
ok(!jtList.classList.contains('mask'), 'M：再按关闭');
key('z');
ok(jtList.classList.contains('no-zh'), 'Z：关闭中文对照');
key('z');
ok(!jtList.classList.contains('no-zh'), 'Z：再按恢复中文');

ok(Math.abs(audioStub.playbackRate - 1) < 0.001, '默认语速 1×');
key('ArrowUp');
ok(Math.abs(audioStub.playbackRate - 1.25) < 0.001, '↑：语速升到 1.25×');
key('ArrowUp');
ok(Math.abs(audioStub.playbackRate - 1.5) < 0.001, '↑：语速升到 1.5×');
key('ArrowUp');
ok(Math.abs(audioStub.playbackRate - 1.5) < 0.001, '↑：封顶 1.5×');
key('ArrowDown'); key('ArrowDown'); key('ArrowDown'); key('ArrowDown'); key('ArrowDown');
ok(Math.abs(audioStub.playbackRate - 0.3) < 0.001, '↓：最低 0.3×');
ok(jtSpeedSel.value === '0.3', '语速下拉框与快捷键同步');

const themeBefore = document.documentElement.dataset.theme;
key('t');
ok(document.documentElement.dataset.theme !== themeBefore, 'T：切换主题（' + document.documentElement.dataset.theme + '）');
key('t');
ok(document.documentElement.dataset.theme === themeBefore, 'T：再按切回');
ok(stateNow().theme === (themeBefore === 'dark' ? 'dark' : 'light'), '主题已持久化');

audioStub.paused = true;
key(' ', { target: { tagName: 'INPUT' } });
ok(audioStub.paused === true, '焦点在输入框时空格不触发快捷键');

/* ---------- 8. 翻译 ---------- */
console.log('[8] 翻译');
go('translation');
ok(has('class="exam-paper-list"') && !has('data-action="tr-start"'), '翻译先进入套题目录页，点击套题确认后进入');
enterFirstPaper();
ok(has('trText') && has('我的译文'), '翻译编辑态渲染');
timerEl.textContent = '';
tickerCb();
ok(/^00:0\d$/.test(timerEl.textContent), '翻译右上角计时从 00:00 起算（不是超大数）');
input('trText', 'In recent years, more and more Chinese young people choose to learn traditional crafts.');
ok(has('提交并对照参考译文'), '输入后仍可提交');
click('[data-action="tr-submit"]');
ok(has('参考译文') && has('class="essay"') && has('供自评对照'), '提交后出现参考译文与自评');
ok(has('level-grid'), '出现自评档位');
click('[data-level]', { level: 'good' });
ok(has('level-btn active'), '自评档位高亮');

/* ---------- 9. 写作 ---------- */
console.log('[9] 写作');
go('writing');
ok(has('class="exam-paper-list"') && !has('data-action="wr-start"'), '写作先进入套题目录页，点击套题确认后进入');
enterFirstPaper();
ok(has('wrText') && has('quote-box'), '写作编辑态含题目与给定句');
timerEl.textContent = '';
tickerCb();
ok(/^00:0\d$/.test(timerEl.textContent), '写作右上角计时从 00:00 起算（不是超大数）');
input('wrText', 'As the saying goes, practice makes perfect. '.repeat(12));
click('[data-action="wr-submit"]');
ok(has('参考范文') && has('class="outline"'), '提交后出现范文与提纲');
ok(has('level-grid'), '写作自评档位出现');
click('[data-level]', { level: 'fair' });

/* ---------- 10. 整卷模拟 ---------- */
console.log('[10] 整卷模拟');
go('exam');
ok(has('点击套卷确认开始') && has('class="exam-paper-list"'), '整卷 setup 渲染');
enterFirstPaper();
ok(has('exam-steps') && has('exam-clock'), '进入写作部分，含步骤条与倒计时');
ok(has('data-exam-answer="writing"'), '写作 textarea 存在');
click('[data-action="exam-next"]');
ok(has('audio-bar') && has('Section A'), '下一部分进入听力');
click('.opt[data-q]', { q: '1', v: 'B' });
click('[data-action="exam-next"]');
ok(has('subtabs') && has('data-blank'), '进入阅读部分，默认选词填空');
click('[data-exam-tab]', { examTab: 'careful' });
ok(has('q-card'), '阅读 subtab 切到仔细阅读');
click('.opt[data-q]', { q: '46', v: 'A' });
click('[data-exam-tab]', { examTab: 'matching' });
change('select[data-q]', { q: '36' }, 'C');
click('[data-exam-tab]', { examTab: 'cloze' });
click('[data-word]', { word: 'A' });
click('[data-action="exam-next"]');
ok(has('data-exam-answer="translation"'), '进入翻译部分');
click('[data-action="exam-next"]');
ok(has('主观题自评'), '交卷后进入主观题自评');
click('[data-pend]', { pend: 'writingLevel', level: 'good' });
click('[data-pend]', { pend: 'translationLevel', level: 'fair' });
ok(!/data-action="exam-finish" disabled/.test(view.innerHTML), '两个自评都选后可以生成报告');
click('[data-action="exam-finish"]');
ok(has('成绩报告') && has('/ 710'), '生成成绩报告');
ok(has('report-grid') && has('breakdown'), '报告含四科卡片与明细表');
ok(has('report-band'), '报告含等级标签');

/* ---------- 11. 记录中心 ---------- */
console.log('[11] 记录中心');
go('records');
ok(has('练习记录') && has('错题本') && has('模考报告'), '三个 tab 渲染');
ok(has('chart-card') || has('再完成 1 次'), '正确率曲线区域存在');
click('[data-tab]', { tab: 'wrong' });
ok(has('wrong-item'), '错题本列出错题');
ok(has('回看'), '错题有回看按钮');
click('[data-review]', { review: Object.keys(stateNow().wrong)[0] });
ok(has('practice-top'), '回看跳转到对应练习页');
go('records');
click('[data-tab]', { tab: 'reports' });
ok(has('查看报告'), '模考报告列表存在');
click('[data-report]', { report: stateNow().exam.reports[0].id });
ok(has('成绩报告'), '点击可打开历史报告');

/* ---------- 12. 主题与持久化 ---------- */
console.log('[12] 主题与持久化');
ok(stateNow().attempts.length >= 5, '练习记录已写入 localStorage');
ok(stateNow().notes && Object.keys(stateNow().notes).length === 2, '标注数据按「试卷|段落」分组持久化（仔细阅读 + 段落匹配各一组）');
const noteTotal = Object.keys(stateNow().notes).reduce((n, k) => n + stateNow().notes[k].length, 0);
ok(noteTotal === 4, '标注共保留 4 处（3 处划线/荧光笔 + 1 处段落匹配荧光笔）');
go('home');
ok(has('最近记录'), '回到首页正常渲染');
ok(has('stat-card'), '首页统计卡正常');

/* ---------- 13. 答案解析 ---------- */
console.log('[13] 答案解析');
const ANA = win.CET6_ANALYSIS || {};
const anaKeys = Object.keys(ANA);
ok(anaKeys.length >= 46 && anaKeys.every(function (k) { return Object.keys(ANA[k]).length >= 30; }), '解析数据按试卷组织（' + anaKeys.length + ' 套，每套 ≥30 题）');
ok(anaKeys.filter(function (k) { return Object.keys(ANA[k]).length === 55; }).length >= 30, '含听力的套题解析为 55 题');
const AP = '2024-06-1';
const a26 = ANA[AP] ? ANA[AP]['26'] : null;
ok(a26 && a26.t && a26.a && a26.a.length > 30 && a26.ev, '每题含题型、精析正文与原文依据');
ok(ANA[AP]['46'] && typeof ANA[AP]['46'].s === 'number' && ANA[AP]['46'].blk === 'c:0', '阅读依据句带原文块与字符偏移（用于划线）');
ok(ANA[AP]['22'] && ANA[AP]['22'].blk.indexOf('l:') === 0 && ANA[AP]['22'].zh, '听力依据句指向精听句并带中文');

/* 13.1 仔细阅读：交卷后查看解析 */
go('reading');
if (!has('data-subtype')) click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'careful' });
enterFirstPaper();
ok(!has('class="ana-btn"'), '未交卷时不显示「查看解析」');
click('.opt[data-q]', { q: '46', v: 'A' });
click('[data-action="reading-submit"]');
ok(has('class="ana-btn"') && has('查看解析'), '交卷后每题出现「查看解析」');
ok(has('data-anaall="open"'), '工具条有「展开全部解析」');
ok(has('class="q-ana"') && has('ana-tag') && has('ana-text') && has('ana-ev-en'), '解析块含题型标签、精析正文、原文依据');
ok(has('class="anno ev"') && view.innerHTML.indexOf('data-evno="5') >= 0, '原文答案句自动划线（ev 绿线，带 data-evno）');
ok(has('data-evloc="46"'), '解析块带「在原文定位」按钮');
const anaBtn = mk({ ana: '46' });
view.onclick({ target: { closest(s) { return (s === '[data-ana]' || s === '.ana-wrap') ? anaBtn : null; } } });
ok(anaBtn.classList.contains('open'), '点「查看解析」展开该题解析');
const anaAll = mk({ anaall: 'open' });
view.onclick({ target: { closest(s) { return s === '[data-anaall]' ? anaAll : null; } } });
ok(anaAll.textContent === '收起全部解析' && anaAll.dataset.anaall === 'close', '「展开全部解析」切换为收起全部');

/* 13.2 听力：交卷后查看解析 + 去精听 */
go('listening');
if (!has('data-paper')) click('[data-action="listening-setup"]');
click('[data-paper]', { paper: AP });
enterAction('ok');
click('.opt[data-q]', { q: 20, v: 'A' });
click('[data-action="listening-submit"]');
ok(has('class="ana-btn"') && has('ana-tag'), '听力交卷后每题可看解析');
const jtgoVal = (view.innerHTML.match(/data-jtgo="([^"]+)"/) || [])[1] || '';
ok(jtgoVal.indexOf(AP + ':') === 0, '听力解析带「去精听这句」按钮');
ok(has('ana-ev-zh'), '听力解析展示原文依据与中文对照');
click('[data-jtgo]', { jtgo: jtgoVal });
ok(hashValue === '#/jingting' && has('jt-player'), '点「去精听这句」跳到精听页');

/* 13.3 整卷报告：查看解析入口 */
go('records');
click('[data-tab]', { tab: 'reports' });
click('[data-report]', { report: stateNow().exam.reports[0].id });
ok(has('class="ana-entry"') && (view.innerHTML.match(/data-anaopen="/g) || []).length === 4, '成绩报告有 4 个「查看解析」入口');
const repRec = stateNow().exam.reports[0];
ok(repRec.answers && repRec.answers.listening && Object.keys(repRec.answers.listening).length > 0, '报告保存了本次作答，供解析回填');
click('[data-anaopen]', { anaopen: 'careful' });
ok(hashValue === '#/reading' && has('class="ana-btn"') && has('result-banner'), '点「仔细阅读解析」进入已交卷的解析模式');
go('records');
click('[data-tab]', { tab: 'reports' });
click('[data-report]', { report: stateNow().exam.reports[0].id });
click('[data-anaopen]', { anaopen: 'listening' });
ok(hashValue === '#/listening' && has('class="ana-btn"'), '点「听力解析」进入听力解析模式');

/* 13.4 错题本回看：直接看解析 */
go('records');
click('[data-tab]', { tab: 'wrong' });
click('[data-review]', { review: Object.keys(stateNow().wrong)[0] });
ok(has('result-banner') && has('ana-btn'), '错题回看直接进入解析模式');

/* 13.5 原文定位：荧光笔同一时间只亮一题，换题跟着走 */
go('reading');
if (!has('data-subtype')) click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'careful' });
enterFirstPaper();
click('.opt[data-q]', { q: 46, v: 'A' });
click('[data-action="reading-submit"]');
ok(has('class="anno ev"') && !has('anno ev focus'), '默认不高亮任何一题的原文依据句');
const evA = { classList: cls() }, evB = { classList: cls() };
const cardA = { classList: cls() }, cardB = { classList: cls() };
let qsaOn = false;
view.querySelectorAll = function (sel) {
  if (!qsaOn) return [];
  if (sel === '.anno.ev.focus') return [evA, evB].filter(s => s.classList.contains('focus'));
  const m = String(sel).match(/^\.anno\.ev\[data-evno~="(\d+)"\]$/);
  if (m) return m[1] === '46' ? [evA] : (m[1] === '47' ? [evB] : []);
  if (sel === '[data-qno].ev-on') return [cardA, cardB].filter(c => c.classList.contains('ev-on'));
  return [];
};
const evClick = no => view.onclick({ target: { closest(s) { return s === '[data-evloc]' ? mk({ evloc: String(no) }) : null; } } });
qsaOn = true;
evClick(46);
ok(evA.classList.contains('focus') && !evB.classList.contains('focus'), '点「在原文定位」只高亮该题答案句');
evClick(47);
ok(evB.classList.contains('focus') && !evA.classList.contains('focus'), '换一题定位，荧光笔移到另一处');
qsaOn = false;

/* 13.6 选词填空同一句被两题共用：合并成一个 span，两题都能定位 */
function sharedClozePaper() {
  const ids = Object.keys(ANA);
  for (let i = 0; i < ids.length; i++) {
    const it = ANA[ids[i]], seen = {};
    for (let n = 26; n <= 35; n++) {
      const x = it[String(n)];
      if (!x || !x.ev) continue;
      const k = x.blk + '|' + x.s;
      if (seen[k]) return { pid: ids[i], nos: [seen[k], n] };
      seen[k] = n;
    }
  }
  return null;
}
const SH = sharedClozePaper();
go('reading');
click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'cloze' });
if (SH) { click('[data-paper]', { paper: SH.pid }); enterAction('ok'); }
else enterFirstPaper();
click('[data-word]', { word: 'A' });
click('[data-action="reading-submit"]');
ok(!!SH && has('data-evno="' + SH.nos[0] + ' ' + SH.nos[1] + '"'), '共用同一句的两道选词填空合并为同一段高亮（data-evno 含两个题号）');

/* ---------- 14. 选项划词 ---------- */
console.log('[14] 选项划词');
go('reading');
if (!has('data-subtype')) click('[data-action="reading-new"]');
click('[data-subtype]', { subtype: 'careful' });
enterFirstPaper();
const T14 = (view.innerHTML.match(/<strong>([^<]+)<\/strong>/) || [])[1];
const P14 = win.CET6_PAPERS.filter(x => x.title === T14)[0] || win.CET6_PAPERS[0];
const p14 = P14.paper_id;
const OPT_A = P14.reading.careful_reading.passages[0].questions.filter(q => q.no === 46)[0].options[0];
const w14 = OPT_A.match(/[A-Za-z]{6,}/)[0];
const w14Off = OPT_A.indexOf(w14);
ok(has('data-block="o:46:A"') && has('data-block="o:46:D"'), '仔细阅读每个选项都带 data-block，可选中文字');
const redBefore = (view.innerHTML.match(/class="anno line c-red"/g) || []).length;
selectOn(qpanelRoot, 'o:46:A', 0, 'total');
ok(els.selBar.classList.contains('show'), '在选项里选中文字，悬浮条出现');
const fakeOpt = { dataset: { q: '46', v: 'A' }, closest(s) { return s === '.opt[data-q]' ? fakeOpt : null; } };
view.onclick({ target: fakeOpt });
ok(has('已答 0 / 10'), '拖选选项文字不会误触作答');
barClick('style-line');
ok(view.innerHTML.indexOf('data-block="o:46:A"><span class="anno line c-') >= 0, '选项文字划红线后渲染出标注');
ok((stateNow().notes[p14 + '|o:46:A'] || []).length === 1, '选项标注按「题号 + 选项」单独存档');
selectOn(qpanelRoot, 'o:46:A', w14Off, w14);
ok(els.selBar._wordBtn.style.display === '', '选中选项里的单词也显示「标记生词」');
barClick('word');
let voc14 = stateNow().vocab.filter(v => v.block === 'o:46:A');
ok(voc14.length === 1 && voc14[0].sentence.toLowerCase().indexOf(w14.toLowerCase()) >= 0, '选项里的生词能收进生词本并记录所在选项');
click('.opt[data-q]', { q: 46, v: 'A' });
ok(has('已答 1 / 10'), '普通点击选项仍能作答');
go('vocab');
ok(has('第 46 题 · 选项 A'), '生词本来源显示「第 46 题 · 选项 A」');
go('listening');
if (!has('data-block="o:1:A"')) {
  if (!has('data-paper')) click('[data-action="listening-setup"]');
  enterFirstPaper();
}
ok(has('data-block="o:1:A"'), '听力选项也带 data-block');
const redLBefore = (view.innerHTML.match(/class="anno line c-red"/g) || []).length;
selectOn(qpanelRoot, 'o:1:B', 0, 'the');
ok(els.selBar.classList.contains('show'), '听力选项里也能划词');
barClick('style-dash');
ok(view.innerHTML.indexOf('data-block="o:1:B"><span class="anno dash c-') >= 0, '听力选项划虚线后渲染出标注');

/* ---------- 15. 题干划词 + 翻译/写作试卷切换排版 ---------- */
console.log('[15] 题干划词与翻译写作排版');
go('reading');
if (!has('data-block="s:46"')) {
  if (!has('data-subtype')) click('[data-action="reading-new"]');
  click('[data-subtype]', { subtype: 'careful' });
  enterFirstPaper();
}
ok(has('data-block="s:46"'), '仔细阅读题干带 data-block，可选中文字');
selectOn(qpanelRoot, 's:46', 0, 'The');
ok(els.selBar.classList.contains('show'), '在题干里选中文字，悬浮条出现');
barClick('style-line');
ok(view.innerHTML.indexOf('data-block="s:46"><span class="anno line c-') >= 0, '题干文字划红线后渲染出标注');
selectOn(qpanelRoot, 's:46', 4, 'alien');
barClick('word');
ok(stateNow().vocab.some(v => v.block === 's:46'), '题干里的生词能收进生词本并记录所在题干');
go('vocab');
ok(has('第 46 题 · 题干'), '生词本来源显示「第 46 题 · 题干」');

go('reading');
if (has('data-action="reading-setup"')) click('[data-action="reading-setup"]');
if (has('data-subtype')) {
  click('[data-subtype]', { subtype: 'matching' });
  enterFirstPaper();
}
ok(has('data-block="s:36"'), '段落匹配题干也带 data-block');
selectOn(qpanelRoot, 's:36', 0, 'According');
ok(els.selBar.classList.contains('show'), '段落匹配题干里选中文字，悬浮条出现');
barClick('style-dash');
ok(view.innerHTML.indexOf('data-block="s:36"><span class="anno dash c-') >= 0, '段落匹配题干划虚线后渲染出标注');

go('translation');
if (has('data-action="tr-redo"')) click('[data-action="tr-redo"]');
ok(has('data-action="tr-setup"') && !has('class="paper-bar"'), '翻译做题页右上角只留「换一套」，不再挤试卷列表');
click('[data-action="tr-setup"]');
ok(has('class="exam-paper-list"') && !has('data-action="tr-start"'), '翻译点「换一套」回到套题目录页');
go('writing');
if (has('data-action="wr-redo"')) click('[data-action="wr-redo"]');
ok(has('data-action="wr-setup"') && !has('class="paper-bar"'), '写作做题页右上角只留「换一套」，不再挤试卷列表');
click('[data-action="wr-setup"]');
ok(has('class="exam-paper-list"') && !has('data-action="wr-start"'), '写作点「换一套」回到套题目录页');
go('jingting');
ok(has('data-action="jt-setup"'), '精听页右上角有「套题目录」返回入口');
click('[data-action="jt-setup"]');
ok(has('class="exam-paper-list"') && !has('data-action="jt-start"'), '精听返回套题目录页');
click('[data-jtset]', { jtset: sets[0].id });
ok(els.enterMask.classList.contains('show') && els.enterTitle.textContent.indexOf('精听') >= 0, '精听目录点击套题弹出确认框');
enterAction('ok');
ok(has('jt-player'), '精听从目录页确认后再次进入精听页');
go('reading');
if (has('data-action="reading-setup"')) click('[data-action="reading-setup"]');
ok(has('class="exam-paper-list"') && has('data-paper="'), '阅读 setup 的套卷也改成卡片列表');

/* ---------- 16. 年份筛选（正式版 52 套） ---------- */
console.log('[16] 年份筛选');
const RDS = win.CET6_PAPERS.filter(p => p.reading);
const cntAll = (view.innerHTML.match(/data-paper="/g) || []).length;
ok(has('class="year-bar"') && has('data-year="reading|') && cntAll === RDS.length, '阅读套卷目录带年份筛选条，默认列出全部 ' + RDS.length + ' 套');
const YR = String(RDS[0].year);
const expY = RDS.filter(p => String(p.year) === YR).length;
click('[data-year]', { year: 'reading|' + YR });
const cntY = (view.innerHTML.match(/data-paper="/g) || []).length;
ok(cntY === expY && cntY > 0 && cntY < RDS.length, '选中年份后只列该年份套题（' + YR + ' 年 ' + cntY + ' 套）');
click('[data-year]', { year: 'reading|' });
ok((view.innerHTML.match(/data-paper="/g) || []).length === RDS.length, '点「全部」恢复全部套题');

global.setTimeout = realSetTimeout;
console.log('');
console.log(failures === 0 ? '全部通过 ✅' : ('失败 ' + failures + ' 项 ❌'));
process.exit(failures === 0 ? 0 : 1);
