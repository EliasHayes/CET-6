/* 六级真题通 · 大学英语六级全题型交互逻辑（52 套真题）
   原生 JS，无依赖，无构建；数据来自 data/papers.js（window.CET6_PAPERS），
   个人记录保存在 localStorage。 */
(function () {
  'use strict';

  /* ================= 数据与常量 ================= */
  var PAPERS = (window.CET6_PAPERS || []).slice().sort(function (a, b) {
    return a.paper_id < b.paper_id ? 1 : -1;
  });
  var PAPER_MAP = {};
  PAPERS.forEach(function (p) { PAPER_MAP[p.paper_id] = p; });
  var RPAPERS = PAPERS.filter(function (p) { return !!p.reading; });
  var LPAPERS = PAPERS.filter(function (p) { return !!p.has_audio; });
  var EPAPERS = PAPERS.filter(function (p) { return !!p.reading && !!p.has_audio; });
  var FIRST_PAPER = (EPAPERS.length ? EPAPERS[0] : PAPERS[0]).paper_id;
  var FIRST_READING = (RPAPERS.length ? RPAPERS[0] : PAPERS[0]).paper_id;
  var UI_YEAR = {};
  function pickList(list, key) {
    var y = UI_YEAR[key];
    return y ? list.filter(function (p) { return String(p.year) === y; }) : list;
  }
  function yearBarHtml(key, list) {
    var ys = [];
    list.forEach(function (p) { var y = String(p.year); if (ys.indexOf(y) < 0) ys.push(y); });
    ys.sort().reverse();
    var cur = UI_YEAR[key] || '';
    var btns = ['<button type="button" class="year-btn' + (cur === '' ? ' active' : '') + '" data-year="' + key + '|">全部</button>'];
    ys.forEach(function (y) {
      btns.push('<button type="button" class="year-btn' + (cur === y ? ' active' : '') + '" data-year="' + key + '|' + y + '">' + y + '</button>');
    });
    return '<div class="year-bar">' + btns.join('') + '</div>';
  }
  function setYear(v) {
    var a = String(v).split('|');
    UI_YEAR[a[0]] = a[1] || '';
  }

  var NAV = [
    { id: 'home', label: '首页', icon: '🏠' },
    { id: 'listening', label: '听力', icon: '🎧' },
    { id: 'jingting', label: '听力精听', icon: '🎵' },
    { id: 'reading', label: '阅读', icon: '📖' },
    { id: 'translation', label: '翻译', icon: '🔤' },
    { id: 'writing', label: '写作', icon: '✍️' },
    { id: 'exam', label: '整卷模拟', icon: '⏱️' },
    { id: 'records', label: '记录中心', icon: '📊' },
    { id: 'vocab', label: '生词本', icon: '📕' }
  ];
  var MOBILE_PRIMARY = { home: 1, listening: 1, reading: 1, exam: 1 };
  var MOBILE_TABS = [
    { id: 'home', label: '首页', icon: NAV[0].icon },
    { id: 'listening', label: '听力', icon: NAV[1].icon },
    { id: 'reading', label: '阅读', icon: NAV[3].icon },
    { id: 'exam', label: '模考', icon: NAV[6].icon }
  ];
  var MOBILE_MORE = NAV.filter(function (n) { return !MOBILE_PRIMARY[n.id]; });

  var SUBTYPES = {
    cloze: { name: '选词填空', short: 'Section A', desc: '15 选 10，考查词汇、搭配与上下文', count: 10 },
    matching: { name: '段落匹配', short: 'Section B', desc: '长篇阅读，10 道信息段落匹配', count: 10 },
    careful: { name: '仔细阅读', short: 'Section C', desc: '2 篇文章 × 5 道单项选择', count: 10 }
  };
  var SUBTYPE_KEYS = ['cloze', 'matching', 'careful'];

  var PART_NAME = { writing: '写作', listening: '听力', reading: '阅读', translation: '翻译' };
  var EXAM_PARTS = [
    { id: 'writing', name: '写作', time: 30 * 60 },
    { id: 'listening', name: '听力', time: 30 * 60 },
    { id: 'reading', name: '阅读', time: 40 * 60 },
    { id: 'translation', name: '翻译', time: 30 * 60 }
  ];

  var SELF_LEVELS = {
    translation: [
      { id: 'excellent', name: '优', band: '13–15 分', score: 14, desc: '信息完整，句式有变化，基本无语法错误' },
      { id: 'good', name: '良', band: '10–12 分', score: 11, desc: '信息基本完整，偶有语法或用词错误' },
      { id: 'fair', name: '中', band: '7–9 分', score: 8, desc: '能译出大意，错误较多但不影响理解' },
      { id: 'poor', name: '差', band: '4–6 分', score: 5, desc: '只译出零散词句，理解困难' }
    ],
    writing: [
      { id: 'excellent', name: '优', band: '14 分', score: 14, desc: '切题，结构清晰，语言丰富，少量错误' },
      { id: 'good', name: '良', band: '11 分', score: 11, desc: '切题，结构基本完整，语言较通顺' },
      { id: 'fair', name: '中', band: '8 分', score: 8, desc: '基本切题，结构欠完整，语言错误较多' },
      { id: 'poor', name: '差', band: '5 分', score: 5, desc: '偏题或语言支离破碎' }
    ]
  };
  var LEVEL_NAME = { excellent: '优', good: '良', fair: '中', poor: '差' };
  var LEVEL_RATIO = { excellent: 0.9, good: 0.75, fair: 0.6, poor: 0.45 };
  function fmtSpeed(bps) {
    var n = Number(bps) || 0;
    if (n >= 1024 * 1024) return (n / 1024 / 1024).toFixed(1) + ' MB/s';
    return Math.max(0, Math.round(n / 1024)) + ' KB/s';
  }

  /* ================= 状态 ================= */
  var STORE_KEY = 'cet6.full.v2';

  function defaultState() {
    return { attempts: [], wrong: {}, selfEval: {}, exam: { active: null, reports: [] }, theme: 'light', notes: {}, vocab: [], jtPos: {} };
  }

  var state = (function () {
    try {
      var raw = localStorage.getItem(STORE_KEY);
      if (!raw) return defaultState();
      var s = JSON.parse(raw);
      var d = defaultState();
      Object.keys(d).forEach(function (k) { if (s[k] === undefined) s[k] = d[k]; });
      return s;
    } catch (e) {
      return defaultState();
    }
  })();

  function save() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* ignore */ }
    if (!syncApplying) scheduleAutoSync();
  }

  var UI = {
    reading: { subtype: 'cloze', paperId: FIRST_PAPER, phase: 'setup', answers: {}, submitted: false, startedAt: 0, elapsed: 0, activeBlank: null, result: null, scrollTo: null },
    listening: { paperId: FIRST_PAPER, phase: 'setup', answers: {}, submitted: false, startedAt: 0, elapsed: 0, result: null, scrollTo: null },
    translation: { paperId: FIRST_PAPER, phase: 'setup', text: '', submitted: false, startedAt: 0, elapsed: 0 },
    writing: { paperId: FIRST_PAPER, phase: 'setup', text: '', submitted: false, startedAt: 0, elapsed: 0 },
    exam: { phase: 'setup', tab: 'cloze', reportId: null, pending: null, paperId: FIRST_PAPER },
    records: { tab: 'history', filter: 'all' },
    jt: { phase: 'setup', paperId: (window.CET6_JINGTING && window.CET6_JINGTING[0] ? window.CET6_JINGTING[0].id : ''), mask: false, zh: true, loop: false, pauseEnd: false, speed: 1, follow: true, revealed: {}, openYears: {}, panelOpen: false },
    vocab: { filter: 'all', open: {}, group: 'all', openGroups: {} },
    anaOpen: {},
    selStyle: 'line',
    selColor: 'red'
  };

  /* ================= 工具 ================= */
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function pad2(n) { return n < 10 ? '0' + n : '' + n; }
  function fmtClock(sec) {
    if (!isFinite(sec)) sec = 0;
    sec = Math.max(0, Math.floor(sec));
    return pad2(Math.floor(sec / 60)) + ':' + pad2(sec % 60);
  }
  function fmtDate(ts) {
    var d = new Date(ts);
    return pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes());
  }
  function fmtAgo(ts) {
    var s = Math.floor((Date.now() - ts) / 1000);
    if (s < 60) return '刚刚';
    if (s < 3600) return Math.floor(s / 60) + ' 分钟前';
    if (s < 86400) return Math.floor(s / 3600) + ' 小时前';
    return Math.floor(s / 86400) + ' 天前';
  }
  function wordCount(t) {
    var m = String(t || '').trim().match(/[A-Za-z0-9'’\-]+/g);
    return m ? m.length : 0;
  }
  function pct(a, b) { return b ? Math.round(a / b * 100) : 0; }
  function greet() {
    var h = new Date().getHours();
    if (h < 6) return '夜深了';
    if (h < 11) return '早上好';
    if (h < 14) return '中午好';
    if (h < 18) return '下午好';
    return '晚上好';
  }

  var toastTimer = null;
  function toast(msg) {
    var t = document.getElementById('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove('show'); }, 1900);
  }

  var ticker = null;
  function stopTicker() { if (ticker) { clearInterval(ticker); ticker = null; } }
  function startTicker(fn) { stopTicker(); ticker = setInterval(fn, 500); }

  /* ================= 记录读写 ================= */
  function addAttempt(a) {
    a.id = 'a' + Date.now() + Math.floor(Math.random() * 1000);
    a.ts = a.ts || Date.now();
    state.attempts.push(a);
    if (state.attempts.length > 300) state.attempts = state.attempts.slice(-300);
    save();
  }
  function wrongKey(paperId, module, no) { return paperId + '|' + module + '|' + no; }
  function recordWrong(paperId, module, no, my, answer, text, subtype) {
    state.wrong[wrongKey(paperId, module, no)] = {
      paperId: paperId, module: module, subtype: subtype || '', no: no,
      my: my, answer: answer, text: text || '', ts: Date.now()
    };
  }
  function clearWrong(paperId, module, no) { delete state.wrong[wrongKey(paperId, module, no)]; }

  function computeStats() {
    var st = {
      listening: { n: 0, correct: 0, total: 0 },
      reading: { n: 0, correct: 0, total: 0 },
      translation: 0, writing: 0, exams: 0,
      wrong: Object.keys(state.wrong).length
    };
    state.attempts.forEach(function (a) {
      if (a.type === 'listening' && typeof a.correct === 'number') { st.listening.n++; st.listening.correct += a.correct; st.listening.total += a.total; }
      if (a.type === 'reading' && typeof a.correct === 'number') { st.reading.n++; st.reading.correct += a.correct; st.reading.total += a.total; }
      if (a.type === 'translation') st.translation++;
      if (a.type === 'writing') st.writing++;
      if (a.type === 'exam') st.exams++;
    });
    return st;
  }

  function attemptTitle(a) {
    if (a.type === 'listening') return '听力 · 25 题';
    if (a.type === 'reading') return '阅读 · ' + (SUBTYPES[a.subtype] ? SUBTYPES[a.subtype].name : '');
    if (a.type === 'translation') return '翻译 · 自评 ' + (LEVEL_NAME[a.level] || '');
    if (a.type === 'writing') return '写作 · 自评 ' + (LEVEL_NAME[a.level] || '');
    if (a.type === 'exam') return '整卷模拟';
    return a.type;
  }
  function attemptScore(a) {
    if (a.type === 'exam') return a.score + ' / 710';
    if (a.type === 'translation' || a.type === 'writing') return LEVEL_NAME[a.level] || '';
    return a.correct + ' / ' + a.total;
  }
  function attemptPill(a) {
    if (a.type === 'listening') return 'blue';
    if (a.type === 'reading') return 'green';
    if (a.type === 'translation') return 'amber';
    if (a.type === 'writing') return 'purple';
    return 'gray';
  }

  /* ================= 路由 ================= */
  function route() {
    var h = (location.hash || '#/home').replace(/^#\/?/, '').split('/')[0];
    return NAV.some(function (n) { return n.id === h; }) ? h : 'home';
  }

  function render(keepScroll) {
    var y = window.scrollY || 0;
    var r = route();
    renderNav(r);
    stopTicker();
    var view = document.getElementById('view');
    view.onclick = null; view.onchange = null; view.oninput = null;
    jtKeyHandler = null;
    if (r === 'home') renderHome(view);
    else if (r === 'reading') renderReading(view);
    else if (r === 'listening') renderListening(view);
    else if (r === 'translation') renderTranslation(view);
    else if (r === 'writing') renderWriting(view);
    else if (r === 'exam') renderExam(view);
    else if (r === 'records') renderRecords(view);
    else if (r === 'jingting') renderJingting(view);
    else renderVocab(view);
    if (keepScroll) window.scrollTo(0, y); else window.scrollTo(0, 0);
  }

  function renderNav(active) {
    var nav = document.getElementById('nav');
    nav.innerHTML = NAV.map(function (n) {
      return '<a class="nav-item' + (n.id === active ? ' active' : '') + '" href="#/' + n.id + '">' +
        '<span class="ico">' + n.icon + '</span>' + n.label + '</a>';
    }).join('');

    /* 手机端底部标签栏 + 「更多」面板：桌面端不显示这些节点 */
    var mobileTab = document.getElementById('mobileTab');
    if (mobileTab) {
      var moreActive = !MOBILE_PRIMARY[active];
      mobileTab.innerHTML = MOBILE_TABS.map(function (t) {
        return '<a class="mobile-tab-item' + (t.id === active ? ' active' : '') + '" href="#/' + t.id + '">' +
          '<span class="mobile-tab-ico">' + t.icon + '</span><span>' + t.label + '</span></a>';
      }).join('') +
        '<button type="button" class="mobile-tab-item' + (moreActive ? ' active' : '') + '" data-more-open="1" aria-label="打开更多功能">' +
          '<span class="mobile-tab-ico">⋯</span><span>更多</span></button>';
    }
    var moreLinks = document.getElementById('mobileMoreLinks');
    if (moreLinks) {
      moreLinks.innerHTML = MOBILE_MORE.map(function (n) {
        var desc = { jingting: '逐句精听 · 30 套音频', translation: '汉译英 · 对照参考译文', writing: '范文对照 · 自评', records: '成绩 · 错题 · 模考报告', vocab: '阅读生词自动收录' }[n.id] || '';
        return '<a class="mobile-sheet-link' + (n.id === active ? ' active' : '') + '" href="#/' + n.id + '">' +
          '<span class="mobile-sheet-ico">' + n.icon + '</span>' +
          '<span class="mobile-sheet-text"><strong>' + n.label + '</strong><small>' + desc + '</small></span>' +
          '<span class="mobile-sheet-arrow">›</span></a>';
      }).join('');
    }
  }

  function toggleMoreSheet(open) {
    var sheet = document.getElementById('mobileMore');
    if (!sheet) return;
    var mask = document.getElementById('mobileSheetMask');
    sheet.classList.toggle('open', !!open);
    sheet.setAttribute('aria-hidden', open ? 'false' : 'true');
    if (mask) mask.classList.toggle('show', !!open);
    if (document.body) document.body.classList.toggle('sheet-open', !!open);
  }

  var enterConfirmAction = null;
  var enterReturnFocus = null;

  /* 点击套卷卡片后先确认，避免误触直接开始；确认后才真正进入做题页。 */
  function openEnterConfirm(opts) {
    opts = opts || {};
    var mask = document.getElementById('enterMask');
    if (!mask) {
      if (opts.onConfirm) opts.onConfirm();
      return;
    }
    enterConfirmAction = opts.onConfirm || null;
    enterReturnFocus = (document.activeElement && document.activeElement.focus) ? document.activeElement : null;
    var title = document.getElementById('enterTitle');
    var desc = document.getElementById('enterDesc');
    var hint = document.getElementById('enterHint');
    var icon = document.getElementById('enterIcon');
    var okBtn = document.getElementById('enterOk');
    if (title) title.textContent = opts.title || '进入练习？';
    if (desc) desc.textContent = opts.desc || '';
    if (hint) hint.textContent = opts.hint || '';
    if (icon) icon.textContent = opts.icon || '▶';
    if (okBtn) okBtn.textContent = opts.confirmLabel || '确认进入';
    mask.classList.add('show');
    mask.setAttribute('aria-hidden', 'false');
    if (document.body) {
      document.body.classList.add('enter-open');
      document.body.classList.toggle('sheet-open', false);
    }
    var sheet = document.getElementById('mobileMore');
    if (sheet) sheet.classList.remove('open');
    var sheetMask = document.getElementById('mobileSheetMask');
    if (sheetMask) sheetMask.classList.remove('show');
    if (okBtn && okBtn.focus) {
      setTimeout(function () {
        if (!mask.classList.contains('show')) return;
        try { okBtn.focus({ preventScroll: true }); } catch (e) { try { okBtn.focus(); } catch (e2) { /* ignore */ } }
      }, 20);
    }
  }

  function closeEnterDialog(confirmed) {
    var mask = document.getElementById('enterMask');
    if (!mask || !mask.classList.contains('show')) {
      enterConfirmAction = null;
      return;
    }
    var action = enterConfirmAction;
    enterConfirmAction = null;
    mask.classList.remove('show');
    mask.setAttribute('aria-hidden', 'true');
    if (document.body) document.body.classList.remove('enter-open');
    if (!confirmed && enterReturnFocus && enterReturnFocus.focus) {
      try { enterReturnFocus.focus({ preventScroll: true }); } catch (e) { /* ignore */ }
    }
    enterReturnFocus = null;
    if (confirmed && action) action();
  }

  function initEnterDialog() {
    var mask = document.getElementById('enterMask');
    if (!mask) return;
    mask.addEventListener('click', function (e) {
      if (e.target === mask) { closeEnterDialog(false); return; }
      var btn = e.target && e.target.closest ? e.target.closest('[data-enter]') : null;
      if (!btn) return;
      closeEnterDialog(btn.dataset.enter === 'ok');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && enterConfirmAction && mask.classList.contains('show')) {
        if (e.preventDefault) e.preventDefault();
        closeEnterDialog(false);
      }
      if (e.key === 'Escape' && updatePhase !== 'installing') {
        var um = document.getElementById('updateMask');
        if (um && um.classList.contains('show')) {
          if (e.preventDefault) e.preventDefault();
          hideUpdateDialog();
        }
      }
      if (e.key === 'Escape' && !syncBusy) {
        var sm = document.getElementById('syncMask');
        if (sm && sm.classList.contains('show')) {
          if (e.preventDefault) e.preventDefault();
          closeSyncDialog();
        }
      }
    });
  }

  /* ================= 应用内更新 ================= */
  var APP_VERSION = '2.3.6';
  var currentUpdateInfo = null;
  var updateBusy = false;
  var updateReady = false;
  var updateChecking = false;
  var updatePhase = 'idle';
  var updateLastMessage = '';
  var updateLastProgress = { percent: 0, received: 0, total: 0, speed: 0, threads: 0 };
  var updateListenerBound = false;
  var UPDATE_PREFS_KEY = 'cet6.update.v1';
  var AUTO_CHECK_FIRST_DELAY = 2500;             /* 启动后 2.5 秒自动检查一次 */
  var AUTO_CHECK_INTERVAL = 3 * 60 * 60 * 1000;  /* 之后每 3 小时自动检查 */
  var AUTO_CHECK_RETRY = 15 * 60 * 1000;         /* 自动检查失败后 15 分钟重试 */
  var AUTO_CHECK_RESUME_GAP = 30 * 60 * 1000;    /* 切回前台且距上次检查超过 30 分钟时补查 */
  var autoCheckTimer = null;

  function loadUpdatePrefs() {
    try { return JSON.parse(localStorage.getItem(UPDATE_PREFS_KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function patchUpdatePrefs(patch) {
    var p = loadUpdatePrefs();
    Object.keys(patch || {}).forEach(function (k) { p[k] = patch[k]; });
    try { localStorage.setItem(UPDATE_PREFS_KEY, JSON.stringify(p)); } catch (e) { /* ignore */ }
    return p;
  }
  function autoUpdateSupported() {
    if (window.__CET6_NO_AUTO_UPDATE) return false;
    if (window.CET6_UPDATE && typeof window.CET6_UPDATE.check === 'function') return true;
    if (androidUpdater()) return true;
    return !!(window.location && /^https?:$/i.test(window.location.protocol || ''));
  }
  function clearAutoCheck() { if (autoCheckTimer) { clearTimeout(autoCheckTimer); autoCheckTimer = null; } }
  function scheduleAutoCheck(delay) {
    if (!autoUpdateSupported()) return;
    clearAutoCheck();
    autoCheckTimer = setTimeout(function () {
      autoCheckTimer = null;
      autoCheckTick();
    }, Math.max(0, Number(delay) || 0));
  }
  function autoCheckTick() {
    if (!autoUpdateSupported()) return;
    if (updateBusy || updateReady || updateChecking) { scheduleAutoCheck(AUTO_CHECK_RETRY); return; }
    var hidden = false;
    try { hidden = !!(typeof document !== 'undefined' && document.hidden); } catch (e) { /* ignore */ }
    if (hidden) { scheduleAutoCheck(AUTO_CHECK_RETRY); return; }
    requestUpdateCheck({ auto: true });
  }
  function initAutoUpdate() {
    if (!autoUpdateSupported()) return;
    scheduleAutoCheck(AUTO_CHECK_FIRST_DELAY);
    if (document.addEventListener) {
      document.addEventListener('visibilitychange', function () {
        if (document.hidden || updateBusy || updateReady || updateChecking) return;
        var last = Number(loadUpdatePrefs().lastCheck) || 0;
        if (Date.now() - last >= AUTO_CHECK_RESUME_GAP) scheduleAutoCheck(800);
      });
    }
    window.addEventListener('online', function () {
      if (updateBusy || updateReady || updateChecking) return;
      if (currentUpdateInfo && currentUpdateInfo.available) return;
      var last = Number(loadUpdatePrefs().lastCheck) || 0;
      if (Date.now() - last >= AUTO_CHECK_RETRY) scheduleAutoCheck(1000);
    });
  }

  function cmpVersion(a, b) {
    var pa = String(a || '0').replace(/^v/i, '').split('.'), pb = String(b || '0').replace(/^v/i, '').split('.');
    var n = Math.max(pa.length, pb.length);
    for (var i = 0; i < n; i++) {
      var x = parseInt(pa[i] || '0', 10) || 0, y = parseInt(pb[i] || '0', 10) || 0;
      if (x !== y) return x > y ? 1 : -1;
    }
    return 0;
  }
  function fmtMB(bytes) { return (Number(bytes || 0) / 1024 / 1024).toFixed(1); }
  function androidUpdater() {
    if (window.Capacitor && typeof window.Capacitor.getPlatform === 'function' && window.Capacitor.getPlatform() === 'android' &&
        window.Capacitor.Plugins && window.Capacitor.Plugins.AppUpdater) {
      return window.Capacitor.Plugins.AppUpdater;
    }
    return null;
  }

  function setUpdateEntryText(text) {
    var btn = document.getElementById('updateBtn');
    if (btn) btn.textContent = text;
    var sub = document.getElementById('mobileUpdateSub');
    if (sub) sub.textContent = text === '⟳ 检查更新' ? ('当前版本 v' + APP_VERSION) : text;
  }

  function setUpdateProgress(percent, text, isError) {
    var box = document.getElementById('updateProgress');
    var bar = document.getElementById('updateProgressBar');
    var label = document.getElementById('updateProgressText');
    if (!box) return;
    box.classList.add('show');
    box.classList.toggle('error', !!isError);
    if (bar) bar.style.width = Math.max(0, Math.min(100, Number(percent) || 0)) + '%';
    if (label) label.textContent = text || '';
  }

  function hideUpdateDialog() {
    if (updateBusy && updatePhase === 'installing') return;
    var mask = document.getElementById('updateMask');
    if (!mask) return;
    /* 用户在「有新版本」弹窗点了稍后 / 关闭：记住这个版本，自动检查不再反复弹窗，手动检查仍可打开 */
    if (updatePhase === 'available' && currentUpdateInfo && currentUpdateInfo.available) {
      patchUpdatePrefs({ dismissedVersion: String(currentUpdateInfo.latest || '').replace(/^v/i, '') });
      refreshUpdateEntry();
    }
    mask.classList.remove('show');
    mask.setAttribute('aria-hidden', 'true');
    if (document.body) document.body.classList.remove('enter-open');
  }

  function updateProgressText(p) {
    var percent = Number(p.percent) || 0;
    var detail = (p.total ? ('（' + fmtMB(p.received) + ' / ' + fmtMB(p.total) + ' MB）') : '');
    var extra = '';
    if (p.threads && Number(p.threads) > 1) extra += ' · ' + p.threads + ' 连接';
    if (p.speed) extra += ' · ' + fmtSpeed(p.speed);
    return '正在下载更新包… ' + percent + '%' + detail + extra;
  }

  function refreshUpdateEntry() {
    if (updateBusy) setUpdateEntryText(updatePhase === 'installing' ? '正在安装更新…' : ('⬇ 下载中 ' + (updateLastProgress.percent || 0) + '%'));
    else if (updateReady) setUpdateEntryText('⬆ 安装更新');
    else if (currentUpdateInfo && currentUpdateInfo.available && currentUpdateInfo.latest) {
      setUpdateEntryText('⬆ 新版本 v' + String(currentUpdateInfo.latest).replace(/^v/i, ''));
    } else setUpdateEntryText('⟳ 检查更新');
  }

  function renderUpdateDialog() {
    var info = currentUpdateInfo;
    if (!info) return;
    var mask = document.getElementById('updateMask');
    if (!mask) { toast('发现新版本 v' + info.latest + '，请前往 Releases 下载'); return; }
    var title = document.getElementById('updateTitle');
    var desc = document.getElementById('updateDesc');
    var notes = document.getElementById('updateNotes');
    var progress = document.getElementById('updateProgress');
    var cancel = document.getElementById('updateCancel');
    var go = document.getElementById('updateGo');
    var icon = document.getElementById('updateIcon');
    if (title) title.textContent = '发现新版本 v' + info.latest;
    if (desc) desc.textContent = '当前版本 v' + (info.current || APP_VERSION) + ' → 最新版本 v' + info.latest + (info.size ? ' · 更新包 ' + fmtMB(info.size) + ' MB' : '');
    if (notes) {
      var list = Array.isArray(info.notes) ? info.notes : (info.notes ? String(info.notes).split(/\r?\n/).filter(function (s) { return s.trim(); }) : []);
      notes.innerHTML = list.slice(0, 8).map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('');
    }
    if (icon) icon.textContent = (updatePhase === 'ready' && updateReady && !updateLastMessage) ? '✓' : '⬆';
    if (progress) progress.classList.remove('error');
    var bar = document.getElementById('updateProgressBar');
    if (bar) bar.style.width = '0%';
    if (updatePhase === 'installing') {
      if (cancel) { cancel.disabled = true; cancel.style.display = ''; cancel.textContent = '请稍候'; }
      if (go) { go.disabled = true; go.style.display = 'none'; }
      setUpdateProgress(100, updateLastMessage || '正在启动安装程序…');
    } else if (updateBusy && updatePhase === 'downloading') {
      if (cancel) { cancel.disabled = false; cancel.style.display = ''; cancel.textContent = '后台下载'; }
      if (go) { go.disabled = true; go.style.display = ''; go.textContent = '下载中…'; }
      if (updateLastProgress.received) setUpdateProgress(updateLastProgress.percent, updateProgressText(updateLastProgress));
      else setUpdateProgress(0, '准备下载更新包…');
    } else if (updateReady) {
      if (cancel) { cancel.disabled = false; cancel.style.display = ''; cancel.textContent = '稍后'; }
      if (go) { go.disabled = false; go.style.display = ''; go.textContent = '安装并重启'; }
      setUpdateProgress(100, updateLastMessage || '下载完成并通过校验，点击「安装并重启」完成更新');
    } else if (updatePhase === 'dryrun') {
      if (cancel) { cancel.disabled = false; cancel.textContent = '关闭'; }
      if (go) go.style.display = 'none';
      setUpdateProgress(100, updateLastMessage || '已完成下载与 SHA-256 校验（测试模式，未启动安装程序）');
    } else if (updatePhase === 'installed') {
      if (cancel) { cancel.disabled = true; cancel.textContent = '请稍候'; }
      if (go) go.style.display = 'none';
      setUpdateProgress(100, '下载完成，正在启动安装程序…');
    } else if (updatePhase === 'error') {
      if (cancel) { cancel.disabled = false; cancel.textContent = '关闭'; }
      if (go) { go.disabled = false; go.style.display = ''; go.textContent = '重试'; }
      setUpdateProgress(0, updateLastMessage || '更新失败，请稍后重试', true);
    } else {
      if (progress) progress.classList.remove('show');
      if (cancel) { cancel.disabled = false; cancel.style.display = ''; cancel.textContent = '稍后'; }
      if (go) { go.disabled = false; go.style.display = ''; go.textContent = info.web ? '立即更新' : '后台下载更新'; }
    }
    mask.classList.add('show');
    mask.setAttribute('aria-hidden', 'false');
    if (document.body) document.body.classList.add('enter-open');
    if (go && go.focus) setTimeout(function () { if (mask.classList.contains('show') && !updateBusy) { try { go.focus({ preventScroll: true }); } catch (e) { /* ignore */ } } }, 20);
  }

  function showUpdateDialog(info) {
    currentUpdateInfo = info;
    updateBusy = false;
    updateReady = false;
    updateChecking = false;
    updatePhase = 'available';
    updateLastMessage = '';
    updateLastProgress = { percent: 0, received: 0, total: 0, speed: 0, threads: 0 };
    renderUpdateDialog();
  }

  function markUpdateError(message, openDialog) {
    updateBusy = false;
    updateReady = false;
    updatePhase = 'error';
    updateLastMessage = message || '更新失败，请稍后重试';
    setUpdateEntryText('⟳ 检查更新');
    var mask = document.getElementById('updateMask');
    if (openDialog === true || (mask && mask.classList.contains('show'))) renderUpdateDialog();
  }

  function updateProgressFromNative(p) {
    if (!p) return;
    if (p.verifying) {
      updateLastProgress.percent = 100;
      if (document.getElementById('updateMask') && document.getElementById('updateMask').classList.contains('show')) {
        setUpdateProgress(100, '下载完成，正在校验安装包…');
      }
      return;
    }
    var percent = Number(p.percent) || 0;
    updateLastProgress = { percent: percent, received: p.received || 0, total: p.total || 0, speed: p.speed || 0, threads: p.threads || 1 };
    if (!updateBusy) return;
    setUpdateEntryText('⬇ 下载中 ' + percent + '%');
    var mask = document.getElementById('updateMask');
    if (mask && mask.classList.contains('show')) setUpdateProgress(percent, updateProgressText(updateLastProgress));
  }

  function applyWebUpdate() {
    setUpdateProgress(100, '正在应用更新并刷新页面…');
    var reload = function () { location.reload(); };
    var clearCache = (window.caches && caches.keys) ? caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k.indexOf('cet6-pwa-') === 0; }).map(function (k) { return caches.delete(k); }));
    }).catch(function () {}) : Promise.resolve();
    clearCache.then(function () {
      if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) {
        return navigator.serviceWorker.getRegistration().then(function (reg) { return reg ? reg.unregister() : null; }).catch(function () {});
      }
    }).then(reload, reload);
  }

  function confirmUpdateDownload() {
    if (!currentUpdateInfo) return;
    if (updateReady) { installUpdateNow(); return; }
    if (updateBusy) return;
    var info = currentUpdateInfo;
    if (info.web) {
      updateBusy = true;
      updatePhase = 'downloading';
      setUpdateProgress(0, '正在应用更新…');
      applyWebUpdate();
      return;
    }
    updateBusy = true;
    updateReady = false;
    updatePhase = 'downloading';
    updateLastMessage = '';
    updateLastProgress = { percent: 0, received: 0, total: 0, speed: 0, threads: 0 };
    var cancel = document.getElementById('updateCancel');
    var go = document.getElementById('updateGo');
    if (cancel) { cancel.disabled = false; cancel.style.display = ''; cancel.textContent = '后台下载'; }
    if (go) { go.disabled = true; go.style.display = ''; go.textContent = '下载中…'; }
    setUpdateProgress(0, '准备下载更新包…');
    setUpdateEntryText('⬇ 下载中 0%');
    hideUpdateDialog();
    toast('更新将在后台下载，可继续使用');
    var done = function (res) {
      if (!res || !res.ok) {
        markUpdateError(res && res.error, false);
        toast('更新下载失败：' + ((res && res.error) || '未知错误') + '，重试可继续');
        return;
      }
      if (res.dryRun) {
        updateBusy = false;
        updateReady = false;
        updatePhase = 'dryrun';
        updateLastMessage = '已完成下载与 SHA-256 校验（测试模式，未启动安装程序）';
        refreshUpdateEntry();
        var mask0 = document.getElementById('updateMask');
        if (mask0 && mask0.classList.contains('show')) renderUpdateDialog();
        return;
      }
      if (res.needsPermission) {
        updateBusy = false;
        updateReady = true;
        updatePhase = 'ready';
        updateLastMessage = '需要允许「六级真题通」安装未知应用：请在系统设置中打开该权限，返回后再次点击「安装并重启」。';
        refreshUpdateEntry();
        var mask1 = document.getElementById('updateMask');
        if (mask1 && mask1.classList.contains('show')) renderUpdateDialog();
        return;
      }
      if (res.installReady || res.downloaded) {
        updateBusy = false;
        updateReady = true;
        updatePhase = 'ready';
        updateLastMessage = '';
        updateLastProgress.percent = 100;
        refreshUpdateEntry();
        var mask2 = document.getElementById('updateMask');
        if (mask2 && mask2.classList.contains('show')) renderUpdateDialog();
        else {
          toast('更新 v' + (info.latest || '') + ' 已下载完成，点击「安装更新」安装');
        }
        return;
      }
      if (res.installing) {
        updateBusy = false;
        updateReady = false;
        updatePhase = 'installed';
        refreshUpdateEntry();
        var mask3 = document.getElementById('updateMask');
        if (mask3 && mask3.classList.contains('show')) renderUpdateDialog();
        return;
      }
      updateBusy = false;
      updatePhase = 'error';
      updateLastMessage = '更新流程返回了未知状态';
      refreshUpdateEntry();
    };
    var fail = function (err) {
      var msg = err && err.message ? err.message : String(err || '更新失败');
      markUpdateError(msg, false);
      toast('更新下载失败：' + msg + '，重试可继续');
    };
    if (window.CET6_UPDATE && typeof window.CET6_UPDATE.downloadAndInstall === 'function') {
      window.CET6_UPDATE.downloadAndInstall({ deferInstall: true }).then(done, fail);
      return;
    }
    var nativeUpdater = androidUpdater();
    if (nativeUpdater) {
      nativeUpdater.downloadAndInstall({ deferInstall: true }).then(done, fail);
      return;
    }
    fail(new Error('当前环境不支持自动更新'));
  }

  function installUpdateNow() {
    if (updateBusy || !updateReady || !currentUpdateInfo) return;
    updateBusy = true;
    updatePhase = 'installing';
    updateLastMessage = '';
    refreshUpdateEntry();
    var mask = document.getElementById('updateMask');
    if (mask && mask.classList.contains('show')) renderUpdateDialog();
    var done = function (res) {
      if (!res || !res.ok) {
        updateBusy = false;
        updatePhase = 'ready';
        updateReady = true;
        if (res && res.needsPermission) {
          updateLastMessage = '需要允许「六级真题通」安装未知应用：请在系统设置中打开该权限，返回后再次点击「安装并重启」。';
        } else {
          updateLastMessage = (res && res.error) || '启动安装程序失败，请重试';
        }
        refreshUpdateEntry();
        var m1 = document.getElementById('updateMask');
        if (m1 && m1.classList.contains('show')) renderUpdateDialog();
        return;
      }
      if (res.dryRun) {
        updateBusy = false;
        updateReady = false;
        updatePhase = 'dryrun';
        updateLastMessage = '已完成下载与 SHA-256 校验（测试模式，未启动安装程序）';
        refreshUpdateEntry();
        return;
      }
      updateBusy = false;
      updateReady = true;
      updatePhase = 'ready';
      updateLastMessage = '已启动安装程序，完成后会自动重启；如未弹出，可再次点击「安装并重启」。';
      refreshUpdateEntry();
      var m2 = document.getElementById('updateMask');
      if (m2 && m2.classList.contains('show')) renderUpdateDialog();
    };
    var fail = function (err) {
      updateBusy = false;
      updatePhase = 'ready';
      updateReady = true;
      updateLastMessage = err && err.message ? err.message : '启动安装程序失败，请重试';
      refreshUpdateEntry();
      var m = document.getElementById('updateMask');
      if (m && m.classList.contains('show')) renderUpdateDialog();
    };
    if (window.CET6_UPDATE && typeof window.CET6_UPDATE.installReady === 'function') {
      window.CET6_UPDATE.installReady().then(done, fail);
      return;
    }
    var nativeUpdater = androidUpdater();
    if (nativeUpdater && typeof nativeUpdater.installDownloaded === 'function') {
      nativeUpdater.installDownloaded().then(done, fail);
      return;
    }
    fail(new Error('当前环境不支持后台安装，请重新检查更新'));
  }

  function handleUpdateCheckResult(res, opts) {
    var auto = !!(opts && opts.auto);
    updateChecking = false;
    if (updateBusy || updateReady) {
      if (auto) scheduleAutoCheck(AUTO_CHECK_INTERVAL);
      return;
    }
    if (!res || !res.ok) {
      var errMsg = (res && res.error) || '网络异常';
      if (auto) {
        patchUpdatePrefs({ lastCheck: Date.now(), lastError: errMsg });
        refreshUpdateEntry();
        scheduleAutoCheck(AUTO_CHECK_RETRY);
        return;
      }
      setUpdateEntryText('⟳ 检查更新');
      toast('检查更新失败：' + errMsg);
      return;
    }
    var latest = String(res.latest || '').replace(/^v/i, '');
    patchUpdatePrefs({ lastCheck: Date.now(), lastError: '' });
    if (!res.available) {
      currentUpdateInfo = null;
      refreshUpdateEntry();
      if (!auto) toast('当前已是最新版本 v' + (res.current || APP_VERSION));
      scheduleAutoCheck(AUTO_CHECK_INTERVAL);
      return;
    }
    if (res.unsupportedPlatform) {
      if (!auto) toast('发现新版本 v' + res.latest + '，当前平台请前往 GitHub Releases 下载');
      scheduleAutoCheck(AUTO_CHECK_INTERVAL);
      return;
    }
    if (auto && loadUpdatePrefs().dismissedVersion === latest) {
      /* 该版本已点过「稍后」：不重复弹窗，入口保持「⬆ 新版本」提示，点一下即可重新打开 */
      currentUpdateInfo = res;
      updatePhase = 'available';
      refreshUpdateEntry();
      scheduleAutoCheck(AUTO_CHECK_INTERVAL);
      return;
    }
    showUpdateDialog(res);
    scheduleAutoCheck(AUTO_CHECK_INTERVAL);
  }

  /* 页面（PWA / 网页）更新清单：同源 update.json 优先，失败时走国内可达的镜像多源兜底 */
  var WEB_MANIFEST_MIRRORS = [
    'https://cdn.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json',
    'https://fastly.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json',
    'https://gcore.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json',
    'https://gh-proxy.com/https://raw.githubusercontent.com/EliasHayes/CET-6/main/update.json',
    'https://raw.githubusercontent.com/EliasHayes/CET-6/main/update.json'
  ];
  function fetchJsonTimeout(url, timeoutMs) {
    var ctrl = (typeof AbortController === 'function') ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) { try { ctrl.abort(); } catch (e) { /* ignore */ } } }, timeoutMs || 7000);
    var opts = { cache: 'no-store' };
    if (ctrl) opts.signal = ctrl.signal;
    var full = url + (url.indexOf('?') >= 0 ? '&' : '?') + 'ts=' + Date.now();
    var req;
    try { req = fetch(full, opts); } catch (e) { clearTimeout(timer); return Promise.reject(e); }
    return req.then(function (res) {
      clearTimeout(timer);
      if (!res || !res.ok) throw new Error('HTTP ' + (res && res.status));
      return res.json();
    }, function (err) {
      clearTimeout(timer);
      throw err;
    });
  }
  function fetchWebManifest() {
    return fetchJsonTimeout('update.json', 5000).catch(function () {
      return new Promise(function (resolve, reject) {
        var pending = WEB_MANIFEST_MIRRORS.length;
        var lastErr = null;
        if (!pending) { reject(new Error('网络异常')); return; }
        WEB_MANIFEST_MIRRORS.forEach(function (u) {
          fetchJsonTimeout(u, 6000).then(resolve, function (err) {
            lastErr = err;
            if (--pending === 0) reject(lastErr || new Error('网络异常'));
          });
        });
      });
    });
  }

  function checkWebUpdate(opts) {
    var auto = !!(opts && opts.auto);
    var done = function (res) { handleUpdateCheckResult(res, { auto: auto }); };
    var fail = function () {
      updateChecking = false;
      if (auto) {
        patchUpdatePrefs({ lastCheck: Date.now(), lastError: '网络异常' });
        scheduleAutoCheck(AUTO_CHECK_RETRY);
        return;
      }
      setUpdateEntryText('⟳ 检查更新');
      toast('检查更新失败，请检查网络后重试');
    };
    fetchWebManifest().then(function (manifest) {
      var latest = String((manifest && manifest.version) || '').replace(/^v/i, '');
      if (latest && cmpVersion(latest, APP_VERSION) > 0) {
        done({ ok: true, available: true, current: APP_VERSION, latest: latest, notes: manifest.notes, web: true });
        return;
      }
      /* 清单没有新版本时，再看 Service Worker 是否已缓存到新的页面资源 */
      if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) {
        return navigator.serviceWorker.getRegistration().then(function (reg) {
          if (!reg) { done({ ok: true, available: false, current: APP_VERSION, latest: latest || APP_VERSION }); return; }
          return reg.update().then(function () {
            if (reg.waiting) {
              done({ ok: true, available: true, current: APP_VERSION, latest: latest || APP_VERSION, notes: ['已从服务器获取到新的页面资源。'], web: true });
            } else {
              done({ ok: true, available: false, current: APP_VERSION, latest: latest || APP_VERSION });
            }
          });
        });
      }
      done({ ok: true, available: false, current: APP_VERSION, latest: latest || APP_VERSION });
    }).catch(fail);
  }

  function updateCallTimeout(promise, ms) {
    return new Promise(function (resolve, reject) {
      var settled = false;
      var timer = setTimeout(function () {
        if (settled) return;
        settled = true;
        reject(new Error('连接更新服务器超时，请检查网络后重试'));
      }, ms || 20000);
      promise.then(function (v) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        resolve(v);
      }, function (err) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        reject(err);
      });
    });
  }

  function requestUpdateCheck(opts) {
    var auto = !!(opts && opts.auto === true);
    if (!auto) {
      if (updateBusy || updateReady) {
        if (currentUpdateInfo) renderUpdateDialog();
        return;
      }
    } else if (updateBusy || updateReady) {
      scheduleAutoCheck(AUTO_CHECK_INTERVAL);
      return;
    }
    if (updateChecking) return;
    updateChecking = true;
    if (!auto) setUpdateEntryText('正在检查…');
    var nativeUpdater = androidUpdater();
    var ok = function (res) { handleUpdateCheckResult(res, { auto: auto }); };
    var err = function (e) {
      updateChecking = false;
      var msg = e && e.message ? e.message : '网络异常';
      if (auto) {
        patchUpdatePrefs({ lastCheck: Date.now(), lastError: msg });
        refreshUpdateEntry();
        scheduleAutoCheck(AUTO_CHECK_RETRY);
        return;
      }
      setUpdateEntryText('⟳ 检查更新');
      toast('检查更新失败：' + msg);
    };
    if (window.CET6_UPDATE && typeof window.CET6_UPDATE.check === 'function') {
      updateCallTimeout(window.CET6_UPDATE.check(), 20000).then(ok, err);
      return;
    }
    if (nativeUpdater) {
      updateCallTimeout(nativeUpdater.check(), 20000).then(ok, err);
      return;
    }
    checkWebUpdate({ auto: auto });
  }

  function initUpdateUI() {
    var sub = document.getElementById('mobileUpdateSub');
    if (sub) sub.textContent = '当前版本 v' + APP_VERSION;
    var btn = document.getElementById('updateBtn');
    if (btn) btn.addEventListener('click', requestUpdateCheck);
    var mobileBtn = document.getElementById('mobileUpdateBtn');
    if (mobileBtn) mobileBtn.addEventListener('click', function () {
      if (typeof toggleMoreSheet === 'function') toggleMoreSheet(false);
      setTimeout(requestUpdateCheck, 60);
    });
    var mask = document.getElementById('updateMask');
    if (mask) {
      mask.addEventListener('click', function (e) {
        if (updateBusy && updatePhase === 'installing') return;
        if (e.target === mask) { hideUpdateDialog(); return; }
        var b = e.target && e.target.closest ? e.target.closest('[data-update]') : null;
        if (!b) return;
        if (b.dataset.update === 'cancel') hideUpdateDialog();
        else if (b.dataset.update === 'ok') confirmUpdateDownload();
      });
    }
    if (window.CET6_UPDATE && typeof window.CET6_UPDATE.onProgress === 'function' && !updateListenerBound) {
      updateListenerBound = true;
      window.CET6_UPDATE.onProgress(updateProgressFromNative);
    }
    var nativeUpdater = androidUpdater();
    if (nativeUpdater && nativeUpdater.addListener && !updateListenerBound) {
      updateListenerBound = true;
      try {
        nativeUpdater.addListener('downloadProgress', updateProgressFromNative).catch(function () {});
      } catch (e) { /* ignore */ }
    }
  }

  /* ================= 坚果云 / WebDAV 自动同步 ================= */
  var SYNC_KEY = 'cet6.sync.v1';
  var syncConfig = loadSyncConfig();
  var syncBusy = false;
  var syncTimer = null;
  var syncApplying = false;

  function loadSyncConfig() {
    try {
      var raw = localStorage.getItem('cet6.sync.v1');
      if (!raw) return { enabled: true, url: 'https://dav.jianguoyun.com/dav/', username: '', password: '', path: 'CET6-Study/sync.json', lastSync: 0 };
      var c = JSON.parse(raw) || {};
      c.url = c.url || 'https://dav.jianguoyun.com/dav/';
      c.path = c.path || 'CET6-Study/sync.json';
      c.username = c.username || '';
      c.password = c.password || '';
      c.enabled = c.enabled !== false;
      c.lastSync = Number(c.lastSync) || 0;
      return c;
    } catch (e) {
      return { enabled: true, url: 'https://dav.jianguoyun.com/dav/', username: '', password: '', path: 'CET6-Study/sync.json', lastSync: 0 };
    }
  }
  function saveSyncConfig(c) {
    syncConfig = c;
    try { localStorage.setItem(SYNC_KEY, JSON.stringify(c)); } catch (e) { /* ignore */ }
  }
  function syncNativePlugin() {
    if (window.Capacitor && typeof window.Capacitor.getPlatform === 'function' && window.Capacitor.getPlatform() === 'android' &&
        window.Capacitor.Plugins && window.Capacitor.Plugins.WebDavSync) {
      return window.Capacitor.Plugins.WebDavSync;
    }
    return null;
  }
  function webDavFetch(cfg, method, url, body) {
    var raw = String(cfg.username || '') + ':' + String(cfg.password || '');
    var headers = {
      'Authorization': 'Basic ' + btoa(unescape(encodeURIComponent(raw))),
      'Content-Type': 'application/json; charset=utf-8',
      'Accept': 'application/json, */*'
    };
    var opts = { method: method, headers: headers, cache: 'no-store' };
    if (method === 'PUT') opts.body = body || '';
    return fetch(url, opts).then(function (res) {
      return res.text().then(function (text) { return { ok: true, status: res.status, body: text }; });
    }).catch(function (err) {
      throw new Error('无法连接 WebDAV（网页版可能受浏览器跨域限制，请在 Windows / Android 客户端使用云同步）：' + (err && err.message ? err.message : err));
    });
  }
  function davRequest(cfg, method, url, body) {
    if (window.CET6_SYNC && typeof window.CET6_SYNC.request === 'function') {
      return window.CET6_SYNC.request({ method: method, url: url, username: cfg.username, password: cfg.password, body: body || '' });
    }
    var nativePlugin = syncNativePlugin();
    if (nativePlugin) {
      return nativePlugin.request({ method: method, url: url, username: cfg.username, password: cfg.password, body: body || '' });
    }
    return webDavFetch(cfg, method, url, body);
  }
  function normalizeDavBase(url) {
    var u = String(url || '').trim();
    var isHttps = /^https:\/\//i.test(u);
    var isLocal = /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?(\/|$)/i.test(u);
    if (!isHttps && !isLocal) throw new Error('WebDAV 地址必须是 https:// 开头（本机测试地址除外）');
    if (u.charAt(u.length - 1) !== '/') u += '/';
    return u;
  }
  function davPathParts(filePath) {
    var parts = String(filePath || '').split('/').filter(function (x) { return x && x !== '.'; });
    if (!parts.length || parts.some(function (x) { return x === '..'; })) throw new Error('云端同步文件路径不合法');
    return parts;
  }
  function ensureDavDirs(base, parts, cfg) {
    var chain = Promise.resolve();
    var prefix = '';
    for (var i = 0; i < parts.length - 1; i++) {
      (function (seg) {
        chain = chain.then(function () {
          prefix += (prefix ? '/' : '') + encodeURIComponent(seg);
          return davRequest(cfg, 'MKCOL', base + prefix + '/', '').then(function (r) {
            if (r && r.ok && (r.status === 401 || r.status === 403)) throw new Error('坚果云账号或应用密码不正确');
            /* 已存在（405/301）或成功（201）都继续；目录是否创建成功由后面的 PUT 状态最终判断 */
          });
        });
      })(parts[i]);
    }
    return chain;
  }
  function syncSnapshot() {
    return JSON.parse(JSON.stringify({
      attempts: state.attempts || [],
      wrong: state.wrong || {},
      selfEval: state.selfEval || {},
      exam: { reports: (state.exam && state.exam.reports) || [] },
      notes: state.notes || {},
      vocab: state.vocab || [],
      jtPos: state.jtPos || {}
    }));
  }
  function mergeSyncState(remote) {
    if (!remote || typeof remote !== 'object') return 0;
    var changed = 0;
    if (Array.isArray(remote.attempts)) {
      var seenAttempt = {};
      state.attempts.forEach(function (a) { if (a && a.id) seenAttempt[a.id] = 1; });
      remote.attempts.forEach(function (a) {
        if (!a) return;
        if (!a.id) a.id = 'a' + (a.ts || Date.now()) + Math.floor(Math.random() * 1000);
        if (!seenAttempt[a.id]) { state.attempts.push(a); seenAttempt[a.id] = 1; changed++; }
      });
      state.attempts.sort(function (x, y) { return (x.ts || 0) - (y.ts || 0); });
      if (state.attempts.length > 300) state.attempts = state.attempts.slice(-300);
    }
    if (remote.wrong && typeof remote.wrong === 'object') {
      Object.keys(remote.wrong).forEach(function (k) {
        var r = remote.wrong[k], l = state.wrong[k];
        if (r && (!l || (r.ts || 0) > (l.ts || 0))) { state.wrong[k] = r; changed++; }
      });
    }
    if (remote.selfEval && typeof remote.selfEval === 'object') {
      Object.keys(remote.selfEval).forEach(function (k) {
        if (state.selfEval[k] === undefined && remote.selfEval[k]) { state.selfEval[k] = remote.selfEval[k]; changed++; }
      });
    }
    if (remote.exam && Array.isArray(remote.exam.reports)) {
      if (!state.exam) state.exam = { active: null, reports: [] };
      if (!Array.isArray(state.exam.reports)) state.exam.reports = [];
      var seenReport = {};
      state.exam.reports.forEach(function (r) { if (r && r.id) seenReport[r.id] = 1; });
      remote.exam.reports.forEach(function (r) { if (r && r.id && !seenReport[r.id]) { state.exam.reports.push(r); seenReport[r.id] = 1; changed++; } });
      state.exam.reports.sort(function (a, b) { return (a.ts || a.date || 0) - (b.ts || b.date || 0); });
    }
    if (remote.notes && typeof remote.notes === 'object') {
      Object.keys(remote.notes).forEach(function (k) {
        var list = remote.notes[k];
        if (!Array.isArray(list)) return;
        if (!Array.isArray(state.notes[k])) state.notes[k] = [];
        var cur = state.notes[k], ids = {}, added = false;
        cur.forEach(function (n) { if (n && n.id) ids[n.id] = 1; });
        list.forEach(function (n) {
          if (!n) return;
          var dup = n.id ? !!ids[n.id] : cur.some(function (x) { return x.start === n.start && x.end === n.end && x.style === n.style && x.color === n.color; });
          if (!dup) {
            if (!n.id) n.id = 'n' + (n.ts || Date.now()) + Math.floor(Math.random() * 1000);
            cur.push(n); ids[n.id] = 1; added = true;
          }
        });
        if (added) { cur.sort(function (a, b) { return (a.start || 0) - (b.start || 0); }); changed++; }
      });
    }
    if (Array.isArray(remote.vocab)) {
      var wordMap = {};
      state.vocab.forEach(function (v) { if (v && v.word) wordMap[v.word.toLowerCase()] = v; });
      remote.vocab.forEach(function (v) {
        if (!v || !v.word) return;
        var key = v.word.toLowerCase(), localV = wordMap[key];
        if (localV) {
          if (v.mastered && !localV.mastered) { localV.mastered = true; changed++; }
        } else {
          var copy = JSON.parse(JSON.stringify(v));
          if (!copy.id) copy.id = 'v' + (copy.ts || Date.now()) + Math.floor(Math.random() * 1000);
          state.vocab.push(copy); wordMap[key] = copy; changed++;
        }
      });
      state.vocab.sort(function (a, b) { return (b.ts || 0) - (a.ts || 0); });
    }
    if (remote.jtPos && typeof remote.jtPos === 'object') {
      if (!state.jtPos) state.jtPos = {};
      Object.keys(remote.jtPos).forEach(function (k) {
        var v = Number(remote.jtPos[k]) || 0;
        if (!(state.jtPos[k] >= v)) { if (state.jtPos[k] !== v) changed++; state.jtPos[k] = v; }
      });
    }
    return changed;
  }
  function syncConfigured() {
    return !!(syncConfig && syncConfig.enabled && syncConfig.url && syncConfig.username && syncConfig.password);
  }
  function scheduleAutoSync() {
    if (syncApplying || !syncConfigured()) return;
    if (syncTimer) clearTimeout(syncTimer);
    syncTimer = setTimeout(function () {
      syncTimer = null;
      if (syncConfigured() && !syncBusy) syncNow({ silent: true });
    }, 2500);
  }
  function setSyncStatus(text, isError) {
    var el = document.getElementById('syncStatus');
    if (el) { el.textContent = text; el.classList.toggle('error', !!isError); }
    var sub = document.getElementById('mobileSyncSub');
    if (sub) sub.textContent = text;
  }
  function syncNow(opts) {
    opts = opts || {};
    var cfg = loadSyncConfig();
    if (!cfg.username || !cfg.password || !cfg.url) {
      if (!opts.silent) toast('请先填写坚果云账号和应用密码');
      return Promise.resolve({ ok: false, error: '未配置' });
    }
    if (syncBusy) return Promise.resolve({ ok: false, busy: true });
    syncBusy = true;
    setSyncStatus('正在同步…');
    var base, parts, fileUrl;
    try {
      base = normalizeDavBase(cfg.url);
      parts = davPathParts(cfg.path);
      fileUrl = base + parts.map(encodeURIComponent).join('/');
    } catch (e) {
      syncBusy = false;
      setSyncStatus(e.message, true);
      if (!opts.silent) toast('同步失败：' + e.message);
      return Promise.resolve({ ok: false, error: e.message });
    }
    return ensureDavDirs(base, parts, cfg).then(function () {
      return davRequest(cfg, 'GET', fileUrl, '');
    }).then(function (r) {
      if (r && !r.ok) throw new Error(r.error || '无法连接 WebDAV');
      var remotePayload = null;
      if (r.status >= 200 && r.status < 300) {
        if (r.body) {
          try { remotePayload = JSON.parse(r.body); }
          catch (e) { throw new Error('云端同步文件格式错误，未覆盖本地记录'); }
        }
      } else if (r.status === 401 || r.status === 403) {
        throw new Error('坚果云账号或应用密码不正确');
      } else if (r.status !== 404) {
        throw new Error('读取云端记录失败：HTTP ' + r.status);
      }
      var mergedCount = 0;
      if (remotePayload && remotePayload.state) {
        syncApplying = true;
        try { mergedCount = mergeSyncState(remotePayload.state); save(); } finally { syncApplying = false; }
      }
      var payload = { app: 'cet6-study', schema: 1, version: APP_VERSION, exportedAt: Date.now(), state: syncSnapshot() };
      return davRequest(cfg, 'PUT', fileUrl, JSON.stringify(payload)).then(function (w) {
        if (w && !w.ok) throw new Error(w.error || '无法连接 WebDAV');
        if (w.status < 200 || w.status >= 300) {
          if (w.status === 401 || w.status === 403) throw new Error('坚果云账号或应用密码不正确');
          throw new Error('写入云端记录失败：HTTP ' + w.status);
        }
        cfg.lastSync = Date.now();
        saveSyncConfig(cfg);
        syncBusy = false;
        setSyncStatus('上次同步：' + fmtDate(cfg.lastSync) + (mergedCount ? ' · 合并 ' + mergedCount + ' 项' : ''));
        if (!opts.silent) toast('云同步完成' + (mergedCount ? '，合并了 ' + mergedCount + ' 项新记录' : ''));
        return { ok: true, merged: mergedCount };
      });
    }).catch(function (err) {
      syncBusy = false;
      var msg = err && err.message ? err.message : String(err || '同步失败');
      setSyncStatus(msg, true);
      if (!opts.silent) toast('同步失败：' + msg);
      return { ok: false, error: msg };
    });
  }
  function readSyncForm() {
    return {
      enabled: !!(document.getElementById('syncAuto') && document.getElementById('syncAuto').checked),
      url: String((document.getElementById('syncUrl') || {}).value || '').trim(),
      username: String((document.getElementById('syncUser') || {}).value || '').trim(),
      password: String((document.getElementById('syncPass') || {}).value || ''),
      path: String((document.getElementById('syncPath') || {}).value || '').trim() || 'CET6-Study/sync.json',
      lastSync: (syncConfig && syncConfig.lastSync) || 0
    };
  }
  function openSyncDialog() {
    var mask = document.getElementById('syncMask');
    if (!mask) return;
    var c = loadSyncConfig();
    var ids = { syncUrl: c.url, syncUser: c.username, syncPass: c.password, syncPath: c.path };
    Object.keys(ids).forEach(function (id) { var el = document.getElementById(id); if (el) el.value = ids[id] || ''; });
    var auto = document.getElementById('syncAuto'); if (auto) auto.checked = c.enabled !== false;
    setSyncStatus(c.lastSync ? ('上次同步：' + fmtDate(c.lastSync)) : '尚未同步');
    mask.classList.add('show');
    mask.setAttribute('aria-hidden', 'false');
    if (document.body) document.body.classList.add('enter-open');
  }
  function closeSyncDialog() {
    if (syncBusy) return;
    var mask = document.getElementById('syncMask');
    if (!mask) return;
    mask.classList.remove('show');
    mask.setAttribute('aria-hidden', 'true');
    if (document.body) document.body.classList.remove('enter-open');
  }
  function saveSyncForm() {
    var cfg = readSyncForm();
    saveSyncConfig(cfg);
    return cfg;
  }
  function testDavConnection() {
    if (syncBusy) return;
    var cfg = saveSyncForm();
    if (!cfg.url || !cfg.username || !cfg.password) { setSyncStatus('请完整填写地址、账号和应用密码', true); return; }
    var base, parts, fileUrl;
    try { base = normalizeDavBase(cfg.url); parts = davPathParts(cfg.path); fileUrl = base + parts.map(encodeURIComponent).join('/'); }
    catch (e) { setSyncStatus(e.message, true); return; }
    syncBusy = true;
    setSyncStatus('正在测试连接…');
    davRequest(cfg, 'GET', fileUrl, '').then(function (r) {
      syncBusy = false;
      if (r && !r.ok) { setSyncStatus(r.error || '连接失败', true); return; }
      if (r.status === 200 || r.status === 204) setSyncStatus('连接成功：账号可用，云端同步文件已存在');
      else if (r.status === 404) setSyncStatus('连接成功：账号可用，云端文件将在首次同步时创建');
      else if (r.status === 409) setSyncStatus('连接成功：账号可用，云端目录将在首次同步时自动创建');
      else if (r.status === 401 || r.status === 403) setSyncStatus('连接失败：账号或应用密码不正确', true);
      else setSyncStatus('连接失败：HTTP ' + r.status, true);
    }).catch(function (err) {
      syncBusy = false;
      setSyncStatus(err && err.message ? err.message : '连接失败', true);
    });
  }
  function manualSyncFromDialog() {
    if (syncBusy) return;
    var cfg = saveSyncForm();
    if (!cfg.url || !cfg.username || !cfg.password) { setSyncStatus('请完整填写地址、账号和应用密码', true); return; }
    syncNow({ silent: false }).then(function (res) {
      var el = document.getElementById('syncStatus');
      if (res && res.ok) {
        if (el) { el.classList.remove('error'); }
      }
    });
  }
  function initSyncUI() {
    if (!syncConfig) syncConfig = loadSyncConfig();
    var sub = document.getElementById('mobileSyncSub');
    if (sub) sub.textContent = syncConfig.lastSync ? ('上次同步 ' + fmtDate(syncConfig.lastSync)) : '坚果云 / WebDAV';
    var btn = document.getElementById('syncBtn');
    if (btn) btn.addEventListener('click', openSyncDialog);
    var mobileBtn = document.getElementById('mobileSyncBtn');
    if (mobileBtn) mobileBtn.addEventListener('click', function () {
      if (typeof toggleMoreSheet === 'function') toggleMoreSheet(false);
      setTimeout(openSyncDialog, 60);
    });
    var mask = document.getElementById('syncMask');
    if (mask) {
      mask.addEventListener('click', function (e) {
        if (e.target === mask) { closeSyncDialog(); return; }
        var b = e.target && e.target.closest ? e.target.closest('[data-sync]') : null;
        if (b) { if (b.dataset.sync === 'cancel') closeSyncDialog(); else if (b.dataset.sync === 'ok') manualSyncFromDialog(); }
      });
    }
    var testBtn = document.getElementById('syncTestBtn');
    if (testBtn) testBtn.addEventListener('click', testDavConnection);
    var cancelBtn = document.getElementById('syncCancel');
    if (cancelBtn) cancelBtn.addEventListener('click', closeSyncDialog);
    var goBtn = document.getElementById('syncGo');
    if (goBtn) goBtn.addEventListener('click', manualSyncFromDialog);
    if (syncConfigured()) {
      setTimeout(function () { if (syncConfigured() && !syncBusy) syncNow({ silent: true }); }, 1800);
    }
  }


  /* ================= 首页 ================= */
  function recommendTask() {
    var counts = { cloze: 0, matching: 0, careful: 0 };
    state.attempts.forEach(function (a) { if (a.type === 'reading' && counts[a.subtype] !== undefined) counts[a.subtype]++; });
    var best = 'careful', min = Infinity;
    SUBTYPE_KEYS.forEach(function (k) { if (counts[k] < min) { min = counts[k]; best = k; } });
    var paper = PAPERS[0];
    return {
      subtype: best, paperId: paper.paper_id,
      title: paper.title + ' · 阅读 · ' + SUBTYPES[best].name,
      desc: SUBTYPES[best].desc + '，交卷自动判分并收录错题。'
    };
  }

  function renderHome(view) {
    var st = computeStats();
    var active = state.exam.active;
    var recent = state.attempts.slice(-5).reverse();
    var rec = recommendTask();

    var heroTitle, heroDesc, heroBtn;
    if (active) {
      heroTitle = PAPER_MAP[active.paperId].title + ' · 整卷模拟';
      heroDesc = '上次进行到「' + PART_NAME[active.part] + '」，继续完成四部分计时模拟。';
      heroBtn = '<a class="btn primary" href="#/exam">继续模考</a>';
    } else {
      heroTitle = rec.title;
      heroDesc = rec.desc;
      heroBtn = '<button class="btn primary" data-go="reading">开始练习</button>';
    }

    var stats = [
      { icon: '🎧', name: '听力', cls: 'blue', v: st.listening.total ? pct(st.listening.correct, st.listening.total) : null, sub: st.listening.n ? ('已练 ' + st.listening.n + ' 次 · 答对 ' + st.listening.correct + '/' + st.listening.total) : '还没有练习记录', barCls: '' },
      { icon: '📖', name: '阅读', cls: 'green', v: st.reading.total ? pct(st.reading.correct, st.reading.total) : null, sub: st.reading.n ? ('已练 ' + st.reading.n + ' 次 · 答对 ' + st.reading.correct + '/' + st.reading.total) : '还没有练习记录', barCls: 'green' },
      { icon: '🔤', name: '翻译', cls: 'amber', v: st.translation ? st.translation : null, unit: '次', sub: st.translation ? '已自评 ' + st.translation + ' 次' : '还没有自评记录', barCls: 'amber' },
      { icon: '✍️', name: '写作', cls: 'purple', v: st.writing ? st.writing : null, unit: '次', sub: st.writing ? '已自评 ' + st.writing + ' 次' : '还没有自评记录', barCls: 'purple' }
    ].map(function (x) {
      var value = x.v === null ? '—' : (x.unit ? x.v + '<small>' + x.unit + '</small>' : x.v + '<small>%</small>');
      var width = x.v === null ? 0 : (x.unit ? Math.min(100, x.v * 20) : x.v);
      return '<div class="stat-card card">' +
        '<div class="stat-label">' + x.icon + ' ' + x.name + '</div>' +
        '<div class="stat-value">' + value + '</div>' +
        '<div class="stat-sub">' + x.sub + '</div>' +
        '<div class="bar ' + x.barCls + '"><i style="width:' + width + '%"></i></div>' +
        '</div>';
    }).join('');

    var entries = [
      { href: '#/listening', cls: 'blue', ico: '🎧', title: '听力', desc: '整段音频 + 25 题作答，自动判分', meta: 'Section A–C · 25 题 / 套' },
      { href: '#/reading', cls: 'green', ico: '📖', title: '阅读专项', desc: '选词填空 / 段落匹配 / 仔细阅读', meta: '3 类题型 · 30 题 / 套 · 自动判分' },
      { href: '#/translation', cls: 'amber', ico: '🔤', title: '翻译', desc: '汉译英，对照参考译文自评', meta: '15 分制 · 4 档自评' },
      { href: '#/writing', cls: 'purple', ico: '✍️', title: '写作', desc: '30 分钟成文，对照范文自评', meta: '150–200 词 · 15 分制' },
      { href: '#/exam', cls: 'gray', ico: '⏱️', title: '整卷模拟', desc: '四部分连续计时，710 分制估分', meta: '130 分钟 · 完整流程' },
      { href: '#/records', cls: 'gray', ico: '📊', title: '记录中心', desc: '练习记录、错题本、成绩曲线', meta: '错题 ' + st.wrong + ' 道' },
      { href: '#/jingting', cls: 'blue', ico: '🎵', title: '听力精听', desc: '逐句时间轴、中英对照、单句循环', meta: '逐句精听 · ' + jtSets().reduce(function (n, s) { return n + s.segments.length; }, 0) + ' 句' },
      { href: '#/vocab', cls: 'amber', ico: '📕', title: '生词本', desc: '阅读里选中的生词自动收录', meta: state.vocab.length + ' 个生词' }
    ].map(function (x) {
      return '<a class="entry card" href="' + x.href + '">' +
        '<div class="entry-ico ' + x.cls + '">' + x.ico + '</div>' +
        '<div class="entry-title">' + x.title + '</div>' +
        '<div class="entry-desc">' + x.desc + '</div>' +
        '<div class="entry-meta">' + x.meta + '</div></a>';
    }).join('');

    var recentHtml = recent.length ? recent.map(function (a) {
      return '<div class="list-row">' +
        '<div class="list-main"><span class="pill ' + attemptPill(a) + '">' + attemptTitle(a) + '</span>' +
        '<span class="list-sub">' + esc(PAPER_MAP[a.paperId] ? PAPER_MAP[a.paperId].title : a.paperId) + ' · ' + fmtAgo(a.ts) + '</span></div>' +
        '<div class="list-score">' + attemptScore(a) + '</div></div>';
    }).join('') : '<div class="empty">还没有练习记录，从上方任意模块开始吧</div>';

    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>' + greet() + '，欢迎回来</h1><p class="sub">听力 · 阅读 · 翻译 · 写作，一套题库两种练法（专项 / 整卷）</p></div>' +
        '<div class="head-side"><span class="pill">2019–2026 真题库 · ' + PAPERS.length + ' 套</span></div>' +
      '</header>' +
      '<section class="hero card">' +
        '<div class="hero-main">' +
          '<div class="hero-eyebrow">' + (active ? '整卷模拟进行中' : '继续学习') + '</div>' +
          '<h2>' + esc(heroTitle) + '</h2>' +
          '<p>' + esc(heroDesc) + '</p>' +
          '<div class="hero-actions">' + heroBtn + '<a class="btn ghost" href="#/exam">整卷模拟</a></div>' +
        '</div>' +
        '<div class="hero-art">📚</div>' +
      '</section>' +
      '<section class="stat-grid">' + stats + '</section>' +
      '<div class="section-title"><h3>模块入口</h3></div>' +
      '<section class="entry-grid">' + entries + '</section>' +
      '<div class="section-title"><h3>最近记录</h3><a href="#/records">全部记录 →</a></div>' +
      '<section class="recent card">' + recentHtml + '</section>' +
    '</div>';

    view.onclick = function (e) {
      var t = e.target.closest('[data-go]');
      if (!t) return;
      if (t.dataset.go === 'reading') {
        UI.reading.subtype = rec.subtype;
        UI.reading.paperId = rec.paperId;
        startReading();
        if (route() === 'reading') render(); else location.hash = '#/reading';
      }
    };
  }

  /* ================= 阅读模块 ================= */
  function renderReading(view) {
    if (UI.reading.phase === 'setup') renderReadingSetup(view);
    else renderReadingPractice(view);
  }

  function renderReadingSetup(view) {
    var u = UI.reading;
    var cards = SUBTYPE_KEYS.map(function (k) {
      var s = SUBTYPES[k];
      return '<button type="button" class="type-card' + (u.subtype === k ? ' active' : '') + '" data-subtype="' + k + '">' +
        '<div class="type-top"><span class="type-name">' + s.name + '</span><span class="type-tag">' + s.short + '</span></div>' +
        '<p>' + s.desc + '</p>' +
        '<div class="type-meta">' + s.count + ' 题 / 套</div></button>';
    }).join('');

    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>阅读专项</h1><p class="sub">三类题型跨卷练习 · 交卷自动判分 · 错题自动收录</p></div>' +
        '<div class="head-side"><span class="pill">' + RPAPERS.length + ' 套可用</span></div>' +
      '</header>' +
      '<div class="section-title"><h3>① 选择题型</h3></div>' +
      '<div class="type-grid">' + cards + '</div>' +
      '<div class="section-title"><h3>② 选择套卷（点击后确认进入）</h3></div>' +
      yearBarHtml('reading', RPAPERS) +
      '<div class="exam-paper-list">' + pickList(RPAPERS, 'reading').map(function (p) {
        return '<button type="button" class="exam-paper' + (u.paperId === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '" aria-haspopup="dialog">' +
          '<strong>' + esc(p.title) + '</strong><span>选词填空 10 + 段落匹配 10 + 仔细阅读 10</span></button>';
      }).join('') + '</div>' +
      '<div style="margin-top:18px">' +
        '<button class="btn ghost" data-action="random-reading">随机抽一组</button>' +
      '</div>' +
    '</div>';

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-subtype]'))) { u.subtype = t.dataset.subtype; renderReadingSetup(view); return; }
      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderReadingSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) {
        var rp = PAPER_MAP[t.dataset.paper];
        if (!rp) return;
        var rs = SUBTYPES[u.subtype] || SUBTYPES.cloze;
        openEnterConfirm({
          icon: '📖',
          title: '开始' + rs.name + '练习？',
          desc: rp.title + ' · ' + rs.name + ' · ' + rs.count + ' 题',
          hint: '确认后直接进入做题页面，并开始计时。',
          confirmLabel: '确认进入',
          onConfirm: function () { u.paperId = rp.paper_id; startReading(); render(); }
        });
        return;
      }
      if (e.target.closest('[data-action="random-reading"]')) {
        u.subtype = SUBTYPE_KEYS[Math.floor(Math.random() * 3)];
        u.paperId = RPAPERS[Math.floor(Math.random() * RPAPERS.length)].paper_id;
        startReading(); render(); return;
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function startReading() {
    var u = UI.reading;
    u.phase = 'practice';
    u.answers = {};
    u.submitted = false;
    u.result = null;
    u.activeBlank = null;
    u.startedAt = Date.now();
    u.elapsed = 0;
    u.scrollTo = null;
  }

  function readingAnsweredCount(u, p) {
    var n = 0;
    if (u.subtype === 'cloze') {
      for (var i = 26; i <= 35; i++) if (u.answers[i]) n++;
    } else if (u.subtype === 'matching') {
      p.reading.paragraph_matching.questions.forEach(function (q) { if (u.answers[q.no]) n++; });
    } else {
      p.reading.careful_reading.passages.forEach(function (ps) { ps.questions.forEach(function (q) { if (u.answers[q.no]) n++; }); });
    }
    return n;
  }

  function readingGrade(p, subtype, answers) {
    var items = [];
    if (subtype === 'cloze') {
      var ans = p.reading.banked_cloze.answers;
      for (var no = 26; no <= 35; no++) {
        var my = answers[no] || '';
        var right = ans[String(no)] || '';
        items.push({ no: no, my: my, answer: right, ok: !!my && my === right, text: '选词填空 · 第 ' + no + ' 空' });
      }
    } else if (subtype === 'matching') {
      p.reading.paragraph_matching.questions.forEach(function (q) {
        var my = answers[q.no] || '';
        items.push({ no: q.no, my: my, answer: q.answer, ok: my === q.answer, text: q.statement });
      });
    } else {
      p.reading.careful_reading.passages.forEach(function (ps) {
        ps.questions.forEach(function (q) {
          var my = answers[q.no] || '';
          items.push({ no: q.no, my: my, answer: q.answer, ok: my === q.answer, text: q.stem });
        });
      });
    }
    var correct = items.filter(function (i) { return i.ok; }).length;
    return { items: items, correct: correct, total: items.length };
  }

  function resultBanner(res, actionsHtml) {
    var rate = pct(res.correct, res.total);
    var msg = rate >= 80 ? '状态不错，继续保持' : (rate >= 60 ? '基础尚可，错题要回看' : '错得较多，建议回到原文精读');
    return '<div class="result-banner">' +
      '<div><div class="result-score">' + res.correct + '<small> / ' + res.total + ' 题正确</small></div>' +
      '<div class="result-meta">正确率 ' + rate + '% · ' + msg + ' · 错题已收录到错题本</div></div>' +
      '<div class="result-actions">' + actionsHtml + '</div></div>';
  }

  function clozeBody(p, u) {
    var ans = p.reading.banked_cloze.answers;
    var bank = p.reading.banked_cloze.word_bank;
    var wordByKey = {};
    bank.forEach(function (w) { wordByKey[w.key] = w.word; });

    var html = annotateText(p.reading.banked_cloze.passage, withEv(notesFor(p.paper_id, 'z'), p.paper_id, 'z', u.submitted)).replace(/___(\d+)___/g, function (m, no) {
      var my = u.answers[no] || '';
      var cls = 'blank';
      if (my) cls += ' filled';
      if (u.submitted) cls += (my && my === ans[no]) ? ' ok' : ' bad';
      if (String(u.activeBlank) === String(no)) cls += ' active';
      return '<button type="button" class="' + cls + '" data-blank="' + no + '" data-raw="___' + no + '___">' + (my || no) + '</button>';
    });

    var passage = '<h2 class="passage-title">Section A · 选词填空</h2>' +
      '<p class="passage-note">从右侧词库中为第 26–35 空各选一个词，每个词只能用一次。点击空格再点词库，或直接点词库自动填入下一个空。<b>选中文字</b>可划线、加荧光笔或标记生词。</p>' +
      '<div class="passage en" data-block="z">' + html + '</div>';

    var used = {};
    Object.keys(u.answers).forEach(function (no) { used[u.answers[no]] = no; });

    var chips = bank.map(function (w) {
      var by = used[w.key];
      var wblk = 'w:' + w.key;
      return '<div class="word-chip' + (by ? ' used' : '') + '" role="button" tabindex="0" data-word="' + w.key + '">' +
        '<b>' + w.key + '</b><span class="word-chip-text" data-block="' + wblk + '">' +
        annotateText(w.word, notesFor(p.paper_id, wblk)) + '</span>' + (by ? '<i>' + by + '</i>' : '') + '</div>';
    }).join('');

    var rows = '';
    for (var no = 26; no <= 35; no++) {
      var my = u.answers[no] || '';
      var cls = 'blank-row' + (my ? ' filled' : '');
      var mark = '';
      if (u.submitted) {
        var ok = my && my === ans[String(no)];
        cls += ok ? ' ok' : ' bad';
        mark = '<span class="mark">' + (ok ? '✓' : '✗ 正确 ' + ans[String(no)]) + '</span>';
      }
      rows += '<div class="blank-item' + (u.submitted && anaFor(p.paper_id, no) ? ' ana-wrap' : '') + '">' +
        '<div class="' + cls + '" data-row="' + no + '"><span class="no">' + no + '</span><span class="pick">' +
        (my ? my + ' · ' + esc(wordByKey[my] || '') : '未选') + '</span>' + mark +
        (u.submitted && anaFor(p.paper_id, no) ? '<button type="button" class="ana-btn sm" data-ana="' + no + '">查看解析</button>' : '') +
        '</div>' +
        (u.submitted ? anaBlockHtml(p.paper_id, no) : '') +
        '</div>';
    }

    var panel = '<div class="qpanel-head"><h3>词库 Word Bank</h3><span>' + bank.length + ' 选 10</span></div>' +
      '<div class="wordbank">' + chips + '</div>' +
      '<div class="qpanel-head"><h3>答题卡</h3><span>点击已填的空可清除</span></div>' +
      '<div>' + rows + '</div>';

    return { passage: passage, panel: panel, nos: [26, 27, 28, 29, 30, 31, 32, 33, 34, 35] };
  }

  function matchingBody(p, u) {
    var paras = p.reading.paragraph_matching.paragraphs;
    var qs = p.reading.paragraph_matching.questions;
    var passage = '<h2 class="passage-title">Section B · 段落匹配</h2>' +
      '<p class="passage-note">阅读全文，为 36–45 题各匹配一个段落（A–O），同一段落可重复选用。<b>选中文字</b>可划线、加荧光笔或标记生词。' +
      (u.submitted ? '点题目里的「在原文定位」，原文会用荧光笔标出该题答案句（同一时间只标一题）。' : '') + '</p>' +
      paras.map(function (x) {
        return '<div class="para"><span class="para-label">' + x.label + '</span><p data-block="m:' + x.label + '">' +
          annotateText(x.text, withEv(notesFor(p.paper_id, 'm:' + x.label), p.paper_id, 'm:' + x.label, u.submitted)) + '</p></div>';
      }).join('');

    var list = qs.map(function (q) {
      var my = u.answers[q.no] || '';
      var cls = 'stmt';
      var mark = '';
      if (u.submitted) {
        var ok = my === q.answer;
        cls += ok ? ' ok' : ' bad';
        mark = '<span class="stmt-mark">' + (ok ? '✓ 正确' : '✗ 正确答案 ' + q.answer) + '</span>';
      }
      var opts = '<option value="">选择段落</option>' + paras.map(function (x) {
        return '<option value="' + x.label + '"' + (my === x.label ? ' selected' : '') + '>' + x.label + '</option>';
      }).join('');
      return '<div class="' + cls + '" data-qno="' + q.no + '">' +
        '<div class="stmt-top"><span class="qno">' + q.no + '</span><p data-block="s:' + q.no + '">' + annotateText(q.statement, notesFor(p.paper_id, 's:' + q.no)) + '</p></div>' +
        '<div class="stmt-bot"><select data-q="' + q.no + '"' + (u.submitted ? ' disabled' : '') + '>' + opts + '</select>' + mark + '</div>' +
        (u.submitted ? anaToggleHtml(p.paper_id, q.no) : '') +
        '</div>';
    }).join('');

    return {
      passage: passage,
      panel: '<div class="qpanel-head"><h3>段落匹配 36–45</h3><span>选择对应段落</span></div>' + list,
      nos: qs.map(function (q) { return q.no; })
    };
  }

  function qCardHtml(q, my, submitted, paperId) {
    var cls = 'q-card';
    var mark = '';
    if (submitted) {
      var ok = my === q.answer;
      cls += ok ? ' ok' : ' bad';
      mark = '<span class="q-mark">' + (ok ? '✓ 正确' : '✗ 正确答案 ' + q.answer) + '</span>';
    }
    var opts = q.options.map(function (text, i) {
      var key = 'ABCD'[i];
      var oc = 'opt';
      if (my === key) oc += ' selected';
      if (submitted) {
        if (key === q.answer) oc += ' correct';
        else if (my === key) oc += ' wrong';
      }
      var oblk = 'o:' + q.no + ':' + key;
      return '<div class="' + oc + '" role="button" tabindex="0" data-q="' + q.no + '" data-v="' + key + '"' + (submitted ? ' aria-disabled="true"' : '') + '>' +
        '<span class="opt-key">' + key + '</span><span class="opt-text" data-block="' + oblk + '">' + annotateText(text, notesFor(paperId, oblk)) + '</span></div>';
    }).join('');
    return '<div class="' + cls + '" data-qno="' + q.no + '">' +
      '<div class="q-head"><span class="q-no">' + q.no + '</span>' + mark + '</div>' +
      '<div class="q-stem" data-block="s:' + q.no + '">' + annotateText(q.stem, notesFor(paperId, 's:' + q.no)) + '</div><div class="opts">' + opts + '</div>' +
      (submitted ? anaToggleHtml(paperId, q.no) : '') + '</div>';
  }

  function carefulBody(p, u) {
    var passages = p.reading.careful_reading.passages;
    var names = ['Passage One', 'Passage Two'];
    var passage = '<h2 class="passage-title">Section C · 仔细阅读</h2>' +
      '<p class="passage-note">共 2 篇，每篇 5 题，选择最佳答案。<b>选中文字</b>可划线、加荧光笔或标记生词。' +
      (u.submitted ? '点题目里的「在原文定位」，原文会用荧光笔标出该题答案句，换一题荧光笔就跟着移动。' : '') + '</p>' +
      passages.map(function (ps, i) {
        return '<h3 class="passage-sub">' + names[i] + '</h3><div class="passage en" data-block="c:' + i + '">' +
          annotateText(ps.text, withEv(notesFor(p.paper_id, 'c:' + i), p.paper_id, 'c:' + i, u.submitted)) + '</div>';
      }).join('');

    var list = '';
    passages.forEach(function (ps, i) {
      list += '<div class="qpanel-head"><h3>' + names[i] + '</h3><span>' + ps.questions[0].no + '–' + ps.questions[ps.questions.length - 1].no + '</span></div>';
      ps.questions.forEach(function (q) { list += qCardHtml(q, u.answers[q.no] || '', u.submitted, p.paper_id); });
    });
    return { passage: passage, panel: list, nos: passages.reduce(function (a, ps) { return a.concat(ps.questions.map(function (q) { return q.no; })); }, []) };
  }

  function renderReadingPractice(view) {
    var u = UI.reading;
    var p = PAPER_MAP[u.paperId];
    if (!p) { view.innerHTML = '<div class="page"><div class="card empty">试卷数据缺失</div></div>'; return; }
    var sub = SUBTYPES[u.subtype];

    var prevP = view.querySelector('.passage-card');
    var prevQ = view.querySelector('.qpanel');
    var sp = prevP ? prevP.scrollTop : 0;
    var sq = prevQ ? prevQ.scrollTop : 0;

    var answered = readingAnsweredCount(u, p);
    var body = u.subtype === 'cloze' ? clozeBody(p, u) : (u.subtype === 'matching' ? matchingBody(p, u) : carefulBody(p, u));

    var actions = u.submitted
      ? '<button class="btn sm" data-action="reading-retry">再做一次</button>' +
        '<button class="btn sm" data-action="reading-new">换题型</button>' +
        '<a class="btn sm soft" href="#/records">看错题本</a>'
      : '';
    var anaNos = body.nos || [];
    var anaAll = u.submitted && anaNos.some(function (n) { return !!anaFor(p.paper_id, n); })
      ? '<button class="btn soft sm" data-anaall="open">展开全部解析</button>' : '';
    view.innerHTML = '<div class="page">' +
      '<div class="practice-top">' +
        '<button class="btn ghost sm" data-action="reading-setup">← 返回</button>' +
        '<div class="practice-title"><strong>' + esc(p.title) + '</strong><span class="dot">·</span><span>' + sub.name + '</span></div>' +
        '<div class="practice-tools">' +
          '<span class="timer" data-timer>' + fmtClock(u.submitted ? u.elapsed : (Date.now() - u.startedAt) / 1000) + '</span>' +
          '<span class="progress-text">已答 ' + answered + ' / 10</span>' +
          anaAll +
          (u.submitted ? '' : '<button class="btn primary sm" data-action="reading-submit">交卷判分</button>') +
        '</div>' +
      '</div>' +
      (u.submitted ? resultBanner(u.result, actions) : '') +
      '<div class="practice-layout">' +
        '<div class="passage-card card">' + body.passage + '</div>' +
        '<div class="qpanel card">' + body.panel + '</div>' +
      '</div>' +
    '</div>';

    var np = view.querySelector('.passage-card');
    var nq = view.querySelector('.qpanel');
    if (np) np.scrollTop = sp;
    if (nq) nq.scrollTop = sq;
    bindPassageSelection(view.querySelector('.passage-card'), u.paperId);
    bindPassageSelection(view.querySelector('.qpanel'), u.paperId);

    if (!u.submitted) {
      startTicker(function () {
        var el = view.querySelector('[data-timer]');
        if (el) el.textContent = fmtClock((Date.now() - u.startedAt) / 1000);
      });
    }

    if (u.scrollTo) {
      var target = u.scrollTo;
      u.scrollTo = null;
      setTimeout(function () {
        var el = view.querySelector('[data-qno="' + target + '"]');
        if (el && el.scrollIntoView) el.scrollIntoView({ block: 'center' });
      }, 60);
    }

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-action="reading-setup"]'))) { UI.reading.phase = 'setup'; render(); return; }
      if ((t = e.target.closest('[data-action="reading-submit"]'))) { readingSubmit(); return; }
      if ((t = e.target.closest('[data-action="reading-retry"]'))) { startReading(); render(); return; }
      if ((t = e.target.closest('[data-action="reading-new"]'))) { UI.reading.phase = 'setup'; render(); return; }
      if (u.submitted) {
        if (handleAnaClick(view, e)) return;
        if ((t = e.target.closest('[data-evloc]'))) {
          focusEv(view, t.dataset.evloc, true);
          return;
        }
        return;
      }

      if (u.subtype === 'cloze') {
        if (hasTextSelection()) return;
        if ((t = e.target.closest('[data-blank]'))) {
          var no = t.dataset.blank;
          u.activeBlank = (String(u.activeBlank) === String(no)) ? null : no;
          renderReadingPractice(view);
          return;
        }
        if ((t = e.target.closest('[data-word]'))) {
          var key = t.dataset.word;
          var usedAt = null;
          Object.keys(u.answers).forEach(function (k) { if (u.answers[k] === key) usedAt = k; });
          if (usedAt) {
            delete u.answers[usedAt];
            if (String(u.activeBlank) === String(usedAt)) u.activeBlank = null;
            renderReadingPractice(view);
            return;
          }
          var targetNo = u.activeBlank;
          if (!targetNo) {
            for (var n = 26; n <= 35; n++) { if (!u.answers[n]) { targetNo = n; break; } }
          }
          if (!targetNo) { toast('10 个空都已选，点击已填的空可清除'); return; }
          u.answers[targetNo] = key;
          u.activeBlank = null;
          renderReadingPractice(view);
          return;
        }
        if ((t = e.target.closest('[data-row]'))) {
          var rno = t.dataset.row;
          if (u.answers[rno]) delete u.answers[rno];
          u.activeBlank = rno;
          renderReadingPractice(view);
          return;
        }
      } else if (u.subtype === 'careful') {
        if ((t = e.target.closest('.opt[data-q]'))) {
          if (hasTextSelection()) return;
          u.answers[t.dataset.q] = t.dataset.v;
          renderReadingPractice(view);
          return;
        }
      }
    };

    view.onchange = function (e) {
      if (u.submitted) return;
      var sel = e.target.closest('select[data-q]');
      if (sel) {
        u.answers[sel.dataset.q] = sel.value;
        renderReadingPractice(view);
      }
    };
    view.oninput = null;
  }

  function readingSubmit() {
    var u = UI.reading;
    var p = PAPER_MAP[u.paperId];
    var answered = readingAnsweredCount(u, p);
    if (answered === 0) { toast('还没有作答，先做几题吧'); return; }
    if (answered < 10 && !window.confirm('还有 ' + (10 - answered) + ' 题未作答，确定交卷吗？')) return;

    var res = readingGrade(p, u.subtype, u.answers);
    u.result = res;
    u.submitted = true;
    u.elapsed = Math.round((Date.now() - u.startedAt) / 1000);

    res.items.forEach(function (it) {
      if (it.ok) clearWrong(u.paperId, 'reading', it.no);
      else recordWrong(u.paperId, 'reading', it.no, it.my, it.answer, it.text, u.subtype);
    });
    addAttempt({ type: 'reading', paperId: u.paperId, subtype: u.subtype, correct: res.correct, total: res.total, score: res.correct });
    render(true);
  }

  /* ================= 听力模块 ================= */
  function renderListening(view) {
    if (UI.listening.phase === 'setup') renderListeningSetup(view);
    else renderListeningPractice(view);
  }

  function renderListeningSetup(view) {
    var u = UI.listening;
    var papers = pickList(LPAPERS, 'listening').map(function (p) {
      return '<button type="button" class="exam-paper' + (u.paperId === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '" aria-haspopup="dialog">' +
        '<strong>' + esc(p.title) + '</strong><span>' + p.listening.questions.length + ' 题 · ' + (p.listening.has_audio ? '含音频' : '无音频') + '</span></button>';
    }).join('');

    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>听力</h1><p class="sub">整段音频 + 25 题作答，交卷自动判分，错题自动收录</p></div>' +
      '</header>' +
      '<div class="panel card">' +
        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">共 ' + LPAPERS.length + ' 套 · 点击套卷开始</span></div>' +
        yearBarHtml('listening', LPAPERS) +
        '<div class="exam-paper-list">' + papers + '</div>' +
        '<div class="notice soft">💡 想逐句精听（时间轴 / 译文 / 单句循环）？去「听力精听」板块，和这里共用同一套题。</div>' +
      '</div>' +
    '</div>';

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderListeningSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) {
        var lp = PAPER_MAP[t.dataset.paper];
        if (!lp) return;
        openEnterConfirm({
          icon: '🎧',
          title: '进入听力练习？',
          desc: lp.title + ' · ' + lp.listening.questions.length + ' 题 · ' + (lp.listening.has_audio ? '含音频' : '无音频'),
          hint: '确认后直接进入做题页面，并开始计时。',
          confirmLabel: '确认进入',
          onConfirm: function () { u.paperId = lp.paper_id; startListening(); render(); }
        });
        return;
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function startListening() {
    var u = UI.listening;
    u.phase = 'practice';
    u.answers = {};
    u.submitted = false;
    u.result = null;
    u.startedAt = Date.now();
    u.elapsed = 0;
    u.scrollTo = null;
  }

  function audioBarHtml(p) {
    if (!p.listening.has_audio) return '';
    return '<div class="audio-bar card">' +
      '<button type="button" class="play-btn" data-audio="toggle">▶</button>' +
      '<span class="audio-time" data-audio="cur">00:00</span>' +
      '<input type="range" class="audio-seek" data-audio="seek" min="0" max="1000" value="0" step="1">' +
      '<span class="audio-time" data-audio="dur">00:00</span>' +
      '<button type="button" class="speed-btn" data-audio="speed">1.0×</button>' +
      '<audio id="audioEl" preload="metadata" src="' + esc(p.listening.audio) + '"></audio>' +
    '</div>';
  }

  function bindAudio(view) {
    var audio = view.querySelector('#audioEl');
    if (!audio) return;
    var cur = view.querySelector('[data-audio="cur"]');
    var dur = view.querySelector('[data-audio="dur"]');
    var seek = view.querySelector('[data-audio="seek"]');
    var play = view.querySelector('[data-audio="toggle"]');
    var speed = view.querySelector('[data-audio="speed"]');
    var rates = [1, 1.25, 1.5, 0.75];

    audio.addEventListener('loadedmetadata', function () {
      if (isFinite(audio.duration)) dur.textContent = fmtClock(audio.duration);
    });
    audio.addEventListener('timeupdate', function () {
      cur.textContent = fmtClock(audio.currentTime);
      if (audio.duration && isFinite(audio.duration)) {
        seek.value = String(Math.round(audio.currentTime / audio.duration * 1000));
      }
    });
    audio.addEventListener('ended', function () { play.textContent = '▶'; });
    audio.addEventListener('error', function () {
      dur.textContent = '—';
      toast('音频加载失败，请确认 audio 目录下的 mp3 文件存在');
    });
    play.addEventListener('click', function () {
      if (audio.paused) {
        var pr = audio.play();
        if (pr && pr.catch) pr.catch(function () { toast('浏览器阻止了自动播放，请再点一次播放键'); });
        play.textContent = '❚❚';
      } else {
        audio.pause();
        play.textContent = '▶';
      }
    });
    seek.addEventListener('input', function () {
      if (audio.duration && isFinite(audio.duration)) {
        audio.currentTime = audio.duration * Number(seek.value) / 1000;
      }
    });
    speed.addEventListener('click', function () {
      var idx = rates.indexOf(audio.playbackRate);
      audio.playbackRate = rates[(idx + 1) % rates.length];
      speed.textContent = audio.playbackRate.toFixed(2).replace(/\.?0+$/, '') + '×';
    });
  }

  function listeningCardHtml(q, my, submitted, paperId) {
    var cls = 'q-card';
    var mark = '';
    if (submitted) {
      var ok = my === q.answer;
      cls += ok ? ' ok' : ' bad';
      mark = '<span class="q-mark">' + (ok ? '✓ 正确' : '✗ 正确答案 ' + q.answer) + '</span>';
    }
    var opts = q.options.map(function (text, i) {
      var key = 'ABCD'[i];
      var oc = 'opt';
      if (my === key) oc += ' selected';
      if (submitted) {
        if (key === q.answer) oc += ' correct';
        else if (my === key) oc += ' wrong';
      }
      var oblk = 'o:' + q.no + ':' + key;
      return '<div class="' + oc + '" role="button" tabindex="0" data-q="' + q.no + '" data-v="' + key + '"' + (submitted ? ' aria-disabled="true"' : '') + '>' +
        '<span class="opt-key">' + key + '</span><span class="opt-text" data-block="' + oblk + '">' + annotateText(text, notesFor(paperId, oblk)) + '</span></div>';
    }).join('');
    return '<div class="' + cls + '" data-qno="' + q.no + '">' +
      '<div class="q-head"><span class="q-no">' + q.no + '</span>' + mark + '</div>' +
      '<div class="opts">' + opts + '</div>' +
      (submitted ? anaToggleHtml(paperId, q.no, { listen: true }) : '') + '</div>';
  }

  function listeningSectionsHtml(p, answers, submitted) {
    var secs = [
      { key: 'A', name: 'Section A · 长对话', range: 'Questions 1–8' },
      { key: 'B', name: 'Section B · 短文', range: 'Questions 9–15' },
      { key: 'C', name: 'Section C · 讲座 / 讲话', range: 'Questions 16–25' }
    ];
    return secs.map(function (sec) {
      var items = p.listening.questions.filter(function (q) { return q.section === sec.key; });
      return '<div class="sec-head"><h3>' + sec.name + '</h3><span>' + sec.range + '</span></div>' +
        items.map(function (q) { return listeningCardHtml(q, answers[q.no] || '', submitted, p.paper_id); }).join('');
    }).join('');
  }

  function renderListeningPractice(view) {
    var u = UI.listening;
    var p = PAPER_MAP[u.paperId];
    if (!p) { view.innerHTML = '<div class="page"><div class="card empty">试卷数据缺失</div></div>'; return; }
    var qs = p.listening.questions;
    var answered = Object.keys(u.answers).length;

    var actions = u.submitted
      ? '<button class="btn sm" data-action="listening-retry">再做一次</button>' +
        '<button class="btn sm" data-action="listening-setup">换一套</button>' +
        '<a class="btn sm soft" href="#/records">看错题本</a>'
      : '';

    view.innerHTML = '<div class="page">' +
      '<div class="practice-top">' +
        '<button class="btn ghost sm" data-action="listening-setup">← 返回</button>' +
        '<div class="practice-title"><strong>' + esc(p.title) + '</strong><span class="dot">·</span><span>听力 ' + qs.length + ' 题</span></div>' +
        '<div class="practice-tools">' +
          '<span class="timer" data-timer>' + fmtClock(u.submitted ? u.elapsed : (Date.now() - u.startedAt) / 1000) + '</span>' +
          '<span class="progress-text">已答 ' + answered + ' / ' + qs.length + '</span>' +
          (u.submitted ? '<button class="btn soft sm" data-anaall="open">展开全部解析</button>' : '') +
          (u.submitted ? '' : '<button class="btn primary sm" data-action="listening-submit">交卷判分</button>') +
        '</div>' +
      '</div>' +
      (u.submitted ? resultBanner(u.result, actions) : '') +
      audioBarHtml(p) +
      '<div class="q-list">' + listeningSectionsHtml(p, u.answers, u.submitted) + '</div>' +
      (u.submitted ? '' : '<div class="bottom-bar"><button class="btn primary" data-action="listening-submit">交卷判分</button></div>') +
    '</div>';

    bindAudio(view);
    bindPassageSelection(view.querySelector('.q-list'), u.paperId);

    if (!u.submitted) {
      startTicker(function () {
        var el = view.querySelector('[data-timer]');
        if (el) el.textContent = fmtClock((Date.now() - u.startedAt) / 1000);
      });
    }

    if (u.scrollTo) {
      var target = u.scrollTo;
      u.scrollTo = null;
      setTimeout(function () {
        var el = view.querySelector('[data-qno="' + target + '"]');
        if (el && el.scrollIntoView) el.scrollIntoView({ block: 'center' });
      }, 60);
    }

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-action="listening-setup"]'))) { UI.listening.phase = 'setup'; render(); return; }
      if ((t = e.target.closest('[data-action="listening-submit"]'))) { listeningSubmit(); return; }
      if ((t = e.target.closest('[data-action="listening-retry"]'))) { startListening(); render(); return; }
      if (u.submitted) {
        if (handleAnaClick(view, e)) return;
        if ((t = e.target.closest('[data-jtgo]'))) {
          var parts = String(t.dataset.jtgo).split(':');
          UI.jt.paperId = parts[0];
          UI.jt.focusSeg = parseInt(parts[1], 10);
          location.hash = '#/jingting';
          return;
        }
        return;
      }
      if ((t = e.target.closest('.opt[data-q]'))) {
        if (hasTextSelection()) return;
        var no = t.dataset.q, v = t.dataset.v;
        u.answers[no] = v;
        var card = t.closest('.q-card');
        var all = card.querySelectorAll('.opt');
        for (var i = 0; i < all.length; i++) all[i].classList.toggle('selected', all[i].dataset.v === v);
        var pt = view.querySelector('.progress-text');
        if (pt) pt.textContent = '已答 ' + Object.keys(u.answers).length + ' / ' + qs.length;
      }
    };
    view.onchange = null;
    view.oninput = null;
  }

  function listeningSubmit() {
    var u = UI.listening;
    var p = PAPER_MAP[u.paperId];
    var qs = p.listening.questions;
    var answered = Object.keys(u.answers).length;
    if (answered === 0) { toast('还没有作答，先听一段音频做几题吧'); return; }
    if (answered < qs.length && !window.confirm('还有 ' + (qs.length - answered) + ' 题未作答，确定交卷吗？')) return;

    var items = qs.map(function (q) {
      var my = u.answers[q.no] || '';
      return { no: q.no, my: my, answer: q.answer, ok: my === q.answer, text: '听力 · 第 ' + q.no + ' 题' };
    });
    var correct = items.filter(function (i) { return i.ok; }).length;
    u.result = { items: items, correct: correct, total: items.length };
    u.submitted = true;
    u.elapsed = Math.round((Date.now() - u.startedAt) / 1000);

    items.forEach(function (it) {
      if (it.ok) clearWrong(u.paperId, 'listening', it.no);
      else recordWrong(u.paperId, 'listening', it.no, it.my, it.answer, it.text, '');
    });
    addAttempt({ type: 'listening', paperId: u.paperId, correct: correct, total: items.length, score: correct });
    render(true);
  }

  /* ================= 翻译模块 ================= */
  function selfEvalHtml(type, current) {
    var levels = SELF_LEVELS[type];
    return '<div class="self-eval card">' +
      '<h3>对照参考内容，给自己打个分</h3>' +
      '<p class="hint">对照检查：信息是否完整、语法是否准确、句式是否有变化。选择后自动记入练习记录。</p>' +
      '<div class="level-grid">' +
      levels.map(function (lv) {
        return '<button type="button" class="level-btn' + (current === lv.id ? ' active' : '') + '" data-level="' + lv.id + '">' +
          '<strong>' + lv.name + '</strong><span class="band">' + lv.band + '</span><span class="desc">' + lv.desc + '</span></button>';
      }).join('') +
      '</div></div>';
  }

  function renderTranslationSetup(view) {
    var u = UI.translation;
    var cards = pickList(PAPERS, 'translation').map(function (p) {
      return '<button type="button" class="exam-paper' + (u.paperId === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '" aria-haspopup="dialog">' +
        '<strong>' + esc(p.title) + '</strong>' +
        '<span>汉译英 · 15 分 · 原文 ' + p.translation.source_zh.length + ' 字</span>' +
      '</button>';
    }).join('');
    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>翻译 · 汉译英</h1><p class="sub">点击套卷并确认后直接进入做题页：自己译完提交，再对照参考译文自评</p></div>' +
      '</header>' +
      '<div class="panel card">' +
        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">共 ' + PAPERS.length + ' 套</span></div>' +
        yearBarHtml('translation', PAPERS) +
        '<div class="exam-paper-list">' + cards + '</div>' +
      '</div>' +
    '</div>';
    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderTranslationSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) {
        var tp = PAPER_MAP[t.dataset.paper];
        if (!tp) return;
        openEnterConfirm({
          icon: '🔤',
          title: '进入翻译练习？',
          desc: tp.title + ' · 汉译英 · 15 分',
          hint: '确认后直接进入翻译做题页面，并开始计时。',
          confirmLabel: '确认进入',
          onConfirm: function () {
            u.paperId = tp.paper_id;
            u.phase = 'edit'; u.text = ''; u.submitted = false; u.startedAt = Date.now(); u.elapsed = 0;
            render();
          }
        });
        return;
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function renderTranslation(view) {
    var u = UI.translation;
    var p = PAPER_MAP[u.paperId];
    if (!p) { view.innerHTML = '<div class="page"><div class="card empty">试卷数据缺失</div></div>'; return; }
    if (u.phase === 'setup') { renderTranslationSetup(view); return; }

    if (u.phase === 'edit') {
      if (!u.startedAt) u.startedAt = Date.now();
      view.innerHTML = '<div class="page">' +
        '<header class="page-head">' +
          '<div><h1>翻译 · 汉译英</h1><p class="sub">先自己译，再对照参考译文自评（满分 15 分）</p></div>' +
          '<div class="head-side"><button class="btn ghost sm" data-action="tr-setup">← 换一套</button></div>' +
        '</header>' +
        '<div class="two-col">' +
          '<div class="panel card">' +
            '<div class="panel-head"><h3>原文</h3><span class="tag">' + esc(p.title) + '</span></div>' +
            '<div class="passage zh" data-block="tr:zh">' + annotateText(p.translation.source_zh, notesFor(p.paper_id, 'tr:zh')) + '</div>' +
          '</div>' +
          '<div class="panel card">' +
            '<div class="panel-head"><h3>我的译文</h3><span class="tag" data-timer>00:00</span></div>' +
            '<textarea class="answer" id="trText" placeholder="在这里输入英文译文…">' + esc(u.text) + '</textarea>' +
            '<div class="answer-foot">' +
              '<span class="wordcount" id="trCount">' + wordCount(u.text) + ' 词</span>' +
              '<span class="spacer"></span>' +
              '<button class="btn ghost sm" data-action="tr-clear">清空</button>' +
              '<button class="btn primary sm" data-action="tr-submit">提交并对照参考译文</button>' +
            '</div>' +
          '</div>' +
        '</div>' +
      '</div>';

      startTicker(function () {
        var el = view.querySelector('[data-timer]');
        if (el) el.textContent = fmtClock((Date.now() - u.startedAt) / 1000);
      });

      view.oninput = function (e) {
        if (e.target.id === 'trText') {
          u.text = e.target.value;
          var c = view.querySelector('#trCount');
          if (c) c.textContent = wordCount(u.text) + ' 词';
        }
      };
      view.onclick = function (e) {
        var t;
        if (e.target.closest('[data-action="tr-setup"]')) { u.phase = 'setup'; render(); return; }
        if (e.target.closest('[data-action="tr-clear"]')) { u.text = ''; render(); return; }
        if (e.target.closest('[data-action="tr-submit"]')) {
          if (wordCount(u.text) < 10) { toast('译文太短了，至少写几句再提交'); return; }
          u.submitted = true; u.phase = 'result'; u.elapsed = Math.round((Date.now() - u.startedAt) / 1000);
          render(); return;
        }
      };
      view.onchange = null;
      bindPassageSelection(view.querySelector('.two-col'), p.paper_id);
      return;
    }

    var saved = state.selfEval[u.paperId + '|translation'] || '';
    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>翻译 · 对照与自评</h1><p class="sub">' + esc(p.title) + ' · 用时 ' + fmtClock(u.elapsed) + '</p></div>' +
        '<div class="head-side">' +
          '<button class="btn sm" data-action="tr-redo">重新作答</button>' +
          '<button class="btn sm ghost" data-action="tr-switch">换一套</button>' +
        '</div>' +
      '</header>' +
      '<div class="two-col">' +
        '<div class="panel card">' +
          '<div class="panel-head"><h3>原文</h3></div>' +
          '<div class="passage zh" data-block="tr:zh">' + annotateText(p.translation.source_zh, notesFor(p.paper_id, 'tr:zh')) + '</div>' +
        '</div>' +
        '<div class="panel card">' +
          '<div class="panel-head"><h3>我的译文</h3><span class="tag">' + wordCount(u.text) + ' 词</span></div>' +
          '<div class="essay">' + esc(u.text) + '</div>' +
        '</div>' +
      '</div>' +
      '<div class="panel card" style="margin-top:16px">' +
        '<div class="panel-head"><h3>参考译文</h3><span class="tag">供自评对照</span></div>' +
        '<div class="essay" data-block="tr:en">' + annotateText(p.translation.reference_en, notesFor(p.paper_id, 'tr:en')) + '</div>' +
      '</div>' +
      selfEvalHtml('translation', saved) +
    '</div>';

    view.onclick = function (e) {
      var t;
      if (e.target.closest('[data-action="tr-redo"]')) { u.phase = 'edit'; u.text = ''; u.startedAt = Date.now(); render(); return; }
      if (e.target.closest('[data-action="tr-switch"]')) { u.phase = 'setup'; render(); return; }
      if ((t = e.target.closest('[data-level]'))) {
        var lv = t.dataset.level;
        state.selfEval[u.paperId + '|translation'] = lv;
        var meta = SELF_LEVELS.translation.filter(function (x) { return x.id === lv; })[0];
        addAttempt({ type: 'translation', paperId: u.paperId, level: lv, score: meta.score, total: 15 });
        save();
        toast('已记录自评：' + meta.name);
        render(true);
      }
    };
    view.onchange = null;
    view.oninput = null;
    bindPassageSelection(view.querySelector('.page'), p.paper_id);
  }

  function nextPaper(id) {
    var idx = PAPERS.findIndex(function (p) { return p.paper_id === id; });
    return PAPERS[(idx + 1) % PAPERS.length].paper_id;
  }

  /* ================= 写作模块 ================= */
  function renderWritingSetup(view) {
    var u = UI.writing;
    var cards = pickList(PAPERS, 'writing').map(function (p) {
      return '<button type="button" class="exam-paper' + (u.paperId === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '" aria-haspopup="dialog">' +
        '<strong>' + esc(p.title) + '</strong>' +
        '<span>议论文 · 150–200 词 · 30 分钟</span>' +
      '</button>';
    }).join('');
    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>写作</h1><p class="sub">点击套卷并确认后直接进入做题页：限时成文，提交后对照范文自评</p></div>' +
      '</header>' +
      '<div class="panel card">' +
        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">共 ' + PAPERS.length + ' 套</span></div>' +
        yearBarHtml('writing', PAPERS) +
        '<div class="exam-paper-list">' + cards + '</div>' +
      '</div>' +
    '</div>';
    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderWritingSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) {
        var wp = PAPER_MAP[t.dataset.paper];
        if (!wp) return;
        openEnterConfirm({
          icon: '✍️',
          title: '进入写作练习？',
          desc: wp.title + ' · 议论文 · 150–200 词',
          hint: '确认后直接进入写作做题页面，并开始计时。',
          confirmLabel: '确认进入',
          onConfirm: function () {
            u.paperId = wp.paper_id;
            u.phase = 'edit'; u.text = ''; u.submitted = false; u.startedAt = Date.now(); u.elapsed = 0;
            render();
          }
        });
        return;
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function renderWriting(view) {
    var u = UI.writing;
    var p = PAPER_MAP[u.paperId];
    if (!p) { view.innerHTML = '<div class="page"><div class="card empty">试卷数据缺失</div></div>'; return; }
    if (u.phase === 'setup') { renderWritingSetup(view); return; }

    if (u.phase === 'edit') {
      if (!u.startedAt) u.startedAt = Date.now();
      view.innerHTML = '<div class="page">' +
        '<header class="page-head">' +
          '<div><h1>写作</h1><p class="sub">30 分钟成文 · 150–200 词 · 提交后对照范文自评</p></div>' +
          '<div class="head-side"><button class="btn ghost sm" data-action="wr-setup">← 换一套</button></div>' +
        '</header>' +
        '<div class="two-col">' +
          '<div class="panel card">' +
            '<div class="panel-head"><h3>题目要求</h3><span class="tag">' + esc(p.title) + '</span></div>' +
            '<p class="passage-note" style="font-size:13.5px;line-height:1.7">' + esc(p.writing.prompt) + '</p>' +
            (p.writing.opening_sentence ? '<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div>' : '') +
            '<p style="font-size:12.5px;color:var(--text-3)">作文必须以给定句开头，并照抄该句。</p>' +
          '</div>' +
          '<div class="panel card">' +
            '<div class="panel-head"><h3>我的作文</h3><span class="tag" data-timer>00:00</span></div>' +
            '<textarea class="answer" id="wrText" placeholder="开始写作文…">' + esc(u.text) + '</textarea>' +
            '<div class="answer-foot">' +
              '<span class="wordcount" id="wrCount">0 词</span>' +
              '<span class="spacer"></span>' +
              '<button class="btn ghost sm" data-action="wr-clear">清空</button>' +
              '<button class="btn primary sm" data-action="wr-submit">提交并对照范文</button>' +
            '</div>' +
          '</div>' +
        '</div>' +
      '</div>';

      var updateCount = function () {
        var c = view.querySelector('#wrCount');
        if (!c) return;
        var n = wordCount(u.text);
        c.textContent = n + ' 词 / 要求 150–200 词';
        c.className = 'wordcount ' + (n >= 150 && n <= 200 ? 'ok' : (n > 200 ? 'warn' : ''));
      };
      updateCount();

      startTicker(function () {
        var el = view.querySelector('[data-timer]');
        if (el) el.textContent = fmtClock((Date.now() - u.startedAt) / 1000);
      });

      view.oninput = function (e) {
        if (e.target.id === 'wrText') { u.text = e.target.value; updateCount(); }
      };
      view.onclick = function (e) {
        var t;
        if (e.target.closest('[data-action="wr-setup"]')) { u.phase = 'setup'; render(); return; }
        if (e.target.closest('[data-action="wr-clear"]')) { u.text = ''; render(); return; }
        if (e.target.closest('[data-action="wr-submit"]')) {
          if (wordCount(u.text) < 30) { toast('作文太短了，先写一段再提交'); return; }
          u.submitted = true; u.phase = 'result'; u.elapsed = Math.round((Date.now() - u.startedAt) / 1000);
          render(); return;
        }
      };
      view.onchange = null;
      return;
    }

    var saved = state.selfEval[u.paperId + '|writing'] || '';
    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>写作 · 对照与自评</h1><p class="sub">' + esc(p.title) + ' · 用时 ' + fmtClock(u.elapsed) + ' · ' + wordCount(u.text) + ' 词</p></div>' +
        '<div class="head-side">' +
          '<button class="btn sm" data-action="wr-redo">重新作答</button>' +
          '<button class="btn sm ghost" data-action="wr-switch">换一套</button>' +
        '</div>' +
      '</header>' +
      '<div class="panel card">' +
        '<div class="panel-head"><h3>题目</h3></div>' +
        '<p class="passage-note" style="font-size:13.5px;line-height:1.7">' + esc(p.writing.prompt) + '</p>' +
        (p.writing.opening_sentence ? '<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div>' : '') +
      '</div>' +
      '<div class="two-col" style="margin-top:16px">' +
        '<div class="panel card">' +
          '<div class="panel-head"><h3>我的作文</h3><span class="tag">' + wordCount(u.text) + ' 词</span></div>' +
          '<div class="essay">' + esc(u.text) + '</div>' +
        '</div>' +
        '<div class="panel card">' +
          '<div class="panel-head"><h3>参考范文</h3><span class="tag">供自评对照</span></div>' +
          '<div class="essay">' + esc(p.writing.sample_essay) + '</div>' +
          (p.writing.outline_points && p.writing.outline_points.length
            ? '<ul class="outline">' + p.writing.outline_points.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>'
            : '') +
        '</div>' +
      '</div>' +
      selfEvalHtml('writing', saved) +
    '</div>';

    view.onclick = function (e) {
      var t;
      if (e.target.closest('[data-action="wr-redo"]')) { u.phase = 'edit'; u.text = ''; u.startedAt = Date.now(); render(); return; }
      if (e.target.closest('[data-action="wr-switch"]')) { u.phase = 'setup'; render(); return; }
      if ((t = e.target.closest('[data-level]'))) {
        var lv = t.dataset.level;
        state.selfEval[u.paperId + '|writing'] = lv;
        var meta = SELF_LEVELS.writing.filter(function (x) { return x.id === lv; })[0];
        addAttempt({ type: 'writing', paperId: u.paperId, level: lv, score: meta.score, total: 15 });
        save();
        toast('已记录自评：' + meta.name);
        render(true);
      }
    };
    view.onchange = null;
    view.oninput = null;
  }

  /* ================= 整卷模拟 ================= */
  function partIndex(id) {
    for (var i = 0; i < EXAM_PARTS.length; i++) if (EXAM_PARTS[i].id === id) return i;
    return 0;
  }
  function partTime(id) {
    for (var i = 0; i < EXAM_PARTS.length; i++) if (EXAM_PARTS[i].id === id) return EXAM_PARTS[i].time;
    return 0;
  }
  function bandOf(total) {
    if (total >= 550) return { name: '优秀', cls: 'good' };
    if (total >= 500) return { name: '良好', cls: 'good' };
    if (total >= 425) return { name: '及格', cls: 'ok' };
    return { name: '未过线', cls: 'bad' };
  }

  function renderExam(view) {
    var u = UI.exam;
    if (u.phase === 'report') return renderExamReport(view, u.reportId);
    if (u.phase === 'selfeval') return renderExamSelfEval(view);
    if (state.exam.active) return renderExamRun(view);
    return renderExamSetup(view);
  }

  function renderExamSetup(view) {
    var sel = UI.exam.paperId || FIRST_PAPER;
    var papers = pickList(EPAPERS, 'exam').map(function (p) {
      return '<button type="button" class="exam-paper' + (sel === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '" aria-haspopup="dialog">' +
        '<strong>' + esc(p.title) + '</strong><span>' + p.paper_id + ' · 听力 ' + (p.listening.has_audio ? '含音频' : '无音频') + ' · 阅读 30 题</span></button>';
    }).join('');

    view.innerHTML = '<div class="page">' +
      '<header class="page-head"><div><h1>整卷模拟</h1><p class="sub">按考试顺序连续作答，客观题自动判分，主观题自评，710 分制估分</p></div></header>' +
      '<div class="panel card">' +
        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">' + EPAPERS.length + ' 套完整卷 · 点击套卷确认开始</span></div>' +
        yearBarHtml('exam', EPAPERS) +
        '<div class="exam-paper-list">' + papers + '</div>' +
      '</div>' +
      '<div class="panel card" style="margin-top:16px">' +
        '<div class="panel-head"><h3>考试流程</h3></div>' +
        '<ul class="rule-list">' +
          '<li>顺序：写作 30 分钟 → 听力 30 分钟 → 阅读 40 分钟 → 翻译 30 分钟，每部分独立倒计时，时间到自动进入下一部分</li>' +
          '<li>客观题（听力 25 题 + 阅读 30 题）交卷后自动判分；写作、翻译对照范文 / 参考译文自评</li>' +
          '<li>估分：听力 248.5、阅读 248.5、写作 106.5、翻译 106.5，合计 710 分</li>' +
          '<li>作答实时保存在本机，中途刷新页面不会丢失</li>' +
        '</ul>' +
      '</div>' +
    '</div>';

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderExamSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) {
        var ep = PAPER_MAP[t.dataset.paper];
        if (!ep) return;
        var examPid = ep.paper_id;
        openEnterConfirm({
          icon: '⏱️',
          title: '开始整卷模拟？',
          desc: ep.title + ' · 130 分钟 · 710 分制',
          hint: '确认后立即进入写作部分并开始倒计时；已作答内容会自动保存在本机。',
          confirmLabel: '确认开始',
          onConfirm: function () { UI.exam.paperId = examPid; examStart(); }
        });
        return;
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function examStart() {
    var pid = UI.exam.paperId || FIRST_PAPER;
    var s = {
      paperId: pid, part: 'writing', deadlines: {},
      answers: { writing: '', translation: '', listening: {}, cloze: {}, matching: {}, careful: {} },
      startedAt: Date.now()
    };
    s.deadlines.writing = Date.now() + partTime('writing') * 1000;
    state.exam.active = s;
    save();
    UI.exam.phase = 'run';
    render();
  }

  function examEnsureDeadline(s, part) {
    if (!s.deadlines[part]) s.deadlines[part] = Date.now() + partTime(part) * 1000;
  }

  function examAnsweredTotal(s) {
    var p = PAPER_MAP[s.paperId];
    var n = Object.keys(s.answers.listening).length;
    n += Object.keys(s.answers.cloze).length;
    n += Object.keys(s.answers.matching).length;
    n += Object.keys(s.answers.careful).length;
    return n;
  }

  function examReadingHtml(p, s, tab) {
    var subtabs = SUBTYPE_KEYS.map(function (k) {
      return '<button type="button" class="subtab' + (tab === k ? ' active' : '') + '" data-exam-tab="' + k + '">' + SUBTYPES[k].name + '</button>';
    }).join('');
    var body;
    if (tab === 'cloze') body = clozeBody(p, { answers: s.answers.cloze, submitted: false, activeBlank: UI.exam.activeBlank });
    else if (tab === 'matching') body = matchingBody(p, { answers: s.answers.matching, submitted: false });
    else body = carefulBody(p, { answers: s.answers.careful, submitted: false });
    return '<div class="subtabs">' + subtabs + '</div>' +
      '<div class="practice-layout"><div class="passage-card card">' + body.passage + '</div><div class="qpanel card">' + body.panel + '</div></div>';
  }

  function examContentHtml(p, s) {
    if (s.part === 'writing') {
      return '<div class="two-col">' +
        '<div class="panel card"><div class="panel-head"><h3>Part I · Writing</h3><span class="tag">30 分钟 · 150–200 词</span></div>' +
          '<p class="passage-note" style="font-size:13.5px;line-height:1.7">' + esc(p.writing.prompt) + '</p>' +
          (p.writing.opening_sentence ? '<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div>' : '') + '</div>' +
        '<div class="panel card"><div class="panel-head"><h3>我的作文</h3><span class="tag" data-wc>' + wordCount(s.answers.writing) + ' 词</span></div>' +
          '<textarea class="answer" data-exam-answer="writing" placeholder="开始写作文…">' + esc(s.answers.writing) + '</textarea></div>' +
      '</div>';
    }
    if (s.part === 'listening') {
      return audioBarHtml(p) + '<div class="q-list">' + listeningSectionsHtml(p, s.answers.listening, false) + '</div>';
    }
    if (s.part === 'reading') {
      return examReadingHtml(p, s, UI.exam.tab);
    }
    return '<div class="two-col">' +
      '<div class="panel card"><div class="panel-head"><h3>Part IV · Translation</h3><span class="tag">30 分钟</span></div>' +
        '<div class="passage zh">' + esc(p.translation.source_zh) + '</div></div>' +
      '<div class="panel card"><div class="panel-head"><h3>我的译文</h3><span class="tag" data-wc>' + wordCount(s.answers.translation) + ' 词</span></div>' +
        '<textarea class="answer" data-exam-answer="translation" placeholder="输入英文译文…">' + esc(s.answers.translation) + '</textarea></div>' +
    '</div>';
  }

  function renderExamRun(view) {
    var s = state.exam.active;
    var p = PAPER_MAP[s.paperId];
    var idx = partIndex(s.part);
    var isLast = idx === EXAM_PARTS.length - 1;
    examEnsureDeadline(s, s.part);

    var steps = EXAM_PARTS.map(function (pt, i) {
      var cls = 'exam-step' + (i === idx ? ' active' : (i < idx ? ' done' : ''));
      return '<div class="' + cls + '"><span class="idx">' + (i < idx ? '✓' : (i + 1)) + '</span>' + pt.name + '</div>';
    }).join('');

    var left = Math.max(0, Math.round((s.deadlines[s.part] - Date.now()) / 1000));

    var prevP = view.querySelector('.passage-card');
    var prevQ = view.querySelector('.qpanel');
    var sp = prevP ? prevP.scrollTop : 0;
    var sq = prevQ ? prevQ.scrollTop : 0;

    view.innerHTML = '<div class="page">' +
      '<div class="exam-top card">' +
        '<div class="exam-steps">' + steps + '</div>' +
        '<div class="exam-clock' + (left <= 300 ? ' warn' : '') + '"><span class="label">本部分剩余</span><span class="time" data-exam-clock>' + fmtClock(left) + '</span></div>' +
      '</div>' +
      examContentHtml(p, s) +
      '<div class="exam-foot">' +
        '<button class="btn sm ghost" data-action="exam-prev"' + (idx === 0 ? ' disabled' : '') + '>← 上一部分</button>' +
        '<span class="info">已答客观题 ' + examAnsweredTotal(s) + ' / 55</span>' +
        '<span class="spacer"></span>' +
        '<button class="btn sm ghost" data-action="exam-quit">退出模拟</button>' +
        '<button class="btn primary" data-action="exam-next">' + (isLast ? '交卷' : '下一部分 →') + '</button>' +
      '</div>' +
    '</div>';

    if (s.part === 'listening') bindAudio(view);
    if (s.part === 'reading') bindPassageSelection(view.querySelector('.passage-card'), s.paperId);
    if (s.part === 'reading') bindPassageSelection(view.querySelector('.qpanel'), s.paperId);
    if (s.part === 'listening') bindPassageSelection(view.querySelector('.q-list'), s.paperId);

    var np = view.querySelector('.passage-card');
    var nq = view.querySelector('.qpanel');
    if (np) np.scrollTop = sp;
    if (nq) nq.scrollTop = sq;

    startTicker(function () { examTick(view); });

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-action="exam-next"]'))) { examNext(); return; }
      if ((t = e.target.closest('[data-action="exam-prev"]'))) {
        if (idx > 0) { s.part = EXAM_PARTS[idx - 1].id; examEnsureDeadline(s, s.part); save(); render(); }
        return;
      }
      if (e.target.closest('[data-action="exam-quit"]')) {
        if (window.confirm('退出后本次作答将清空，确定退出整卷模拟吗？')) {
          state.exam.active = null; save(); UI.exam.phase = 'setup'; render();
        }
        return;
      }
      if ((t = e.target.closest('[data-exam-tab]'))) { UI.exam.tab = t.dataset.examTab; render(); return; }

      if (s.part === 'listening') {
        if ((t = e.target.closest('.opt[data-q]'))) {
          var no = t.dataset.q, v = t.dataset.v;
          s.answers.listening[no] = v;
          var card = t.closest('.q-card');
          var all = card.querySelectorAll('.opt');
          for (var i = 0; i < all.length; i++) all[i].classList.toggle('selected', all[i].dataset.v === v);
          save();
          updateExamInfo(view);
          return;
        }
      } else if (s.part === 'reading') {
        var ansObj = s.answers[UI.exam.tab];
        if (UI.exam.tab === 'cloze') {
          if (hasTextSelection()) return;
          if ((t = e.target.closest('[data-blank]'))) {
            UI.exam.activeBlank = (UI.exam.activeBlank === t.dataset.blank) ? null : t.dataset.blank;
            render(true); return;
          }
          if ((t = e.target.closest('[data-word]'))) {
            var key = t.dataset.word;
            var usedAt = null;
            Object.keys(ansObj).forEach(function (k) { if (ansObj[k] === key) usedAt = k; });
            if (usedAt) { delete ansObj[usedAt]; save(); render(true); return; }
            var targetNo = UI.exam.activeBlank;
            if (!targetNo) { for (var n = 26; n <= 35; n++) { if (!ansObj[n]) { targetNo = n; break; } } }
            if (!targetNo) { toast('10 个空都已选，点击已填的空可清除'); return; }
            ansObj[targetNo] = key;
            UI.exam.activeBlank = null;
            save(); render(true); return;
          }
          if ((t = e.target.closest('[data-row]'))) {
            var rno = t.dataset.row;
            if (ansObj[rno]) delete ansObj[rno];
            UI.exam.activeBlank = rno;
            save(); render(true); return;
          }
        } else if (UI.exam.tab === 'careful') {
          if ((t = e.target.closest('.opt[data-q]'))) {
            ansObj[t.dataset.q] = t.dataset.v;
            save(); render(true); return;
          }
        }
      }
    };

    view.onchange = function (e) {
      if (s.part !== 'reading') return;
      var sel = e.target.closest('select[data-q]');
      if (sel) {
        s.answers[UI.exam.tab][sel.dataset.q] = sel.value;
        save(); render(true);
      }
    };

    view.oninput = function (e) {
      if (s.part === 'writing' && e.target.matches('[data-exam-answer="writing"]')) {
        s.answers.writing = e.target.value;
        var wc = view.querySelector('[data-wc]');
        if (wc) wc.textContent = wordCount(s.answers.writing) + ' 词';
        save();
      } else if (s.part === 'translation' && e.target.matches('[data-exam-answer="translation"]')) {
        s.answers.translation = e.target.value;
        var wc2 = view.querySelector('[data-wc]');
        if (wc2) wc2.textContent = wordCount(s.answers.translation) + ' 词';
        save();
      }
    };
  }

  function updateExamInfo(view) {
    var s = state.exam.active;
    if (!s) return;
    var el = view.querySelector('.exam-foot .info');
    if (el) el.textContent = '已答客观题 ' + examAnsweredTotal(s) + ' / 55';
  }

  function examTick(view) {
    var s = state.exam.active;
    if (!s) { stopTicker(); return; }
    var left = Math.max(0, Math.round((s.deadlines[s.part] - Date.now()) / 1000));
    var el = view.querySelector('[data-exam-clock]');
    if (el) el.textContent = fmtClock(left);
    var box = view.querySelector('.exam-clock');
    if (box) box.classList.toggle('warn', left <= 300);
    if (left <= 0) {
      var idx = partIndex(s.part);
      if (idx < EXAM_PARTS.length - 1) {
        var prevName = PART_NAME[EXAM_PARTS[idx].id];
        s.part = EXAM_PARTS[idx + 1].id;
        examEnsureDeadline(s, s.part);
        save();
        toast(prevName + '时间到，已自动进入' + PART_NAME[s.part]);
        render();
      } else {
        stopTicker();
        toast('考试时间到，请点击「交卷」');
      }
    }
  }

  function examNext() {
    var s = state.exam.active;
    if (!s) return;
    var idx = partIndex(s.part);
    if (idx === EXAM_PARTS.length - 1) { examSubmit(); return; }
    s.part = EXAM_PARTS[idx + 1].id;
    examEnsureDeadline(s, s.part);
    save();
    render();
  }

  function examSubmit() {
    var s = state.exam.active;
    if (!s) return;
    if (!window.confirm('确定交卷吗？交卷后客观题自动判分，并进入主观题自评。')) return;
    var p = PAPER_MAP[s.paperId];

    var lisItems = p.listening.questions.map(function (q) {
      var my = s.answers.listening[q.no] || '';
      return { no: q.no, my: my, answer: q.answer, ok: my === q.answer, text: '听力 · 第 ' + q.no + ' 题' };
    });
    var clozeItems = [], matchingItems = [], carefulItems = [];
    var ans = p.reading.banked_cloze.answers;
    for (var no = 26; no <= 35; no++) {
      var my = s.answers.cloze[no] || '';
      clozeItems.push({ no: no, my: my, answer: ans[String(no)], ok: my === ans[String(no)], text: '选词填空 · 第 ' + no + ' 空' });
    }
    p.reading.paragraph_matching.questions.forEach(function (q) {
      var m = s.answers.matching[q.no] || '';
      matchingItems.push({ no: q.no, my: m, answer: q.answer, ok: m === q.answer, text: q.statement });
    });
    p.reading.careful_reading.passages.forEach(function (ps) {
      ps.questions.forEach(function (q) {
        var m = s.answers.careful[q.no] || '';
        carefulItems.push({ no: q.no, my: m, answer: q.answer, ok: m === q.answer, text: q.stem });
      });
    });

    // 错题入库
    lisItems.forEach(function (it) { if (!it.ok) recordWrong(s.paperId, 'listening', it.no, it.my, it.answer, it.text, ''); });
    clozeItems.forEach(function (it) { if (!it.ok) recordWrong(s.paperId, 'reading', it.no, it.my, it.answer, it.text, 'cloze'); });
    matchingItems.forEach(function (it) { if (!it.ok) recordWrong(s.paperId, 'reading', it.no, it.my, it.answer, it.text, 'matching'); });
    carefulItems.forEach(function (it) { if (!it.ok) recordWrong(s.paperId, 'reading', it.no, it.my, it.answer, it.text, 'careful'); });
    save();

    UI.exam.pending = {
      paperId: s.paperId, startedAt: s.startedAt,
      listening: lisItems, cloze: clozeItems, matching: matchingItems, careful: carefulItems,
      writingLevel: '', translationLevel: ''
    };
    UI.exam.phase = 'selfeval';
    render();
  }

  function renderExamSelfEval(view) {
    var pend = UI.exam.pending;
    if (!pend) { UI.exam.phase = 'setup'; renderExamSetup(view); return; }
    var s = state.exam.active;
    var p = PAPER_MAP[pend.paperId];

    function levelGrid(type, field, current) {
      return '<div class="level-grid">' + SELF_LEVELS[type].map(function (lv) {
        return '<button type="button" class="level-btn' + (current === lv.id ? ' active' : '') + '" data-pend="' + field + '" data-level="' + lv.id + '">' +
          '<strong>' + lv.name + '</strong><span class="band">' + lv.band + '</span><span class="desc">' + lv.desc + '</span></button>';
      }).join('') + '</div>';
    }

    view.innerHTML = '<div class="page">' +
      '<header class="page-head"><div><h1>主观题自评</h1><p class="sub">' + esc(p.title) + ' · 客观题已自动判分，最后两步即可生成 710 分制估分报告</p></div></header>' +
      '<div class="two-col">' +
        '<div class="panel card">' +
          '<div class="panel-head"><h3>写作自评</h3><span class="tag">' + wordCount(s ? s.answers.writing : '') + ' 词</span></div>' +
          '<div class="essay" style="max-height:180px;overflow:auto;font-size:14px;color:var(--text-2)">' + esc(s ? s.answers.writing : '') + '</div>' +
          levelGrid('writing', 'writingLevel', pend.writingLevel) +
        '</div>' +
        '<div class="panel card">' +
          '<div class="panel-head"><h3>翻译自评</h3><span class="tag">' + wordCount(s ? s.answers.translation : '') + ' 词</span></div>' +
          '<div class="essay" style="max-height:180px;overflow:auto;font-size:14px;color:var(--text-2)">' + esc(s ? s.answers.translation : '') + '</div>' +
          levelGrid('translation', 'translationLevel', pend.translationLevel) +
        '</div>' +
      '</div>' +
      '<div style="display:flex;gap:10px;margin-top:18px;align-items:center">' +
        '<button class="btn primary" data-action="exam-finish"' + (pend.writingLevel && pend.translationLevel ? '' : ' disabled') + '>生成成绩报告</button>' +
        '<span style="font-size:13px;color:var(--text-3)">需要先为写作和翻译各选一个档位</span>' +
      '</div>' +
    '</div>';

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-pend]'))) {
        pend[t.dataset.pend] = t.dataset.level;
        renderExamSelfEval(view);
        return;
      }
      if (e.target.closest('[data-action="exam-finish"]')) {
        if (!pend.writingLevel || !pend.translationLevel) { toast('请先完成写作和翻译自评'); return; }
        finishExam();
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function finishExam() {
    var pend = UI.exam.pending;
    var p = PAPER_MAP[pend.paperId];
    var lisCorrect = pend.listening.filter(function (i) { return i.ok; }).length;
    var clozeCorrect = pend.cloze.filter(function (i) { return i.ok; }).length;
    var matchingCorrect = pend.matching.filter(function (i) { return i.ok; }).length;
    var carefulCorrect = pend.careful.filter(function (i) { return i.ok; }).length;
    var readCorrect = clozeCorrect + matchingCorrect + carefulCorrect;

    var listenScore = 248.5 * lisCorrect / 25;
    var readScore = 248.5 * readCorrect / 30;
    var writeScore = 106.5 * LEVEL_RATIO[pend.writingLevel];
    var transScore = 106.5 * LEVEL_RATIO[pend.translationLevel];
    var total = Math.round(listenScore + readScore + writeScore + transScore);

    var rep = {
      id: 'r' + Date.now(),
      paperId: pend.paperId,
      ts: Date.now(),
      listening: { correct: lisCorrect, total: 25, score: Math.round(listenScore * 10) / 10 },
      reading: {
        correct: readCorrect, total: 30, score: Math.round(readScore * 10) / 10,
        cloze: { c: clozeCorrect, t: 10 }, matching: { c: matchingCorrect, t: 10 }, careful: { c: carefulCorrect, t: 10 }
      },
      writing: { level: pend.writingLevel, score: Math.round(writeScore * 10) / 10 },
      translation: { level: pend.translationLevel, score: Math.round(transScore * 10) / 10 },
      total: total,
      band: bandOf(total).name
    };
    /* 保留本次作答，供报告页「查看解析」回填你的选项 */
    var ansPack = { listening: {}, cloze: {}, matching: {}, careful: {} };
    ['listening', 'cloze', 'matching', 'careful'].forEach(function (k) {
      pend[k].forEach(function (i) { ansPack[k][i.no] = i.my || ''; });
    });
    rep.answers = ansPack;
    state.exam.reports.push(rep);
    state.exam.active = null;
    save();
    addAttempt({ type: 'exam', paperId: pend.paperId, score: total, total: 710 });
    UI.exam.phase = 'report';
    UI.exam.reportId = rep.id;
    UI.exam.pending = null;
    render();
  }

  function renderExamReport(view, reportId) {
    var rep = null;
    state.exam.reports.forEach(function (r) { if (r.id === reportId) rep = r; });
    if (!rep) rep = state.exam.reports[state.exam.reports.length - 1];
    if (!rep) { UI.exam.phase = 'setup'; renderExamSetup(view); return; }
    var p = PAPER_MAP[rep.paperId] || { title: rep.paperId };
    var band = bandOf(rep.total);

    var wrongItems = [];
    Object.keys(state.wrong).forEach(function (k) {
      var w = state.wrong[k];
      if (w.paperId === rep.paperId && w.ts >= rep.ts - 1000 * 60 * 30) wrongItems.push(w);
    });

    function reportCard(label, score, max, sub) {
      return '<div class="report-card card"><div class="label">' + label + '</div>' +
        '<div class="val">' + score + '<small> / ' + max + '</small></div>' +
        '<div class="sub">' + sub + '</div>' +
        '<div class="bar"><i style="width:' + Math.min(100, pct(score, max)) + '%"></i></div></div>';
    }

    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>成绩报告</h1><p class="sub">' + esc(p.title) + ' · ' + fmtDate(rep.ts) + '</p></div>' +
        '<div class="head-side"><a class="btn sm" href="#/exam" data-action="exam-again">再测一套</a><a class="btn sm ghost" href="#/records">记录中心</a></div>' +
      '</header>' +
      '<div class="report-hero card">' +
        '<div class="report-total"><span class="num">' + rep.total + '</span><span class="den">/ 710</span></div>' +
        '<div class="report-band ' + band.cls + '">' + band.name + '</div>' +
        '<div class="report-meta">710 分制估分 · 主观题按自评档位折算<br>仅供自我参考</div>' +
      '</div>' +
      '<div class="report-grid">' +
        reportCard('听力', rep.listening.score, 248.5, '答对 ' + rep.listening.correct + ' / 25 题') +
        reportCard('阅读', rep.reading.score, 248.5, '答对 ' + rep.reading.correct + ' / 30 题') +
        reportCard('写作', rep.writing.score, 106.5, '自评 ' + (LEVEL_NAME[rep.writing.level] || '')) +
        reportCard('翻译', rep.translation.score, 106.5, '自评 ' + (LEVEL_NAME[rep.translation.level] || '')) +
      '</div>' +
      '<div class="panel card" style="margin-bottom:16px">' +
        '<div class="panel-head"><h3>客观题明细</h3><span class="tag">按答对比例折算</span></div>' +
        '<table class="breakdown">' +
          '<tr><th>部分</th><th class="num">答对</th><th class="num">正确率</th></tr>' +
          '<tr><td>听力 Section A–C</td><td class="num">' + rep.listening.correct + ' / 25</td><td class="num">' + pct(rep.listening.correct, 25) + '%</td></tr>' +
          '<tr><td>阅读 · 选词填空</td><td class="num">' + rep.reading.cloze.c + ' / 10</td><td class="num">' + pct(rep.reading.cloze.c, 10) + '%</td></tr>' +
          '<tr><td>阅读 · 段落匹配</td><td class="num">' + rep.reading.matching.c + ' / 10</td><td class="num">' + pct(rep.reading.matching.c, 10) + '%</td></tr>' +
          '<tr><td>阅读 · 仔细阅读</td><td class="num">' + rep.reading.careful.c + ' / 10</td><td class="num">' + pct(rep.reading.careful.c, 10) + '%</td></tr>' +
        '</table>' +
      '</div>' +
      '<div class="panel card" style="margin-bottom:16px">' +
        '<div class="panel-head"><h3>查看解析</h3><span class="tag">原文划线 + 逐题精析</span></div>' +
        '<div class="ana-entry">' +
          [['listening', '听力 1–25', '25 题'], ['cloze', '选词填空 26–35', '10 题'], ['matching', '段落匹配 36–45', '10 题'], ['careful', '仔细阅读 46–55', '10 题']].map(function (x) {
            return '<button type="button" class="ana-entry-btn" data-anaopen="' + x[0] + '"><strong>' + x[1] + '</strong><span>' + x[2] + ' · 原文划线</span></button>';
          }).join('') +
        '</div>' +
      '</div>' +
      (wrongItems.length
        ? '<div class="panel card"><div class="panel-head"><h3>本次错题</h3><span class="tag">已同步到错题本</span></div>' +
            wrongItems.slice(0, 8).map(function (w) {
              return '<div class="wrong-item"><div class="wrong-main"><div class="wrong-title">' +
                '<span class="pill ' + (w.module === 'listening' ? 'blue' : 'green') + '">' + (w.module === 'listening' ? '听力' : '阅读 · ' + (SUBTYPES[w.subtype] ? SUBTYPES[w.subtype].name : '')) + '</span>' +
                '第 ' + w.no + ' 题</div><div class="wrong-sub">' + esc(w.text) + '</div></div>' +
                '<div class="wrong-ans">你选 <span class="my">' + (w.my || '—') + '</span> → 正确 <span class="ok">' + w.answer + '</span></div></div>';
            }).join('') + '</div>'
        : '<div class="panel card"><div class="panel-head"><h3>本次错题</h3></div><div class="empty">没有错题，漂亮！</div></div>') +
    '</div>';

    view.onclick = function (e) {
      if (e.target.closest('[data-action="exam-again"]')) {
        UI.exam.phase = 'setup';
        render();
      }
      var a = e.target.closest('[data-anaopen]');
      if (a) openAnalysis(rep, a.dataset.anaopen);
    };
    view.onchange = null; view.oninput = null;
  }

  /* 从成绩报告跳到对应题型的「解析模式」（已交卷状态，回填本次作答） */
  function openAnalysis(rep, part) {
    var p = PAPER_MAP[rep.paperId];
    if (!p) return;
    var ans = rep.answers || {};
    if (part === 'listening') {
      var la = ans.listening || {};
      UI.listening = {
        paperId: rep.paperId, phase: 'practice', answers: la, submitted: true,
        startedAt: Date.now(), elapsed: 0, scrollTo: null,
        result: listeningResult(p, la)
      };
      location.hash = '#/listening';
      return;
    }
    var subAns = ans[part] || {};
    UI.reading = {
      subtype: part, paperId: rep.paperId, phase: 'practice', answers: subAns, submitted: true,
      startedAt: Date.now(), elapsed: 0, activeBlank: null, scrollTo: null,
      result: readingGrade(p, part, subAns)
    };
    location.hash = '#/reading';
  }

  /* ================= 记录中心 ================= */
  function renderRecords(view) {
    var tab = UI.records.tab;
    var wrongList = Object.keys(state.wrong).map(function (k) { return state.wrong[k]; }).sort(function (a, b) { return b.ts - a.ts; });
    var reports = state.exam.reports.slice().reverse();
    var st = computeStats();

    var tabs = [
      { id: 'history', label: '练习记录' },
      { id: 'wrong', label: '错题本 (' + wrongList.length + ')' },
      { id: 'reports', label: '模考报告 (' + reports.length + ')' }
    ].map(function (t) {
      return '<button type="button" class="tab' + (tab === t.id ? ' active' : '') + '" data-tab="' + t.id + '">' + t.label + '</button>';
    }).join('');

    var body = '';

    if (tab === 'history') {
      var pts = state.attempts.filter(function (a) { return typeof a.correct === 'number' && a.total; }).map(function (a) {
        return { ratio: a.correct / a.total, label: attemptTitle(a) };
      }).slice(-12);
      var list = state.attempts.slice().reverse().map(function (a) {
        return '<div class="list-row"><div class="list-main"><span class="pill ' + attemptPill(a) + '">' + attemptTitle(a) + '</span>' +
          '<span class="list-sub">' + esc(PAPER_MAP[a.paperId] ? PAPER_MAP[a.paperId].title : a.paperId) + ' · ' + fmtDate(a.ts) + '</span></div>' +
          '<div class="list-score">' + attemptScore(a) + '</div></div>';
      }).join('');
      body = '<div class="stat-grid">' +
          '<div class="stat-card card"><div class="stat-label">练习次数</div><div class="stat-value">' + state.attempts.length + '</div><div class="stat-sub">含模考 ' + st.exams + ' 次</div></div>' +
          '<div class="stat-card card"><div class="stat-label">阅读正确率</div><div class="stat-value">' + (st.reading.total ? pct(st.reading.correct, st.reading.total) + '<small>%</small>' : '—') + '</div><div class="stat-sub">' + (st.reading.n ? st.reading.correct + ' / ' + st.reading.total + ' 题' : '暂无数据') + '</div></div>' +
          '<div class="stat-card card"><div class="stat-label">听力正确率</div><div class="stat-value">' + (st.listening.total ? pct(st.listening.correct, st.listening.total) + '<small>%</small>' : '—') + '</div><div class="stat-sub">' + (st.listening.n ? st.listening.correct + ' / ' + st.listening.total + ' 题' : '暂无数据') + '</div></div>' +
          '<div class="stat-card card"><div class="stat-label">错题</div><div class="stat-value">' + wrongList.length + '<small>道</small></div><div class="stat-sub">自动收录，可回看</div></div>' +
        '</div>' +
        '<div class="chart-card card"><div class="panel-head"><h3>正确率曲线</h3><span class="tag">最近 ' + pts.length + ' 次客观题练习</span></div>' + accuracyChart(pts) + '</div>' +
        '<div class="recent card">' + (list || '<div class="empty">还没有练习记录</div>') + '</div>';
    } else if (tab === 'wrong') {
      var filters = [['all', '全部'], ['listening', '听力'], ['cloze', '阅读 · 选词填空'], ['matching', '阅读 · 段落匹配'], ['careful', '阅读 · 仔细阅读']].map(function (f) {
        return '<button type="button" class="filter-chip' + (UI.records.filter === f[0] ? ' active' : '') + '" data-filter="' + f[0] + '">' + f[1] + '</button>';
      }).join('');
      var items = wrongList.filter(function (w) {
        if (UI.records.filter === 'all') return true;
        if (UI.records.filter === 'listening') return w.module === 'listening';
        return w.module === 'reading' && w.subtype === UI.records.filter;
      });
      body = '<div class="filters">' + filters + '</div>' +
        '<div class="card">' + (items.length ? items.map(function (w) {
          var key = wrongKey(w.paperId, w.module, w.no);
          var label = w.module === 'listening' ? '听力' : ('阅读 · ' + (SUBTYPES[w.subtype] ? SUBTYPES[w.subtype].name : ''));
          return '<div class="wrong-item"><div class="wrong-main">' +
            '<div class="wrong-title"><span class="pill ' + (w.module === 'listening' ? 'blue' : 'green') + '">' + label + '</span>' +
            esc(PAPER_MAP[w.paperId] ? PAPER_MAP[w.paperId].title : w.paperId) + ' · 第 ' + w.no + ' 题</div>' +
            '<div class="wrong-sub">' + esc(w.text) + '</div></div>' +
            '<div class="wrong-ans">你选 <span class="my">' + (w.my || '—') + '</span> → 正确 <span class="ok">' + w.answer + '</span></div>' +
            '<button type="button" class="btn sm" data-review="' + esc(key) + '">回看</button></div>';
        }).join('') : '<div class="empty">错题本是空的，继续保持</div>') + '</div>';
    } else {
      body = '<div class="card">' + (reports.length ? reports.map(function (r) {
        var b = bandOf(r.total);
        return '<div class="list-row"><div class="list-main"><span class="pill ' + (b.cls === 'bad' ? 'red' : (b.cls === 'ok' ? 'blue' : 'green')) + '">' + b.name + '</span>' +
          '<span class="list-title">' + esc(PAPER_MAP[r.paperId] ? PAPER_MAP[r.paperId].title : r.paperId) + '</span>' +
          '<span class="list-sub">' + fmtDate(r.ts) + '</span></div>' +
          '<div class="list-score">' + r.total + ' / 710</div>' +
          '<button type="button" class="btn sm" data-report="' + r.id + '">查看报告</button></div>';
      }).join('') : '<div class="empty">还没有模考报告，去完成一次整卷模拟吧</div>') + '</div>';
    }

    view.innerHTML = '<div class="page">' +
      '<header class="page-head"><div><h1>记录中心</h1><p class="sub">练习记录、错题本与模考报告都保存在本机</p></div></header>' +
      '<div class="tabs">' + tabs + '</div>' +
      body +
    '</div>';

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-tab]'))) { UI.records.tab = t.dataset.tab; render(); return; }
      if ((t = e.target.closest('[data-filter]'))) { UI.records.filter = t.dataset.filter; render(); return; }
      if ((t = e.target.closest('[data-review]'))) { openReview(t.dataset.review); return; }
      if ((t = e.target.closest('[data-report]'))) {
        UI.exam.phase = 'report'; UI.exam.reportId = t.dataset.report;
        if (route() === 'exam') render(); else location.hash = '#/exam';
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function accuracyChart(pts) {
    if (pts.length < 2) return '<div class="empty">再完成 1 次客观题练习，这里会显示正确率曲线</div>';
    var W = 720, H = 190, L = 40, R = 16, T = 14, B = 26;
    var innerW = W - L - R, innerH = H - T - B;
    var n = pts.length;
    var stepX = innerW / (n - 1);
    var coords = pts.map(function (p, i) {
      return { x: L + stepX * i, y: T + innerH * (1 - p.ratio), p: p };
    });
    var line = coords.map(function (c, i) { return (i ? 'L' : 'M') + c.x.toFixed(1) + ' ' + c.y.toFixed(1); }).join(' ');
    var area = line + ' L' + (L + innerW).toFixed(1) + ' ' + (T + innerH) + ' L' + L + ' ' + (T + innerH) + ' Z';
    var dots = coords.map(function (c) {
      return '<circle cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="4" fill="#3d5af1"/>';
    }).join('');
    var grid = [0, 0.5, 1].map(function (v) {
      var y = T + innerH * (1 - v);
      return '<line x1="' + L + '" y1="' + y + '" x2="' + (W - R) + '" y2="' + y + '" stroke="#e4e8f2" stroke-dasharray="3 4"/>' +
        '<text x="' + (L - 8) + '" y="' + (y + 4) + '" text-anchor="end" font-size="11" fill="#8b94a9">' + Math.round(v * 100) + '%</text>';
    }).join('');
    return '<svg class="chart-svg" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none">' + grid +
      '<path d="' + area + '" fill="rgba(61,90,241,.08)"/>' +
      '<path d="' + line + '" fill="none" stroke="#3d5af1" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>' +
      dots + '</svg>';
  }

  function guessSubtype(no) {
    if (no >= 26 && no <= 35) return 'cloze';
    if (no >= 36 && no <= 45) return 'matching';
    return 'careful';
  }

  function listeningResult(p, answers) {
    var items = p.listening.questions.map(function (q) {
      var my = answers[q.no] || '';
      return { no: q.no, my: my, answer: q.answer, ok: my === q.answer, text: '听力 · 第 ' + q.no + ' 题' };
    });
    return { items: items, correct: items.filter(function (i) { return i.ok; }).length, total: items.length };
  }

  function openReview(key) {
    var it = state.wrong[key];
    if (!it) return;
    var p = PAPER_MAP[it.paperId];
    if (it.module === 'listening') {
      var la = {};
      la[it.no] = it.my || '';
      UI.listening = { paperId: it.paperId, phase: 'practice', answers: la, submitted: true, startedAt: Date.now(), elapsed: 0, result: p ? listeningResult(p, la) : null, scrollTo: it.no };
      if (route() === 'listening') render(); else location.hash = '#/listening';
    } else {
      var sub = it.subtype || guessSubtype(it.no);
      var ra = {};
      ra[it.no] = it.my || '';
      UI.reading = { subtype: sub, paperId: it.paperId, phase: 'practice', answers: ra, submitted: true, startedAt: Date.now(), elapsed: 0, activeBlank: null, result: p ? readingGrade(p, sub, ra) : null, scrollTo: it.no };
      if (route() === 'reading') render(); else location.hash = '#/reading';
    }
  }

  /* ================= 划线 / 荧光笔 / 生词标记 ================= */
  var NOTE_COLORS = ['red', 'blue', 'green', 'amber', 'purple'];
  var HL_COLORS = ['yellow', 'green', 'blue', 'pink', 'purple'];
  var selCtx = null;
  var JT_SPEEDS = [0.3, 0.5, 0.75, 1, 1.25, 1.5];
  var jtKeyHandler = null;

  function notesFor(paperId, block) {
    return state.notes[paperId + '|' + block] || [];
  }
  function overlaps(list, start, end) {
    return list.some(function (a) { return a.start < end && a.end > start; });
  }
  function annotateText(text, list) {
    if (!list || !list.length) return esc(text);
    var arr = list.slice().sort(function (a, b) { return a.start - b.start; });
    var out = '', pos = 0;
    arr.forEach(function (a) {
      if (a.start < pos || a.start >= a.end || a.end > text.length) return;
      out += esc(text.slice(pos, a.start));
      out += '<span class="anno ' + (a.style === 'hl' ? 'hl' : a.style) + (a.color ? ' c-' + a.color : '') + '"' +
        (a.evno ? ' data-evno="' + a.evno + '"' : '') + '>' + esc(text.slice(a.start, a.end)) + '</span>';
      pos = a.end;
    });
    out += esc(text.slice(pos));
    return out;
  }

  /* ================= 答案解析 ================= */
  var ANA = window.CET6_ANALYSIS || {};

  function anaFor(paperId, no) {
    var m = ANA[paperId];
    return m ? (m[String(no)] || null) : null;
  }
  /* 原文依据的划线（按 block 取该段落里的依据句） */
  function evNotes(paperId, block) {
    var m = ANA[paperId];
    if (!m) return [];
    var map = {}, order = [];
    Object.keys(m).forEach(function (no) {
      var a = m[no];
      if (a && a.blk === block && typeof a.s === 'number' && typeof a.e === 'number') {
        var k = a.s + '-' + a.e;
        if (!map[k]) {
          map[k] = { start: a.s, end: a.e, style: 'ev', color: '', evno: [String(no)] };
          order.push(k);
        } else {
          map[k].evno.push(String(no));
        }
      }
    });
    return order.map(function (k) {
      var o = map[k];
      o.evno = o.evno.join(' ');
      return o;
    });
  }
  function withEv(notes, paperId, block, submitted) {
    if (!submitted) return notes;
    return (notes || []).concat(evNotes(paperId, block));
  }

  function anaBlockHtml(paperId, no, opt) {
    var a = anaFor(paperId, no);
    if (!a) return '';
    var o = opt || {};
    var loc = '';
    if (a.ev && !o.noLoc) {
      loc = o.listen
        ? '<button type="button" class="ana-loc" data-jtgo="' + esc(paperId) + ':' + String(a.blk || '').replace('l:', '') + '">去精听这句</button>'
        : '<button type="button" class="ana-loc" data-evloc="' + no + '">在原文定位</button>';
    }
    return '<div class="q-ana">' +
      '<div class="ana-head"><span class="ana-tag">' + esc(a.t || '解析') + '</span>' + loc + '</div>' +
      '<p class="ana-text">' + esc(a.a) + '</p>' +
      (a.ev
        ? '<div class="ana-ev"><span class="ana-ev-t">原文依据</span><p class="ana-ev-en">' + esc(a.ev) + '</p>' +
            (a.zh ? '<p class="ana-ev-zh">' + esc(a.zh) + '</p>' : '') + '</div>'
        : '') +
    '</div>';
  }

  function anaToggleHtml(paperId, no, opt) {
    if (!anaFor(paperId, no)) return '';
    return '<div class="ana-wrap">' +
      '<button type="button" class="ana-btn" data-ana="' + no + '">查看解析</button>' +
      anaBlockHtml(paperId, no, opt) +
    '</div>';
  }

  /* 点「查看解析 / 展开全部解析」：只切 DOM，不重渲染（避免打断音频与滚动位置） */
  /* 只让「当前这一题」的原文依据句亮起来：换一题，荧光笔就跟着挪过去 */
  function focusEv(view, no, scroll) {
    var i;
    var olds = view.querySelectorAll('.anno.ev.focus');
    for (i = 0; i < olds.length; i++) olds[i].classList.remove('focus');
    var cards = view.querySelectorAll('[data-qno].ev-on');
    for (i = 0; i < cards.length; i++) cards[i].classList.remove('ev-on');
    var hits = view.querySelectorAll('.anno.ev[data-evno~="' + no + '"]');
    for (i = 0; i < hits.length; i++) hits[i].classList.add('focus');
    var card = view.querySelector('[data-qno="' + no + '"]');
    if (card && card.classList) card.classList.add('ev-on');
    if (scroll && hits.length && hits[0].scrollIntoView) hits[0].scrollIntoView({ block: 'center' });
    return hits.length;
  }

  function handleAnaClick(view, e) {
    var t = e.target.closest('[data-ana]');
    if (t) {
      var wrap = t.closest('.ana-wrap');
      if (!wrap) return true;
      var open = wrap.classList.toggle('open');
      t.textContent = open ? '收起解析' : '查看解析';
      if (open) focusEv(view, t.dataset.ana, false);
      return true;
    }
    var a = e.target.closest('[data-anaall]');
    if (a) {
      var openAll = a.dataset.anaall !== 'close';
      var wraps = view.querySelectorAll('.ana-wrap');
      for (var i = 0; i < wraps.length; i++) {
        wraps[i].classList.toggle('open', openAll);
        var b = wraps[i].querySelector('.ana-btn');
        if (b) b.textContent = openAll ? '收起解析' : '查看解析';
      }
      a.dataset.anaall = openAll ? 'close' : 'open';
      a.textContent = openAll ? '收起全部解析' : '展开全部解析';
      return true;
    }
    return false;
  }

  function anaAllBtn(paperId, nos) {
    var has = false, allOpen = true;
    nos.forEach(function (no) {
      if (!anaFor(paperId, no)) return;
      has = true;
      if (!isAnaOpen(paperId, no)) allOpen = false;
    });
    if (!has) return '';
    return '<button class="btn sm" data-anaall="' + (allOpen ? 'close' : 'open') + '">' +
      (allOpen ? '收起全部解析' : '展开全部解析') + '</button>';
  }
  function toggleAnaAll(paperId, nos, open) {
    nos.forEach(function (no) {
      if (!anaFor(paperId, no)) return;
      if (open) UI.anaOpen[anaKey(paperId, no)] = true;
      else delete UI.anaOpen[anaKey(paperId, no)];
    });
  }
  function toggleAna(paperId, no) {
    var k = anaKey(paperId, no);
    if (UI.anaOpen[k]) delete UI.anaOpen[k];
    else UI.anaOpen[k] = true;
  }
  function blockSourceText(paperId, block) {
    if (block.indexOf('jt:') === 0) {
      var jtParts = block.split(':');
      var jtIdx = parseInt(jtParts[2], 10);
      var jtAll = (window.CET6_JINGTING || []);
      for (var js = 0; js < jtAll.length; js++) {
        if (jtAll[js].id !== paperId) continue;
        var jtSeg = jtAll[js].segments[jtIdx];
        return jtSeg ? (jtParts[1] === 'zh' ? jtSeg.zh : jtSeg.en) : '';
      }
      return '';
    }
    var p = PAPER_MAP[paperId];
    if (block === 'tr:zh') return (p && p.translation) ? p.translation.source_zh : '';
    if (block === 'tr:en') return (p && p.translation) ? (p.translation.reference_en || '') : '';
    if (!p) return '';
    if (block === 'z') return (p.reading && p.reading.banked_cloze) ? (p.reading.banked_cloze.passage || '') : '';
    if (block.indexOf('w:') === 0) {
      var wkey = block.slice(2);
      var bank = (p.reading && p.reading.banked_cloze && p.reading.banked_cloze.word_bank) || [];
      for (var wi = 0; wi < bank.length; wi++) if (bank[wi].key === wkey) return bank[wi].word;
      return '';
    }
    if (block.indexOf('m:') === 0) {
      var label = block.slice(2);
      var paras = p.reading.paragraph_matching.paragraphs;
      for (var i = 0; i < paras.length; i++) if (paras[i].label === label) return paras[i].text;
      return '';
    }
    if (block.indexOf('c:') === 0) {
      var idx = parseInt(block.slice(2), 10);
      var ps = p.reading.careful_reading.passages[idx];
      return ps ? ps.text : '';
    }
    if (block.indexOf('s:') === 0) {
      var sno = parseInt(block.slice(2), 10), stem = '';
      (p.reading.careful_reading.passages || []).forEach(function (ps) {
        (ps.questions || []).forEach(function (x) { if (x.no === sno && x.stem) stem = x.stem; });
      });
      if (!stem && p.reading.paragraph_matching) {
        (p.reading.paragraph_matching.questions || []).forEach(function (x) {
          if (x.no === sno && x.statement) stem = x.statement;
        });
      }
      return stem;
    }
    if (block.indexOf('o:') === 0) {
      var seg = block.split(':');
      var qno = parseInt(seg[1], 10), okey = seg[2];
      var oi = 'ABCD'.indexOf(okey);
      var qq = null;
      (p.listening.questions || []).forEach(function (x) { if (x.no === qno) qq = x; });
      if (!qq) {
        (p.reading.careful_reading.passages || []).forEach(function (ps2) {
          (ps2.questions || []).forEach(function (x) { if (x.no === qno) qq = x; });
        });
      }
      return (qq && qq.options && qq.options[oi] != null) ? qq.options[oi] : '';
    }
    return '';
  }
  function addNote(paperId, block, start, end, style, color, text) {
    var key = paperId + '|' + block;
    var list = (state.notes[key] || []).filter(function (a) { return a.end <= start || a.start >= end; });
    list.push({ id: 'n' + Date.now() + Math.floor(Math.random() * 1000), start: start, end: end, style: style, color: color, text: text, ts: Date.now() });
    state.notes[key] = list;
    save();
  }
  function sentenceAround(text, start, end) {
    var s = 0, e = text.length, re = /[.!?]["')\]]?\s+/g, m;
    while ((m = re.exec(text))) {
      var cut = m.index + m[0].length;
      if (cut <= start) s = cut;
      else if (cut > end) { e = cut; break; }
    }
    return text.slice(s, e).trim();
  }

  /* ================= 词典 / 释义 ================= */
  var DICT = (window.CET6_DICT && window.CET6_DICT.w) ? window.CET6_DICT : { w: {}, f: {} };
  var FORM_LABELS = { p: '过去式', d: '过去分词', i: '现在分词', '3': '第三人称单数', s: '复数', r: '比较级', t: '最高级' };
  var FORM_ONLY_RE = /^[A-Za-z][A-Za-z'’\-]*的(过去式|过去分词|复数|第三人称单数|现在分词|比较级|最高级)([和，,、].*)?$/;

  function cleanWord(w) {
    return String(w == null ? '' : w).trim().toLowerCase().replace(/[’]/g, "'").replace(/^[^a-z]+|[^a-z]+$/g, '');
  }
  function sensesOf(entry) {
    return String(entry[1] || '').split('\n').map(function (x) { return x.trim(); }).filter(Boolean);
  }
  function formInfo(w) {
    var v = DICT.f && DICT.f[w];
    if (!v) return null;
    var i = v.indexOf(':');
    var lemma = i < 0 ? v : v.slice(0, i);
    var types = i < 0 ? '' : v.slice(i + 1).split(',');
    var labels = types.map(function (t) { return FORM_LABELS[t] || ''; }).filter(Boolean);
    return { lemma: lemma, labels: labels };
  }
  function formNote(q, info) {
    if (!info) return '';
    return q + ' 是 ' + info.lemma + ' 的' + (info.labels.length ? info.labels.join(' / ') : '变化形式');
  }
  function makeEntry(word, note) {
    var e = DICT.w[word];
    if (!e) return null;
    return { ok: true, word: word, phonetic: e[0] || '', senses: sensesOf(e), note: note || '' };
  }
  /* 部分词形在 ECDICT 里有独立词条，但释义只是「take的过去式」这种提示 */
  function isFormOnlyWord(w) {
    var e = DICT.w[w];
    if (!e) return false;
    var lines = sensesOf(e);
    return lines.length > 0 && lines.every(function (l) { return FORM_ONLY_RE.test(l); });
  }
  function dictDirect(w) {
    var info = formInfo(w);
    var exact = DICT.w[w];
    if (exact && !isFormOnlyWord(w)) return makeEntry(w, info ? formNote(w, info) : '');
    if (info && DICT.w[info.lemma]) return makeEntry(info.lemma, formNote(w, info));
    if (exact) return makeEntry(w, '');
    return null;
  }
  /* 词形索引没覆盖时按常见词尾规则反推原形 */
  function inflectionCandidates(w) {
    var out = [];
    function add(x) { if (x && x.length >= 2 && x !== w && out.indexOf(x) < 0) out.push(x); }
    if (/ies$/.test(w)) add(w.slice(0, -3) + 'y');
    if (/ied$/.test(w)) add(w.slice(0, -3) + 'y');
    if (/es$/.test(w)) add(w.slice(0, -2));
    if (/s$/.test(w)) add(w.slice(0, -1));
    if (/ed$/.test(w)) {
      var b = w.slice(0, -2); add(b); add(b + 'e');
      if (/([bcdfgklmnprstvz])\1$/.test(b)) add(b.slice(0, -1));
    }
    if (/ing$/.test(w)) {
      var g = w.slice(0, -3); add(g); add(g + 'e');
      if (/([bcdfgklmnprstvz])\1$/.test(g)) add(g.slice(0, -1));
    }
    if (/er$/.test(w)) { var r = w.slice(0, -2); add(r); add(r + 'e'); if (/i$/.test(r)) add(r.slice(0, -1) + 'y'); }
    if (/est$/.test(w)) { var t = w.slice(0, -3); add(t); add(t + 'e'); if (/i$/.test(t)) add(t.slice(0, -1) + 'y'); }
    if (/ily$/.test(w)) add(w.slice(0, -3) + 'y');
    if (/ly$/.test(w)) add(w.slice(0, -2));
    return out;
  }
  function dictLookup(raw) {
    var query = cleanWord(raw);
    if (!query) return { ok: false, query: String(raw == null ? '' : raw), word: '' };
    function finish(entry, alias) {
      if (!entry) return null;
      entry.query = query;
      if (alias) entry.note = (entry.note ? entry.note + '；' : '') + query + ' 是 ' + alias + ' 的变形';
      return entry;
    }
    var tries = [];
    if (/'s$/.test(query)) tries.push(query.slice(0, -2));
    tries.push(query);
    for (var i = 0; i < tries.length; i++) {
      var hit = dictDirect(tries[i]);
      if (hit) return finish(hit);
    }
    if (query.indexOf('-') > 0) {
      var parts = query.split('-');
      for (var p = 0; p < parts.length; p++) {
        if (parts[p].length < 2) continue;
        var ph = dictDirect(parts[p]);
        if (ph) return finish(ph, parts[p]);
      }
    }
    var cands = inflectionCandidates(query);
    for (var k = 0; k < cands.length; k++) {
      var fh = dictDirect(cands[k]) || makeEntry(cands[k], '');
      if (fh) return finish(fh, cands[k]);
    }
    return { ok: false, query: query, word: query };
  }

  function speechAvailable() {
    return !!(window.speechSynthesis && typeof window.SpeechSynthesisUtterance === 'function');
  }
  function nativeSpeechPlugin() {
    var cap = window.Capacitor;
    var plugin = cap && cap.Plugins && cap.Plugins.WordSpeech;
    return (plugin && typeof plugin.speak === 'function') ? plugin : null;
  }
  /* 单词发音：优先在线真人词典发音（有道公开发音接口），拿不到音频时回退 Android 原生 TTS / 浏览器语音合成 */
  var wordAudioEl = null;
  var wordAudioTimer = null;
  function stopWordAudio() {
    if (wordAudioTimer) { clearTimeout(wordAudioTimer); wordAudioTimer = null; }
    if (wordAudioEl) {
      try { wordAudioEl.pause(); } catch (e) { /* ignore */ }
      wordAudioEl = null;
    }
  }
  function playOnlineWordAudio(word, done) {
    var AudioCtor = window.Audio;
    if (typeof AudioCtor !== 'function') { done(false); return; }
    var url = 'https://dict.youdao.com/dictvoice?audio=' + encodeURIComponent(word) + '&type=2';
    var finished = false;
    function finish(ok) {
      if (finished) return;
      finished = true;
      if (wordAudioTimer) { clearTimeout(wordAudioTimer); wordAudioTimer = null; }
      done(ok);
    }
    try {
      stopWordAudio();
      var a = new AudioCtor(url);
      wordAudioEl = a;
      a.preload = 'auto';
      if (typeof a.addEventListener === 'function') {
        a.addEventListener('error', function () {
          if (wordAudioEl === a) wordAudioEl = null;
          finish(false);
        });
      }
      wordAudioTimer = setTimeout(function () {
        try { a.pause(); } catch (e) { /* ignore */ }
        if (wordAudioEl === a) wordAudioEl = null;
        finish(false);
      }, 3000);
      var pr = a.play();
      if (pr && typeof pr.then === 'function') {
        pr.then(function () { finish(true); }, function () {
          if (wordAudioEl === a) wordAudioEl = null;
          finish(false);
        });
      } else {
        finish(true);
      }
    } catch (e) { finish(false); }
  }
  function speakFallback(word) {
    var plugin = nativeSpeechPlugin();
    if (plugin) {
      try {
        var ret = plugin.speak({ text: word, lang: 'en-US' });
        if (ret && typeof ret.catch === 'function') ret.catch(function () { /* ignore */ });
        return;
      } catch (e) { /* ignore */ }
    }
    if (!speechAvailable()) { toast('暂无网络发音，且当前设备不支持离线朗读'); return; }
    try {
      if (window.speechSynthesis.cancel) window.speechSynthesis.cancel();
      var u = new window.SpeechSynthesisUtterance(word);
      u.lang = 'en-US';
      u.rate = 0.9;
      window.speechSynthesis.speak(u);
    } catch (e) { toast('朗读失败'); }
  }
  function speakWord(word) {
    if (!word) return;
    var w = cleanWord(word) || String(word).trim();
    playOnlineWordAudio(w, function (ok) {
      if (!ok) speakFallback(w);
    });
  }

  function defHtml(entry, opt) {
    var o = opt || {};
    if (!entry || !entry.ok) {
      return '<div class="def-empty"><b>' + esc((entry && entry.query) || '') + '</b> 未收录' +
        '<span>可能是专有名词、超纲词或拼写有误</span></div>';
    }
    var list = entry.senses.map(function (s) {
      var m = /^([a-z]+\.(?:\s*[a-z]+\.)*)\s*(.*)$/i.exec(s);
      if (m && m[2]) return '<li><span class="def-pos">' + esc(m[1]) + '</span><span class="def-zh">' + esc(m[2]) + '</span></li>';
      return '<li><span class="def-zh">' + esc(s) + '</span></li>';
    }).join('');
    var body = (entry.note ? '<div class="def-note">' + esc(entry.note) + '</div>' : '') +
      '<ul class="def-senses">' + list + '</ul>';
    if (o.sensesOnly) return body;
    var speak = o.noSpeak ? '' :
      '<button type="button" class="def-speak" data-speak="' + esc(entry.word) + '" aria-label="朗读 ' + esc(entry.word) + '" title="朗读">🔊</button>';
    var head = '<div class="def-head"><span class="def-word">' + esc(entry.word) + '</span>' +
      (entry.phonetic ? '<span class="def-ph">/' + esc(entry.phonetic) + '/</span>' : '') + speak + '</div>';
    return '<div class="def-card">' + head + body + '</div>';
  }

  /* 划词释义弹层：点悬浮条「🔍 释义」时出现 */
  var wordPopCtx = null;
  function initWordPop() {
    if (document.getElementById('wordPop')) return;
    var pop = document.createElement('div');
    pop.id = 'wordPop';
    pop.className = 'word-pop';
    if (pop.setAttribute) pop.setAttribute('role', 'dialog');
    document.body.appendChild(pop);
    pop.addEventListener('click', function (e) {
      var t;
      if ((t = e.target.closest('[data-speak]'))) { speakWord(t.dataset.speak); return; }
      if ((t = e.target.closest('[data-pop-close]'))) { hideWordPop(); return; }
      if ((t = e.target.closest('[data-pop-add]'))) {
        if (!wordPopCtx) return;
        var w = wordPopCtx.word;
        if (addVocabEntry(w, wordPopCtx.paperId, wordPopCtx.block, wordPopCtx.start, wordPopCtx.end)) {
          toast('已加入生词本：' + w);
        } else {
          toast('「' + w + '」已在生词本里');
        }
        hideWordPop();
      }
    });
  }
  function hideWordPop() {
    var pop = document.getElementById('wordPop');
    if (pop) { pop.classList.remove('show'); pop.innerHTML = ''; }
    wordPopCtx = null;
  }
  function showWordPop(entry, rect, ctx) {
    initWordPop();
    var pop = document.getElementById('wordPop');
    if (!pop) return;
    wordPopCtx = ctx || null;
    var addBtn = '';
    if (ctx && ctx.canAdd) {
      addBtn = vocabHas(ctx.word)
        ? '<span class="pop-added">✓ 已在生词本</span>'
        : '<button type="button" class="btn sm primary" data-pop-add="1">🔖 加入生词本</button>';
    }
    pop.innerHTML = defHtml(entry) +
      '<div class="pop-actions">' + addBtn +
      '<button type="button" class="btn sm ghost" data-pop-close="1">关闭</button></div>';
    pop.classList.add('show');
    if (!rect || !(window.innerWidth > 640)) return;
    var vw = window.innerWidth || 1024;
    var pw = pop.offsetWidth || 320, ph = pop.offsetHeight || 220;
    var left = rect.left + rect.width / 2;
    left = Math.max(pw / 2 + 8, Math.min(vw - pw / 2 - 8, left));
    pop.style.left = left + 'px';
    if (rect.top - ph - 14 < 8) {
      pop.style.top = (rect.bottom + 12) + 'px';
      pop.style.transform = 'translate(-50%, 0)';
    } else {
      pop.style.top = (rect.top - 12) + 'px';
      pop.style.transform = 'translate(-50%, -100%)';
    }
  }
  function showSelectedWordDef() {
    if (!selCtx) return;
    var raw = selCtx.text.trim();
    if (!/^[A-Za-z][A-Za-z'’\-]*$/.test(raw)) { toast('请只选中一个英文单词'); return; }
    var entry = dictLookup(raw);
    var ctx = {
      word: raw.toLowerCase(), canAdd: true,
      paperId: selCtx.paperId, block: selCtx.block, start: selCtx.start, end: selCtx.end
    };
    var rect = selCtx.rect || null;
    hideSelBar();
    showWordPop(entry, rect, ctx);
  }

  function initSelBar() {
    if (document.getElementById('selBar')) return;
    var bar = document.createElement('div');
    bar.id = 'selBar';
    bar.className = 'sel-bar';
    bar.innerHTML =
      '<div class="sel-row"><span class="sel-label">划线</span>' +
        '<button type="button" class="sel-style" data-note="style-line" title="直线">─</button>' +
        '<button type="button" class="sel-style" data-note="style-wave" title="波浪线">〰</button>' +
        '<button type="button" class="sel-style" data-note="style-dash" title="虚线">┄</button>' +
        '<span class="sel-sep"></span>' +
        NOTE_COLORS.map(function (c) { return '<button type="button" class="sel-dot c-' + c + '" data-note="line-' + c + '" title="' + c + '"></button>'; }).join('') +
      '</div>' +
      '<div class="sel-row"><span class="sel-label">荧光笔</span>' +
        HL_COLORS.map(function (c) { return '<button type="button" class="sel-dot hl c-' + c + '" data-note="hl-' + c + '" title="' + c + '"></button>'; }).join('') +
      '</div>' +
      '<div class="sel-row sel-row-act">' +
        '<button type="button" class="sel-word sel-tr" data-note="tr">🔍 释义</button>' +
        '<button type="button" class="sel-word" data-note="word">🔖 标记生词</button>' +
        '<button type="button" class="sel-clear" data-note="clear">🧽 清除</button>' +
        '<span class="spacer"></span>' +
        '<button type="button" class="sel-close" data-note="close" title="关闭">✕</button>' +
      '</div>';
    document.body.appendChild(bar);
    bar.addEventListener('mousedown', function (e) { e.preventDefault(); });
    bar.addEventListener('click', function (e) {
      var t = e.target.closest('[data-note]');
      if (!t) return;
      var act = t.dataset.note;
      if (act === 'close') { hideSelBar(); return; }
      if (act === 'tr') { showSelectedWordDef(); return; }
      if (act === 'word') { markSelectedWord(); return; }
      if (act === 'clear') { clearSelNotes(); return; }
      if (act.indexOf('style-') === 0) { UI.selStyle = act.slice(6); applySelNote(UI.selStyle, UI.selColor); return; }
      if (act.indexOf('line-') === 0) { UI.selColor = act.slice(5); applySelNote(UI.selStyle, UI.selColor); return; }
      if (act.indexOf('hl-') === 0) { applySelNote('hl', act.slice(3)); return; }
    });
  }

  function hideSelBar() {
    var bar = document.getElementById('selBar');
    if (bar) bar.classList.remove('show');
  }

  function showSelBar(rect, ctx) {
    var bar = document.getElementById('selBar');
    if (!bar) return;
    var isWord = /^[A-Za-z][A-Za-z'’\-]*$/.test(ctx.text.trim());
    var trBtn = bar.querySelector('.sel-tr');
    if (trBtn) trBtn.style.display = isWord ? '' : 'none';
    bar.querySelector('.sel-word').style.display = isWord ? '' : 'none';
    bar.querySelector('.sel-clear').style.display = ctx.overlap ? '' : 'none';
    Array.prototype.forEach.call(bar.querySelectorAll('.sel-style'), function (b) {
      b.classList.toggle('active', b.dataset.note === 'style-' + UI.selStyle);
    });
    Array.prototype.forEach.call(bar.querySelectorAll('.sel-dot'), function (b) {
      b.classList.toggle('active', b.dataset.note === 'line-' + UI.selColor);
    });
    bar.classList.add('show');
    var vw = window.innerWidth || 1024;
    var left = rect.left + rect.width / 2;
    var bw = bar.offsetWidth || 320, bh = bar.offsetHeight || 108;
    left = Math.max(bw / 2 + 8, Math.min(vw - bw / 2 - 8, left));
    bar.style.left = left + 'px';
    if (rect.top - bh - 14 < 8) {
      bar.style.top = (rect.bottom + 12) + 'px';
      bar.style.transform = 'translate(-50%, 0)';
    } else {
      bar.style.top = (rect.top - 12) + 'px';
      bar.style.transform = 'translate(-50%, -100%)';
    }
  }

  function bindPassageSelection(root, paperId) {
    if (!root) return;
    root._cet6PaperId = paperId;
    if (selectionRoots.indexOf(root) < 0) selectionRoots.push(root);
    function schedule() {
      setTimeout(function () { handlePassageSelection(root, paperId); }, 10);
    }
    root.addEventListener('mouseup', schedule);
    root.addEventListener('touchend', schedule);
    root.addEventListener('keyup', schedule);
  }

  function handleAnySelection() {
    var sel = window.getSelection ? window.getSelection() : null;
    if (!sel || sel.isCollapsed || !sel.rangeCount) { hideSelBar(); return; }
    var range = sel.getRangeAt(0);
    for (var i = selectionRoots.length - 1; i >= 0; i--) {
      var root = selectionRoots[i];
      if (root.isConnected === false) { selectionRoots.splice(i, 1); continue; }
      if (root.contains(range.commonAncestorContainer)) {
        handlePassageSelection(root, root._cet6PaperId);
        return;
      }
    }
  }

  /* 选词填空原文里的 ___26___ 在页面上是按钮，DOM 文本长度与原文不一致。
     计算选区偏移时按 data-raw 还原占位符长度，保证标注仍落在原文正确位置。 */
  function clozeRawLength(fragment) {
    var len = 0;
    (function walk(node) {
      if (node.nodeType === 3) { len += (node.nodeValue || '').length; return; }
      if (node.nodeType !== 1 && node.nodeType !== 11) return;
      if (node.nodeType === 1 && node.getAttribute && node.getAttribute('data-blank') != null) {
        len += String(node.getAttribute('data-raw') || ('___' + node.getAttribute('data-blank') + '___')).length;
        return;
      }
      var child = node.firstChild;
      while (child) { walk(child); child = child.nextSibling; }
    })(fragment);
    return len;
  }

  function handlePassageSelection(root, paperId) {
    var sel = window.getSelection ? window.getSelection() : null;
    if (!sel || sel.isCollapsed || !sel.rangeCount) { hideSelBar(); return; }
    var range = sel.getRangeAt(0);
    if (!root.contains(range.commonAncestorContainer)) { hideSelBar(); return; }
    var node = range.commonAncestorContainer;
    var el = node.nodeType === 3 ? node.parentNode : node;
    var blockEl = el && el.closest ? el.closest('[data-block]') : null;
    if (!blockEl || !root.contains(blockEl)) { hideSelBar(); return; }
    var txt = sel.toString();
    if (!txt || !txt.trim()) { hideSelBar(); return; }
    var block = blockEl.dataset.block;
    var start, end;
    if (blockEl.querySelector && blockEl.querySelector('[data-blank]')) {
      var preC = document.createRange();
      preC.selectNodeContents(blockEl);
      preC.setEnd(range.startContainer, range.startOffset);
      start = clozeRawLength(preC.cloneContents());
      var upToEnd = document.createRange();
      upToEnd.selectNodeContents(blockEl);
      upToEnd.setEnd(range.endContainer, range.endOffset);
      end = clozeRawLength(upToEnd.cloneContents());
      if (!(end > start)) { hideSelBar(); return; }
      var rawPassage = blockSourceText(paperId, block);
      if (rawPassage) txt = rawPassage.slice(start, end);
    } else {
      var pre = document.createRange();
      pre.selectNodeContents(blockEl);
      pre.setEnd(range.startContainer, range.startOffset);
      start = pre.toString().length;
      end = start + txt.length;
    }
    selCtx = {
      paperId: paperId, block: block, start: start, end: end, text: txt,
      rect: range.getBoundingClientRect ? range.getBoundingClientRect() : null,
      overlap: overlaps(notesFor(paperId, block), start, end)
    };
    showSelBar(selCtx.rect || range.getBoundingClientRect(), selCtx);
  }

  function hasTextSelection() {
    var sel = window.getSelection ? window.getSelection() : null;
    return !!(sel && !sel.isCollapsed && sel.rangeCount && String(sel.toString()).trim());
  }

  function clearNativeSelection() {
    if (!window.getSelection) return;
    try { window.getSelection().removeAllRanges(); } catch (e) { /* ignore */ }
  }

  function refreshAfterNote(paperId, block) {
    var v = document.getElementById('view');
    var r = route();
    /* 选项文字：只重绘该选项，避免整页重渲染打断听力音频 */
    if (block && (block.indexOf('o:') === 0 || block.indexOf('s:') === 0 || block.indexOf('jt:') === 0 || block.indexOf('tr:') === 0 || block.indexOf('w:') === 0) && v && v.querySelector) {
      var el = v.querySelector('[data-block="' + block + '"]');
      var src = blockSourceText(paperId, block);
      if (el && src) { el.innerHTML = annotateText(src, notesFor(paperId, block)); return; }
    }
    if (r === 'reading') renderReadingPractice(v);
    else if (r === 'exam') render(true);
    else if (r === 'listening') renderListeningPractice(v);
  }

  function applySelNote(style, color) {
    if (!selCtx) return;
    addNote(selCtx.paperId, selCtx.block, selCtx.start, selCtx.end, style, color, selCtx.text);
    hideSelBar();
    clearNativeSelection();
    refreshAfterNote(selCtx.paperId, selCtx.block);
  }

  function clearSelNotes() {
    if (!selCtx) return;
    var key = selCtx.paperId + '|' + selCtx.block;
    var s0 = selCtx.start, e0 = selCtx.end;
    state.notes[key] = (state.notes[key] || []).filter(function (a) { return a.end <= s0 || a.start >= e0; });
    save();
    hideSelBar();
    clearNativeSelection();
    refreshAfterNote(selCtx.paperId, selCtx.block);
  }

  function vocabHas(word) {
    word = String(word == null ? '' : word).toLowerCase();
    return state.vocab.some(function (v) { return v.word === word; });
  }
  function addVocabEntry(word, paperId, block, start, end) {
    word = String(word == null ? '' : word).trim().toLowerCase();
    if (!word || vocabHas(word)) return false;
    var src = blockSourceText(paperId, block);
    var sentence = src && typeof start === 'number' ? sentenceAround(src, start, end) : word;
    state.vocab.unshift({
      id: 'v' + Date.now() + Math.floor(Math.random() * 1000), word: word, paperId: paperId, block: block,
      sentence: sentence, ts: Date.now(), mastered: false
    });
    save();
    return true;
  }

  function markSelectedWord() {
    if (!selCtx) return;
    var raw = selCtx.text.trim();
    if (!/^[A-Za-z][A-Za-z'’\-]*$/.test(raw)) { toast('请只选中一个英文单词'); return; }
    var word = raw.toLowerCase();
    if (!addVocabEntry(word, selCtx.paperId, selCtx.block, selCtx.start, selCtx.end)) {
      toast('「' + word + '」已在生词本里'); hideSelBar(); return;
    }
    hideSelBar();
    clearNativeSelection();
    toast('已加入生词本：' + word);
  }

  /* ================= 生词本 ================= */
  function vocabSourceLabel(v) {
    var p = PAPER_MAP[v.paperId];
    var block = v.block || '';
    var blockLabel;
    if (block.indexOf('m:') === 0) blockLabel = '段落匹配 ' + block.slice(2) + ' 段';
    else if (block.indexOf('o:') === 0) { var ob = block.split(':'); blockLabel = '第 ' + ob[1] + ' 题 · 选项 ' + ob[2]; }
    else if (block.indexOf('s:') === 0) blockLabel = '第 ' + block.slice(2) + ' 题 · 题干';
    else if (block.indexOf('z') === 0) blockLabel = '选词填空原文';
    else if (block.indexOf('w:') === 0) blockLabel = '选词填空词库 ' + block.slice(2);
    else if (block.indexOf('l:') === 0) blockLabel = '听力原文';
    else if (block.indexOf('jt:en:') === 0) blockLabel = '精听第 ' + (parseInt(block.split(':')[2], 10) + 1) + ' 句';
    else if (block === 'tr:en') blockLabel = '翻译参考译文';
    else blockLabel = '仔细阅读 Passage ' + (parseInt(block.slice(2), 10) + 1);
    return (p ? p.title : v.paperId) + ' · ' + blockLabel;
  }

  var VOCAB_TOPIC_ORDER = ['选词填空', '段落匹配', '仔细阅读', '听力', '听力精听', '翻译参考译文', '其他'];
  function vocabTopic(v) {
    var b = String(v.block || '');
    if (b === 'z' || b.indexOf('w:') === 0) return '选词填空';
    if (b.indexOf('m:') === 0) return '段落匹配';
    if (b.indexOf('c:') === 0) return '仔细阅读';
    if (b.indexOf('jt:') === 0) return '听力精听';
    if (b.indexOf('l:') === 0) return '听力';
    if (b.indexOf('tr:') === 0) return '翻译参考译文';
    if (b.indexOf('o:') === 0) return parseInt(b.split(':')[1], 10) >= 46 ? '仔细阅读' : '听力';
    if (b.indexOf('s:') === 0) {
      var no = parseInt(b.slice(2), 10);
      if (no >= 26 && no <= 35) return '选词填空';
      if (no >= 36 && no <= 45) return '段落匹配';
      return '仔细阅读';
    }
    return '其他';
  }
  function vocabFiltered() {
    var f = UI.vocab.filter;
    return state.vocab.filter(function (v) {
      if (f === 'todo') return !v.mastered;
      if (f === 'done') return v.mastered;
      return true;
    });
  }
  function paperRank(pid) {
    for (var i = 0; i < PAPERS.length; i++) if (PAPERS[i].paper_id === pid) return i;
    return 9999;
  }
  function vocabGroups(list) {
    var mode = UI.vocab.group || 'all';
    if (mode === 'topic') {
      var tmap = {};
      list.forEach(function (v) { var t = vocabTopic(v); (tmap[t] = tmap[t] || []).push(v); });
      return VOCAB_TOPIC_ORDER.filter(function (t) { return tmap[t] && tmap[t].length; }).map(function (t) {
        return { key: t, title: t, items: tmap[t] };
      });
    }
    if (mode === 'paper') {
      var pmap = {}, keys = [];
      list.forEach(function (v) {
        var k = v.paperId || '';
        if (!pmap[k]) { pmap[k] = []; keys.push(k); }
        pmap[k].push(v);
      });
      keys.sort(function (a, b) { return paperRank(a) - paperRank(b); });
      return keys.map(function (k) {
        return { key: k, title: PAPER_MAP[k] ? PAPER_MAP[k].title : k, items: pmap[k] };
      });
    }
    return [{ key: 'all', title: '', items: list }];
  }

  function vocabItemHtml(v) {
    var src = vocabSourceLabel(v);
    var sent = esc(v.sentence || '');
    var safe = String(v.word || '').replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    sent = sent.replace(new RegExp('\\b' + safe + '\\b', 'i'), function (m) { return '<mark>' + m + '</mark>'; });
    var open = !!UI.vocab.open[v.id];
    var entry = dictLookup(v.word);
    var ph = entry.ok && entry.phonetic ? '<span class="vocab-ph">/' + esc(entry.phonetic) + '/</span>' : '';
    var speak = '<button type="button" class="def-speak vocab-speak" data-speak="' + esc(v.word) + '" aria-label="朗读 ' + esc(v.word) + '" title="朗读 ' + esc(v.word) + '">🔊</button>';
    return '<div class="vocab-item card' + (v.mastered ? ' done' : '') + (open ? ' def-on' : '') + '">' +
      '<div class="vocab-main">' +
        '<div class="vocab-word"><span class="vocab-term"><span class="vocab-term-text">' + esc(v.word) + '</span>' + ph + speak + '</span><span class="vocab-src">' + esc(src) + '</span></div>' +
        '<div class="vocab-sent">' + sent + '</div>' +
        '<div class="vocab-def"' + (open ? '' : ' hidden') + '>' + (open ? defHtml(entry, { sensesOnly: true }) : '') + '</div>' +
      '</div>' +
      '<div class="vocab-actions">' +
        '<button type="button" class="btn sm ghost vocab-def-btn' + (open ? ' active' : '') + '" data-vocab-def="' + v.id + '" aria-expanded="' + (open ? 'true' : 'false') + '">' + (open ? '收起释义' : '🔍 释义') + '</button>' +
        '<button class="btn sm ghost" data-vocab-master="' + v.id + '">' + (v.mastered ? '↩ 恢复未掌握' : '✓ 标记已掌握') + '</button>' +
        '<button class="btn sm ghost danger" data-vocab-del="' + v.id + '">删除</button>' +
      '</div>' +
    '</div>';
  }

  function vocabExportText() {
    var list = vocabFiltered();
    var mode = UI.vocab.group || 'all';
    var f = UI.vocab.filter || 'all';
    var modeName = { all: '全部生词', paper: '按套题分类', topic: '按题型分类' }[mode] || '全部生词';
    var filterName = { all: '全部', todo: '未掌握', done: '已掌握' }[f] || '全部';
    var d = new Date();
    var stamp = d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes());
    var lines = [];
    lines.push('六级真题通 · 生词本');
    lines.push('导出时间：' + stamp);
    lines.push('范围：' + filterName + ' · ' + modeName + ' · 共 ' + list.length + ' 个单词');
    vocabGroups(list).forEach(function (g) {
      if (!g.items.length) return;
      lines.push('');
      if (g.title) {
        lines.push('==================== ' + g.title + '（' + g.items.length + '） ====================');
        lines.push('');
      }
      g.items.forEach(function (v, i) {
        var entry = dictLookup(v.word);
        var head = (i + 1) + '. ' + v.word;
        if (entry.ok && entry.phonetic) head += '  /' + entry.phonetic + '/';
        lines.push(head);
        lines.push('   释义：' + (entry.ok && entry.senses.length ? entry.senses.join('；') : '（词典未收录）'));
        if (entry.ok && entry.note) lines.push('   说明：' + entry.note);
        lines.push('   来源：' + vocabSourceLabel(v));
        if (v.sentence) lines.push('   例句：' + String(v.sentence).replace(/\s+/g, ' ').trim());
        lines.push('');
      });
    });
    return { text: lines.join('\r\n'), count: list.length };
  }

  function downloadTextFile(filename, text) {
    try {
      var blob = new Blob(['\ufeff' + text], { type: 'text/plain;charset=utf-8' });
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.style.display = 'none';
      document.body.appendChild(a);
      a.click();
      if (a.parentNode) a.parentNode.removeChild(a);
      setTimeout(function () { try { URL.revokeObjectURL(url); } catch (e) { /* ignore */ } }, 1500);
      return true;
    } catch (e) { return false; }
  }

  function exportVocabTxt() {
    var out = vocabExportText();
    if (!out.count) { toast('生词本里还没有可导出的单词'); return false; }
    var d = new Date();
    var filename = 'CET6-生词本-' + d.getFullYear() + pad2(d.getMonth() + 1) + pad2(d.getDate()) + '-' + pad2(d.getHours()) + pad2(d.getMinutes()) + '.txt';
    var cap = window.Capacitor;
    var nativePlugin = cap && cap.Plugins && cap.Plugins.TextExport;
    if (nativePlugin && typeof nativePlugin.save === 'function') {
      nativePlugin.save({ filename: filename, content: '\ufeff' + out.text }).then(function (res) {
        var where = res && res.path ? res.path : '系统下载目录';
        toast('已导出 TXT：' + where);
      }, function (err) {
        if (!downloadTextFile(filename, out.text)) {
          toast('导出失败：' + ((err && err.message) || '无法写入文件'));
          return;
        }
        toast('已导出 TXT：' + filename);
      });
      return true;
    }
    if (!downloadTextFile(filename, out.text)) { toast('当前环境不支持导出文件'); return false; }
    toast('已导出 TXT：' + filename + '（' + out.count + ' 个单词）');
    return true;
  }

  function renderVocab(view) {
    var f = UI.vocab.filter;
    var gmode = UI.vocab.group || 'all';
    var all = state.vocab.slice();
    var list = vocabFiltered();
    var todo = all.filter(function (v) { return !v.mastered; }).length;
    var chips = [
      { id: 'all', name: '全部 ' + all.length },
      { id: 'todo', name: '未掌握 ' + todo },
      { id: 'done', name: '已掌握 ' + (all.length - todo) }
    ].map(function (c) {
      return '<button type="button" class="filter-chip' + (f === c.id ? ' active' : '') + '" data-vfilter="' + c.id + '">' + c.name + '</button>';
    }).join('');
    var modeTabs = [
      { id: 'all', name: '全部生词' },
      { id: 'paper', name: '按套题分类' },
      { id: 'topic', name: '按题型分类' }
    ].map(function (m) {
      return '<button type="button" class="tab' + (gmode === m.id ? ' active' : '') + '" data-vgroup="' + m.id + '">' + m.name + '</button>';
    }).join('');

    var groups = vocabGroups(list);
    var groupKeyOf = function (g) { return gmode + ':' + g.key; };
    var allOpen = gmode !== 'all' && groups.length > 0 && groups.every(function (g) { return !!UI.vocab.openGroups[groupKeyOf(g)]; });

    var body;
    if (!list.length) {
      body = '<div class="card empty">' + (all.length ? '这个筛选下没有单词' : '还没有生词。去文章、精听或翻译里划一划、选中单词标记一下吧') + '</div>';
    } else if (gmode === 'all') {
      body = '<div class="vocab-list">' + list.map(vocabItemHtml).join('') + '</div>';
    } else {
      body = groups.map(function (g) {
        var gkey = groupKeyOf(g);
        var gopen = !!UI.vocab.openGroups[gkey];
        var preview = g.items.slice(0, 4).map(function (v) { return v.word; }).join(' · ') + (g.items.length > 4 ? ' …' : '');
        return '<section class="vocab-group' + (gopen ? ' open' : '') + '">' +
          '<button type="button" class="vocab-group-head" data-vgroup-toggle="' + esc(gkey) + '" aria-expanded="' + (gopen ? 'true' : 'false') + '">' +
            '<span class="vocab-group-caret" aria-hidden="true">' + (gopen ? '▾' : '▸') + '</span>' +
            '<h3>' + esc(g.title) + '</h3>' +
            '<span class="vocab-group-count">' + g.items.length + ' 个</span>' +
            '<span class="vocab-group-preview">' + esc(preview) + '</span>' +
          '</button>' +
          (gopen ? '<div class="vocab-list">' + g.items.map(vocabItemHtml).join('') + '</div>' : '') +
        '</section>';
      }).join('');
    }

    var expandAllBtn = gmode !== 'all' && list.length
      ? '<button type="button" class="btn sm ghost vocab-expand-all" data-vgroup-all="1">' + (allOpen ? '全部收起' : '全部展开') + '</button>'
      : '';

    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>生词本</h1><p class="sub">在文章、精听或翻译参考译文中选中单词 → 悬浮条「🔍 释义」直接查词，或「🔖 标记生词」收进这里；单词后直接显示音标与发音，点「释义」展开词性释义</p></div>' +
        '<div class="head-side">' + chips + '</div>' +
      '</header>' +
      '<div class="vocab-toolbar">' +
        '<div class="tabs vocab-tabs">' + modeTabs + '</div>' +
        '<div class="vocab-toolbar-actions">' + expandAllBtn +
          '<button type="button" class="btn sm vocab-export" data-vocab-export="1">⬇ 导出 TXT</button>' +
        '</div>' +
      '</div>' +
      body +
    '</div>';

    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-vfilter]'))) { UI.vocab.filter = t.dataset.vfilter; render(); return; }
      if ((t = e.target.closest('[data-vgroup]'))) { UI.vocab.group = t.dataset.vgroup; render(true); return; }
      if ((t = e.target.closest('[data-vgroup-toggle]'))) {
        var gkey = t.dataset.vgroupToggle;
        if (UI.vocab.openGroups[gkey]) delete UI.vocab.openGroups[gkey];
        else UI.vocab.openGroups[gkey] = true;
        render(true); return;
      }
      if ((t = e.target.closest('[data-vgroup-all]'))) {
        groups.forEach(function (g) {
          var k = groupKeyOf(g);
          if (allOpen) delete UI.vocab.openGroups[k];
          else UI.vocab.openGroups[k] = true;
        });
        render(true); return;
      }
      if ((t = e.target.closest('[data-vocab-export]'))) { exportVocabTxt(); return; }
      if ((t = e.target.closest('[data-speak]'))) { speakWord(t.dataset.speak); return; }
      if ((t = e.target.closest('[data-vocab-def]'))) {
        var dvid = t.dataset.vocabDef;
        if (UI.vocab.open[dvid]) delete UI.vocab.open[dvid];
        else UI.vocab.open[dvid] = true;
        render(true); return;
      }
      if ((t = e.target.closest('[data-vocab-master]'))) {
        var id = t.dataset.vocabMaster;
        state.vocab.forEach(function (v) { if (v.id === id) v.mastered = !v.mastered; });
        save(); render(true); return;
      }
      if ((t = e.target.closest('[data-vocab-del]'))) {
        var did = t.dataset.vocabDel;
        if (!window.confirm('从生词本里删除这个单词？')) return;
        state.vocab = state.vocab.filter(function (v) { return v.id !== did; });
        save(); render(true); return;
      }
    };
    view.onchange = null;
    view.oninput = null;
  }

  /* ================= 听力精听 ================= */
  function jtSets() { return window.CET6_JINGTING || []; }
  function jtSet(id) {
    var sets = jtSets();
    for (var i = 0; i < sets.length; i++) if (sets[i].id === id) return sets[i];
    return sets[0] || null;
  }
  function jtToggleBtn(key, label, on) {
    return '<button type="button" class="jt-toggle' + (on ? ' on' : '') + '" data-jt="' + key + '">' + label + '</button>';
  }

  function renderJingtingSetup(view) {
    var u = UI.jt;
    var allSets = jtSets();
    var years = {};
    allSets.forEach(function (s) {
      var y = s.year || String(s.id).slice(0, 4);
      (years[y] = years[y] || []).push(s);
    });
    var yearKeys = Object.keys(years).sort().reverse();
    var html = yearKeys.map(function (y) {
      var cards = years[y].map(function (s) {
        return '<button type="button" class="exam-paper' + (u.paperId === s.id ? ' active' : '') + '" data-jtset="' + s.id + '" aria-haspopup="dialog">' +
          '<strong>' + esc(s.short || s.title) + '</strong>' +
          '<span>' + fmtClock(s.duration || 0) + ' · ' + s.segments.length + ' 句</span>' +
        '</button>';
      }).join('');
      return '<div class="section-title"><h3>' + esc(y) + ' 年</h3><span class="pill">' + years[y].length + ' 套</span></div>' +
        '<div class="exam-paper-list">' + cards + '</div>';
    }).join('');
    view.innerHTML = '<div class="page">' +
      '<header class="page-head">' +
        '<div><h1>听力精听</h1><p class="sub">点击套卷并确认后直接进入精听页：逐句时间轴 · 中英对照 · 单句循环 · 遮罩原文</p></div>' +
      '</header>' +
      html +
      '</div>';
    view.onclick = function (e) {
      var t;
      if ((t = e.target.closest('[data-jtset]'))) {
        var js = null;
        jtSets().forEach(function (x) { if (x.id === t.dataset.jtset) js = x; });
        if (!js) return;
        openEnterConfirm({
          icon: '🎵',
          title: '进入听力精听？',
          desc: (js.short || js.title) + ' · ' + fmtClock(js.duration || 0) + ' · ' + js.segments.length + ' 句',
          hint: '确认后直接进入逐句精听页面。',
          confirmLabel: '确认进入',
          onConfirm: function () { u.paperId = js.id; u.phase = 'practice'; u.revealed = {}; render(); }
        });
        return;
      }
    };
    view.onchange = null; view.oninput = null;
  }

  function renderJingting(view) {
    var u = UI.jt;
    if (u.phase === 'setup') { renderJingtingSetup(view); return; }
    var set = jtSet(u.paperId);
    if (!set) { view.innerHTML = '<div class="page"><div class="card empty">精听数据缺失</div></div>'; return; }
    u.paperId = set.id;

    var allSets = jtSets();
    var navHtml = (set.sections || []).map(function (c) {
      return '<button type="button" class="jt-sec' + (c.kind === 'sec' ? ' jt-sec-group' : '') + '" data-jtsec="' + c.start + '">' + esc(c.label) + '</button>';
    }).join('');
    /* 手机端导航下拉：按 Section 分组列出各篇目，吸顶在控制栏里，随时直接跳到某一篇 */
    var navSelHtml = '', navSelOpen = false;
    (set.sections || []).forEach(function (c) {
      if (c.kind === 'sec') {
        if (navSelOpen) navSelHtml += '</optgroup>';
        navSelHtml += '<optgroup label="' + esc(c.label) + '">';
        navSelOpen = true;
      } else {
        navSelHtml += '<option value="' + c.start + '">' + esc(c.label) + '</option>';
      }
    });
    if (navSelOpen) navSelHtml += '</optgroup>';

    var rows = set.segments.map(function (g, i) {
      return '<div class="jt-sent' + (u.revealed[i] ? ' revealed' : '') + '" data-seg="' + i + '">' +
        '<span class="jt-idx">' + (i + 1) + '</span>' +
        '<span class="jt-t">' + fmtClock(g.s) + '</span>' +
        '<div class="jt-text">' +
          '<p class="jt-en" data-block="jt:en:' + i + '">' + annotateText(g.en, notesFor(set.id, 'jt:en:' + i)) + '</p>' +
          '<p class="jt-zh" data-block="jt:zh:' + i + '">' + annotateText(g.zh, notesFor(set.id, 'jt:zh:' + i)) + '</p>' +
        '</div>' +
        '<button type="button" class="jt-reveal" data-jt-reveal="' + i + '" aria-label="显示或隐藏本句原文"><span class="jt-reveal-on">看原文</span><span class="jt-reveal-off">遮原文</span></button>' +
      '</div>';
    }).join('');

    /* 侧栏进度：按上次断点算出已听到的句序 */
    var savedT0 = state.jtPos ? (state.jtPos[set.id] || 0) : 0;
    var initN = 0;
    for (var sk = 0; sk < set.segments.length; sk++) {
      if (savedT0 >= set.segments[sk].s && savedT0 < set.segments[sk].e) initN = sk + 1;
    }

    view.innerHTML = '<div class="page jt-page">' +
      '<header class="page-head">' +
        '<div><h1>听力精听</h1><p class="sub">逐句时间轴 · 中英对照 · 单句循环 · 遮罩原文 · 断点续听</p></div>' +
        '<div class="head-side"><button class="btn ghost sm" data-action="jt-setup">← 套题目录</button><span class="pill">' + allSets.length + ' 套 · ' +
          allSets.reduce(function (n, s) { return n + s.segments.length; }, 0) + ' 句</span></div>' +
      '</header>' +
      '<div class="jt-layout">' +
        '<aside class="jt-side card">' +
          '<div class="jt-side-head jt-nav-head"><span>本套导航</span><b>' + set.segments.length + ' 句</b></div>' +
          '<div class="jt-sub jt-nav">' + navHtml + '</div>' +
          '<div class="jt-side-foot">' +
            '<div class="jt-prog"><span>本套进度</span><b data-jt="sideProg">' +
              (initN ? '第 ' + initN + ' / ' + set.segments.length + ' 句' : '未开始') + '</b></div>' +
            '<div class="bar"><i data-jt="sideBar" style="width:' + (initN ? Math.round(initN / set.segments.length * 100) : 0) + '%"></i></div>' +
            '<div class="jt-keys">' +
              '<span class="jt-keys-t">快捷键</span>' +
              '<span><b>L</b>循环</span><span><b>M</b>遮罩</span><span><b>A</b>句末停</span><span><b>Z</b>中文</span>' +
              '<span><b>←</b><b>→</b>上下句</span><span><b>空格</b>播放</span><span><b>↑</b><b>↓</b>语速</span><span><b>T</b>主题</span>' +
            '</div>' +
          '</div>' +
        '</aside>' +
        '<div class="jt-main">' +
          '<div class="jt-player card' + (UI.jt.panelOpen ? '' : ' collapsed') + '">' +
            '<div class="jt-setname"><span class="jt-dot"></span><span class="jt-set-title">' + esc(set.title) + '</span></div>' +
            '<div class="jt-navrow">' +
              '<select class="jt-navsel" data-jt="navsel" aria-label="选择 Section 或篇目">' + navSelHtml + '</select>' +
              '<button type="button" class="jt-collapse" data-jt="collapse" aria-label="收起控制栏" title="收起控制栏">收起 ▴</button>' +
              '<button type="button" class="jt-expand" data-jt="collapse" aria-label="展开控制栏" title="展开控制栏">展开 ▾</button>' +
            '</div>' +
            '<div class="jt-ctrl">' +
              '<button type="button" class="btn sm jt-step" data-jt="prev">⏮<span class="jt-btn-text"> 上一句</span></button>' +
              '<button type="button" class="btn primary jt-play" data-jt="toggle">▶</button>' +
              '<button type="button" class="btn sm jt-step" data-jt="next"><span class="jt-btn-text">下一句 </span>⏭</button>' +
              '<span class="jt-time"><b data-jt="cur">00:00</b> / <span data-jt="dur">' + fmtClock(set.duration || 0) + '</span></span>' +
              '<input type="range" class="jt-seek" data-jt="seek" min="0" max="1000" value="0" step="1">' +
              '<select class="jt-speed" data-jt="speed">' +
                JT_SPEEDS.map(function (v) {
                  return '<option value="' + v + '"' + (Math.abs(v - u.speed) < 0.01 ? ' selected' : '') + '>' + v + '×</option>';
                }).join('') +
              '</select>' +
            '</div>' +
            '<div class="jt-toggles">' +
              jtToggleBtn('loop', '🔁 单句循环', u.loop) +
              jtToggleBtn('pauseEnd', '⏸ 句末暂停', u.pauseEnd) +
              jtToggleBtn('mask', '🫥 遮罩原文', u.mask) +
              jtToggleBtn('zh', '🇨🇳 中文对照', u.zh) +
              jtToggleBtn('follow', '🎯 跟随当前句', u.follow) +
              '<span class="spacer"></span>' +
              '<span class="jt-tip">点句子即从该句播放 · 遮罩时点「看原文」单独揭开 · 共 ' + set.segments.length + ' 句</span>' +
            '</div>' +
          '</div>' +
          '<div class="jt-list card' + (u.mask ? ' mask' : '') + (u.zh ? '' : ' no-zh') + '">' + rows + '</div>' +
        '</div>' +
      '</div>' +
      '<audio id="jtAudio" src="' + set.audio + '" preload="metadata"></audio>' +
    '</div>';

    bindPassageSelection(view.querySelector('.jt-list'), set.id);
    var audio = view.querySelector('#jtAudio');
    var listEl = view.querySelector('.jt-list');
    var curEl = view.querySelector('[data-jt="cur"]');
    var durEl = view.querySelector('[data-jt="dur"]');
    var seekEl = view.querySelector('[data-jt="seek"]');
    var playBtn = view.querySelector('.jt-play');
    var sideProgEl = view.querySelector('[data-jt="sideProg"]');
    var sideBarEl = view.querySelector('[data-jt="sideBar"]');
    var navSelEl = view.querySelector('.jt-navsel');
    var navSelStarts = (set.sections || []).filter(function (c) { return c.kind !== 'sec'; }).map(function (c) { return c.start; });
    var curIdx = -1;
    var pausedAtEnd = false;
    var lastSave = 0;
    var saved = state.jtPos ? state.jtPos[set.id] : 0;
    var JT_LOOP_GAP = 500;   /* 单句循环每两遍之间的短暂停顿（毫秒） */
    var loopTimer = null;
    var loopWaiting = false;  /* 循环间隔停顿中 */
    function clearLoopTimer() { if (loopTimer) { clearTimeout(loopTimer); loopTimer = null; } loopWaiting = false; }

    /* 相邻字幕的时间轴可能首尾重叠（上一句 e > 下一句 s）。此时取开始时间最晚的那句，
       避免跳到下一句开头时被误判成上一句，导致单句循环又拉回上一句。 */
    function segAt(t) {
      var hit = -1;
      for (var i = 0; i < set.segments.length; i++) {
        var g = set.segments[i];
        if (t >= g.s && t < g.e) hit = i;
      }
      return hit;
    }
    function setActive(i) {
      var prev = listEl.querySelector('.jt-sent.active');
      if (prev) prev.classList.remove('active');
      if (i < 0) return;
      var row = listEl.querySelector('.jt-sent[data-seg="' + i + '"]');
      if (!row) return;
      row.classList.add('active');
      if (sideProgEl) sideProgEl.textContent = '第 ' + (i + 1) + ' / ' + set.segments.length + ' 句';
      if (sideBarEl) sideBarEl.style.width = Math.round((i + 1) / set.segments.length * 100) + '%';
      if (navSelEl) {
        var bestStart = -1;
        for (var nk = 0; nk < navSelStarts.length; nk++) if (navSelStarts[nk] <= i) bestStart = navSelStarts[nk];
        if (bestStart >= 0) { try { navSelEl.value = String(bestStart); } catch (e) { /* ignore */ } }
      }
      if (UI.jt.follow && row.scrollIntoView) {
        try { row.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) { /* ignore */ }
      }
    }
    function savePos() {
      if (!state.jtPos) state.jtPos = {};
      state.jtPos[set.id] = Math.round((audio.currentTime || 0) * 10) / 10;
      save();
    }
    function jumpSeg(i) {
      var seg = set.segments[i];
      if (!seg) return;
      clearLoopTimer();
      pausedAtEnd = false;
      curIdx = i;
      setActive(i);
      try { audio.currentTime = seg.s + 0.01; } catch (e) { /* ignore */ }
      var pr = audio.play();
      if (pr && pr.catch) pr.catch(function () { /* ignore */ });
    }
    function togglePlay() {
      if (audio.paused) {
        if (loopWaiting && curIdx >= 0) {   /* 循环间隔中按播放：立即重播当前句 */
          jumpSeg(curIdx);
          return;
        }
        if (pausedAtEnd) {
          var base = curIdx >= 0 ? curIdx : Math.max(0, segAt(audio.currentTime));
          jumpSeg(Math.min(set.segments.length - 1, base + 1));
          return;
        }
        var pr = audio.play();
        if (pr && pr.catch) pr.catch(function () { /* ignore */ });
      } else {
        audio.pause();
      }
    }
    function updatePlayBtn() { playBtn.textContent = audio.paused ? '▶' : '⏸'; }

    var speedEl = view.querySelector('[data-jt="speed"]');
    function setSpeed(v) {
      UI.jt.speed = v;
      audio.playbackRate = v;
      if (speedEl) speedEl.value = String(v);
    }
    function stepSpeed(dir) {
      var i = 0;
      for (var j = 0; j < JT_SPEEDS.length; j++) if (Math.abs(JT_SPEEDS[j] - UI.jt.speed) < 0.01) i = j;
      i = Math.max(0, Math.min(JT_SPEEDS.length - 1, i + dir));
      setSpeed(JT_SPEEDS[i]);
    }
    function syncToggles() {
      ['loop', 'pauseEnd', 'mask', 'zh', 'follow'].forEach(function (name) {
        var b = view.querySelector('[data-jt="' + name + '"]');
        if (b) b.classList.toggle('on', !!UI.jt[name]);
      });
      if (listEl) {
        listEl.classList.toggle('mask', !!UI.jt.mask);
        listEl.classList.toggle('no-zh', !UI.jt.zh);
      }
    }
    /* 手机端控制栏可收起成一行迷你条（收起状态不影响播放）；桌面端始终展开 */
    function setJtPanel(open) {
      UI.jt.panelOpen = !!open;
      var player = view.querySelector('.jt-player');
      if (player) player.classList.toggle('collapsed', !UI.jt.panelOpen);
    }
    function setFlag(name) {
      UI.jt[name] = !UI.jt[name];
      if (name === 'loop' && !UI.jt[name] && loopWaiting) clearLoopTimer();
      /* 重新打开遮罩原文时重置已揭开的句子：全部重新遮住，点哪句再单独揭开哪句 */
      if (name === 'mask' && UI.jt[name]) {
        UI.jt.revealed = {};
        var rev = (listEl && listEl.querySelectorAll) ? listEl.querySelectorAll('.jt-sent.revealed') : [];
        for (var ri = 0; ri < rev.length; ri++) rev[ri].classList.remove('revealed');
      }
      syncToggles();
    }
    function prevSeg() { jumpSeg(Math.max(0, (curIdx < 0 ? Math.max(0, segAt(audio.currentTime)) : curIdx) - 1)); }
    function nextSeg() { jumpSeg(Math.min(set.segments.length - 1, (curIdx < 0 ? Math.max(0, segAt(audio.currentTime)) : curIdx) + 1)); }

    /* 键盘快捷键：只在精听页生效（T 切主题在全局生效） */
    jtKeyHandler = function (k) {
      if (k === 'l' || k === 'L') { setFlag('loop'); return true; }
      if (k === 'm' || k === 'M') { setFlag('mask'); return true; }
      if (k === 'a' || k === 'A') { setFlag('pauseEnd'); return true; }
      if (k === 'z' || k === 'Z') { setFlag('zh'); return true; }
      if (k === 'ArrowLeft') { prevSeg(); return true; }
      if (k === 'ArrowRight') { nextSeg(); return true; }
      if (k === ' ' || k === 'Spacebar') { togglePlay(); return true; }
      if (k === 'ArrowUp') { stepSpeed(1); return true; }
      if (k === 'ArrowDown') { stepSpeed(-1); return true; }
      return false;
    };

    audio.playbackRate = UI.jt.speed || 1;
    audio.addEventListener('loadedmetadata', function () {
      if (durEl) durEl.textContent = fmtClock(audio.duration || set.duration || 0);
      if (saved && saved > 1) { try { audio.currentTime = saved; } catch (e) { /* ignore */ } }
    });
    if (u.focusSeg != null) {
      var fs = u.focusSeg;
      u.focusSeg = null;
      if (fs >= 0 && fs < set.segments.length) {
        setTimeout(function () { jumpSeg(fs); }, 80);
      }
    }
    audio.addEventListener('play', updatePlayBtn);
    audio.addEventListener('pause', function () { updatePlayBtn(); savePos(); });
    /* 拖动进度条 / 外部跳转时先同步当前句，避免把 seek 误当成自然播放跨句。 */
    audio.addEventListener('seeking', function () {
      var si = segAt(audio.currentTime);
      if (si !== curIdx) { curIdx = si; setActive(si); }
      pausedAtEnd = false;
    });
    audio.addEventListener('timeupdate', function () {
      var t = audio.currentTime;
      if (curEl) curEl.textContent = fmtClock(t);
      var dur = audio.duration || set.duration || 1;
      if (seekEl && document.activeElement !== seekEl) seekEl.value = String(Math.round(t / dur * 1000));
      /* 先按“当前句”判断循环 / 句末暂停，再切句。
         timeupdate 的间隔可能让 t 直接越过当前句 e，若先 segAt(t) 会切到下一句，导致循环失效。 */
      if (audio.seeking || loopWaiting) return;   /* seek 未完成 / 循环间隔中：不参与循环与切句判断 */
      if (!audio.paused && curIdx >= 0) {
        var curSeg = set.segments[curIdx];
        if (curSeg) {
          if (UI.jt.loop && t >= curSeg.e - 0.05) {
            /* 循环回跳前先短暂停顿（约 0.5 秒），不立即接上下一遍 */
            var loopIdx = curIdx;
            clearLoopTimer();
            loopWaiting = true;
            audio.pause();
            loopTimer = setTimeout(function () {
              loopTimer = null;
              loopWaiting = false;
              if (!UI.jt.loop || curIdx !== loopIdx) return;
              if (audio.isConnected === false) return;
              try { audio.currentTime = curSeg.s + 0.01; } catch (e) { /* ignore */ }
              var pr = audio.play();
              if (pr && pr.catch) pr.catch(function () { /* ignore */ });
            }, JT_LOOP_GAP);
            return;
          }
          if (UI.jt.pauseEnd && t >= curSeg.e - 0.05) { audio.pause(); pausedAtEnd = true; return; }
        }
      }
      /* 单句循环开启时锁定当前句：相邻字幕时间轴重叠（下一句 s 早于当前句 e）时，
         也不能因为 segAt(t) 命中下一句而把循环目标换掉。 */
      if (UI.jt.loop && curIdx >= 0) {
        if (t - lastSave > 5) { lastSave = t; savePos(); }
        return;
      }
      var i = segAt(t);
      if (i !== curIdx) { curIdx = i; setActive(i); }
      if (t - lastSave > 5) { lastSave = t; savePos(); }
    });

    view.onclick = function (e) {
      var t;
      if (e.target.closest('[data-action="jt-setup"]')) { audio.pause(); UI.jt.phase = 'setup'; render(); return; }
      if ((t = e.target.closest('[data-jtsec]'))) {
        var si = parseInt(t.dataset.jtsec, 10);
        if (isNaN(si)) return;
        UI.jt.follow = true;
        jumpSeg(si);
        return;
      }
      if ((t = e.target.closest('[data-jt]'))) {
        var act = t.dataset.jt;
        if (act === 'toggle') { togglePlay(); return; }
        if (act === 'prev') { prevSeg(); return; }
        if (act === 'next') { nextSeg(); return; }
        if (act === 'collapse') { setJtPanel(!UI.jt.panelOpen); return; }
        if (act === 'loop' || act === 'pauseEnd' || act === 'mask' || act === 'zh' || act === 'follow') {
          setFlag(act);
          return;
        }
        return;
      }
      if ((t = e.target.closest('[data-jt-reveal]'))) {
        /* 逐句显示/重新遮住原文：只有点这个小按钮才揭开，点句子本身只负责回听 */
        var rIdx = parseInt(t.dataset.jtReveal, 10);
        if (isNaN(rIdx)) return;
        var rRow = t.closest('.jt-sent');
        var show = !UI.jt.revealed[rIdx];
        if (show) UI.jt.revealed[rIdx] = true;
        else delete UI.jt.revealed[rIdx];
        if (rRow) rRow.classList.toggle('revealed', show);
        return;
      }
      if ((t = e.target.closest('.jt-sent'))) {
        if (hasTextSelection()) return;
        var idx = parseInt(t.dataset.seg, 10);
        jumpSeg(idx);
      }
    };

    view.onchange = function (e) {
      if (e.target.matches && e.target.matches('[data-jt="speed"]')) {
        setSpeed(parseFloat(e.target.value) || 1);
        return;
      }
      if (e.target.matches && e.target.matches('[data-jt="navsel"]')) {
        var nsi = parseInt(e.target.value, 10);
        if (isNaN(nsi)) return;
        UI.jt.follow = true;
        jumpSeg(nsi);
      }
    };

    view.oninput = function (e) {
      if (e.target.matches && e.target.matches('[data-jt="seek"]')) {
        var dur = audio.duration || set.duration || 0;
        if (dur) { try { audio.currentTime = e.target.value / 1000 * dur; } catch (err) { /* ignore */ } }
      }
    };
  }

  /* ================= 启动 ================= */
  function applyTheme() {
    var theme = state.theme === 'dark' ? 'dark' : 'light';
    document.documentElement.dataset.theme = theme;
    var btn = document.getElementById('themeBtn');
    if (btn) btn.textContent = theme === 'dark' ? '◑ 浅色模式' : '◐ 深色模式';
    var mobileBtn = document.getElementById('mobileThemeBtn');
    if (mobileBtn) {
      mobileBtn.textContent = theme === 'dark' ? '☀' : '☾';
      mobileBtn.setAttribute('aria-label', theme === 'dark' ? '切换到浅色模式' : '切换到深色模式');
      mobileBtn.setAttribute('title', theme === 'dark' ? '切换到浅色模式' : '切换到深色模式');
    }
    var metaTheme = document.querySelector && document.querySelector('meta[name="theme-color"]');
    if (metaTheme) metaTheme.setAttribute('content', theme === 'dark' ? '#0d1220' : '#3d5af1');
    var appleBar = document.querySelector && document.querySelector('meta[name="apple-mobile-web-app-status-bar-style"]');
    if (appleBar) appleBar.setAttribute('content', theme === 'dark' ? 'black-translucent' : 'default');
    try {
      if (window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.SystemBars) {
        window.Capacitor.Plugins.SystemBars.setStyle({ style: theme === 'dark' ? 'DARK' : 'LIGHT' }).catch(function () {});
      }
    } catch (e) { /* 非 Capacitor 环境 */ }
  }
  function toggleTheme() {
    state.theme = state.theme === 'dark' ? 'light' : 'dark';
    applyTheme();
    save();
  }

  var selectionRoots = [];
  var selChangeTimer = null;

  function initMobileShell() {
    var mobileThemeBtn = document.getElementById('mobileThemeBtn');
    if (mobileThemeBtn) mobileThemeBtn.addEventListener('click', toggleTheme);
    var mobileTab = document.getElementById('mobileTab');
    if (mobileTab) {
      mobileTab.addEventListener('click', function (e) {
        if (e.target && e.target.closest && e.target.closest('[data-more-open]')) toggleMoreSheet(true);
      });
    }
    var mask = document.getElementById('mobileSheetMask');
    if (mask) mask.addEventListener('click', function () { toggleMoreSheet(false); });
    var sheet = document.getElementById('mobileMore');
    if (sheet) {
      sheet.addEventListener('click', function (e) {
        if (e.target && e.target.closest && (e.target.closest('[data-more-close]') || e.target.closest('a'))) {
          toggleMoreSheet(false);
        }
      });
    }
  }

  function registerPWA() {
    if (typeof navigator === 'undefined' || !('serviceWorker' in navigator)) return;
    var host = location.hostname || '';
    var local = location.protocol === 'https:' || host === 'localhost' || host === '127.0.0.1';
    if (!local) return;
    if (window.Capacitor && typeof window.Capacitor.isNativePlatform === 'function' && window.Capacitor.isNativePlatform()) return;
    if (/Electron/i.test(navigator.userAgent || '')) return;
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('sw.js').catch(function () { /* PWA 增强失败不影响主应用 */ });
    });
  }

  function init() {
    applyTheme();
    var btn = document.getElementById('themeBtn');
    btn.addEventListener('click', toggleTheme);
    initMobileShell();
    initEnterDialog();
    initUpdateUI();
    initAutoUpdate();
    initSyncUI();
    document.addEventListener('keydown', function (e) {
      var el = e.target || {};
      var tag = (el.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || el.isContentEditable) return;
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      var k = e.key;
      var chip = el.closest ? el.closest('[data-word][role="button"]') : null;
      if (chip && (k === 'Enter' || k === ' ' || k === 'Spacebar')) {
        e.preventDefault();
        chip.click();
        return;
      }
      if (k === 't' || k === 'T') { toggleTheme(); return; }
      if (k === 'Escape') { hideWordPop(); return; }
      if (jtKeyHandler && jtKeyHandler(k)) {
        if (k === ' ' || k === 'Spacebar' || k.indexOf('Arrow') === 0) e.preventDefault();
      }
    });
    window.addEventListener('hashchange', function () { closeEnterDialog(false); hideSelBar(); hideWordPop(); render(); });
    initSelBar();
    initWordPop();
    document.addEventListener('mousedown', function (e) {
      var inBar = e.target && e.target.closest && e.target.closest('#selBar');
      var inPop = e.target && e.target.closest && e.target.closest('#wordPop');
      var bar = document.getElementById('selBar');
      if (bar && bar.classList.contains('show') && !inBar) hideSelBar();
      var pop = document.getElementById('wordPop');
      if (pop && pop.classList.contains('show') && !inPop) hideWordPop();
    });
    window.addEventListener('scroll', hideWordPop, { passive: true });
    /* 手机/平板长按选择文字时鼠标事件不可靠，用 selectionchange 弹出标注条 */
    var coarse = false;
    try { coarse = !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches); } catch (e) { /* ignore */ }
    if (coarse) {
      document.addEventListener('selectionchange', function () {
        if (selChangeTimer) clearTimeout(selChangeTimer);
        selChangeTimer = setTimeout(handleAnySelection, 220);
      });
    }
    render();
    registerPWA();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
