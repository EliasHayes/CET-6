# -*- coding: utf-8 -*-
"""把 demo 的 app.js / index.html / style.css 改造成正式版（52 套 + 年份筛选 + 写作翻译卷兼容）。"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "app", "assets", "app.js")
s = io.open(P, encoding="utf-8").read()
n = 0


def rep(old, new, count=1):
    global s, n
    c = s.count(old)
    assert c >= count, "not found(%d): %r" % (c, old[:80])
    s = s.replace(old, new, count)
    n += 1


rep("/* CET-6 全题型学习 App · Demo 交互逻辑", "/* CET-6 全题型学习 App · 正式版交互逻辑（52 套真题）")
rep("var STORE_KEY = 'cet6.full.demo.v1';", "var STORE_KEY = 'cet6.full.v2';")

rep("""  var FIRST_PAPER = PAPERS.length ? PAPERS[0].paper_id : '';
""",
"""  var RPAPERS = PAPERS.filter(function (p) { return !!p.reading; });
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
""")

# 首页
rep("'<div class=\"head-side\"><span class=\"pill\">Demo 题库 · ' + PAPERS.length + ' 套</span></div>' +",
    "'<div class=\"head-side\"><span class=\"pill\">2019–2026 真题库 · ' + PAPERS.length + ' 套</span></div>' +")

# 阅读 setup
rep("""      '<div class="section-title"><h3>② 选择套卷</h3></div>' +
      '<div class="exam-paper-list">' + PAPERS.map(function (p) {""",
    """      '<div class="section-title"><h3>② 选择套卷</h3></div>' +
      yearBarHtml('reading', RPAPERS) +
      '<div class="exam-paper-list">' + pickList(RPAPERS, 'reading').map(function (p) {""")
rep("""      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderReadingSetup(view); return; }
      if (e.target.closest('[data-action="start-reading"]')) { startReading(); render(); return; }""",
    """      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderReadingSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderReadingSetup(view); return; }
      if (e.target.closest('[data-action="start-reading"]')) { startReading(); render(); return; }""")
rep("u.paperId = PAPERS[Math.floor(Math.random() * PAPERS.length)].paper_id;",
    "u.paperId = RPAPERS[Math.floor(Math.random() * RPAPERS.length)].paper_id;")
rep("'<div class=\"head-side\"><span class=\"pill\">' + PAPERS.length + ' 套可用</span></div>' +",
    "'<div class=\"head-side\"><span class=\"pill\">' + RPAPERS.length + ' 套可用</span></div>' +")

# 听力 setup
rep("""    var papers = PAPERS.map(function (p) {
      return '<button type="button" class="exam-paper' + (u.paperId === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '">' +
        '<strong>' + esc(p.title) + '</strong><span>' + p.listening.questions.length + ' 题 · ' + (p.listening.has_audio ? '含音频' : '无音频') + '</span></button>';
    }).join('');""",
    """    var papers = pickList(LPAPERS, 'listening').map(function (p) {
      return '<button type="button" class="exam-paper' + (u.paperId === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '">' +
        '<strong>' + esc(p.title) + '</strong><span>' + p.listening.questions.length + ' 题 · ' + (p.listening.has_audio ? '含音频' : '无音频') + '</span></button>';
    }).join('');""")
rep("""        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">Demo 题库</span></div>' +
        '<div class="exam-paper-list">' + papers + '</div>' +""",
    """        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">共 ' + LPAPERS.length + ' 套 · 按年份筛选</span></div>' +
        yearBarHtml('listening', LPAPERS) +
        '<div class="exam-paper-list">' + papers + '</div>' +""")
rep("""      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderListeningSetup(view); return; }
      if (e.target.closest('[data-action="start-listening"]')) { startListening(); render(); }""",
    """      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderListeningSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderListeningSetup(view); return; }
      if (e.target.closest('[data-action="start-listening"]')) { startListening(); render(); }""")

# 翻译 setup
rep("""    var u = UI.translation;
    var cards = PAPERS.map(function (p) {""",
    """    var u = UI.translation;
    var cards = pickList(PAPERS, 'translation').map(function (p) {""")
rep("""        '<div class="exam-paper-list">' + cards + '</div>' +
        '<div><button class="btn primary" data-action="tr-start">开始翻译</button></div>' +""",
    """        yearBarHtml('translation', PAPERS) +
        '<div class="exam-paper-list">' + cards + '</div>' +
        '<div><button class="btn primary" data-action="tr-start">开始翻译</button></div>' +""")
rep("""      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderTranslationSetup(view); return; }""",
    """      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderTranslationSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderTranslationSetup(view); return; }""")

# 写作 setup
rep("""    var u = UI.writing;
    var cards = PAPERS.map(function (p) {""",
    """    var u = UI.writing;
    var cards = pickList(PAPERS, 'writing').map(function (p) {""")
rep("""        '<div class="exam-paper-list">' + cards + '</div>' +
        '<div><button class="btn primary" data-action="wr-start">开始写作</button></div>' +""",
    """        yearBarHtml('writing', PAPERS) +
        '<div class="exam-paper-list">' + cards + '</div>' +
        '<div><button class="btn primary" data-action="wr-start">开始写作</button></div>' +""")
rep("""      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderWritingSetup(view); return; }""",
    """      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderWritingSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) { u.paperId = t.dataset.paper; renderWritingSetup(view); return; }""")

# 整卷 setup
rep("""    var papers = PAPERS.map(function (p) {
      return '<button type="button" class="exam-paper' + (sel === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '">' +""",
    """    var papers = pickList(EPAPERS, 'exam').map(function (p) {
      return '<button type="button" class="exam-paper' + (sel === p.paper_id ? ' active' : '') + '" data-paper="' + p.paper_id + '">' +""")
rep("""        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">Demo 题库 ' + PAPERS.length + ' 套</span></div>' +
        '<div class="exam-paper-list">' + papers + '</div>' +""",
    """        '<div class="panel-head"><h3>选择试卷</h3><span class="tag">' + EPAPERS.length + ' 套完整卷（含听力）</span></div>' +
        yearBarHtml('exam', EPAPERS) +
        '<div class="exam-paper-list">' + papers + '</div>' +""")
rep("""      if ((t = e.target.closest('[data-paper]'))) { UI.exam.paperId = t.dataset.paper; renderExamSetup(view); return; }""",
    """      if ((t = e.target.closest('[data-year]'))) { setYear(t.dataset.year); renderExamSetup(view); return; }
      if ((t = e.target.closest('[data-paper]'))) { UI.exam.paperId = t.dataset.paper; renderExamSetup(view); return; }""")

# 引用句为空时的保护（3 处）
rep("""'<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div>'""",
    """(p.writing.opening_sentence ? '<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div>' : '')""", 2)
rep("""'<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div></div>' +""",
    """(p.writing.opening_sentence ? '<div class="quote-box">' + esc(p.writing.opening_sentence) + '</div>' : '') + '</div>' +""")

# 参考译文 / 范文 标签
rep("'<div class=\"panel-head\"><h3>参考译文</h3><span class=\"tag\">Demo 示例译文，非官方答案</span></div>' +",
    "'<div class=\"panel-head\"><h3>参考译文</h3><span class=\"tag\">供自评对照</span></div>' +")
rep("'<div class=\"panel-head\"><h3>参考范文</h3><span class=\"tag\">Demo 示例范文，非官方答案</span></div>' +",
    "'<div class=\"panel-head\"><h3>参考范文</h3><span class=\"tag\">供自评对照</span></div>' +")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("app.js patched, edits:", n, "size:", len(s))

H = os.path.join(ROOT, "app", "index.html")
h = io.open(H, encoding="utf-8").read()
h = h.replace("<title>CET-6 全题型学习 · Demo</title>", "<title>CET-6 全题型学习 · 52 套真题</title>")
h = h.replace("<small>Demo 预览版</small>", "<small>52 套真题 · 正式版</small>")
io.open(H, "w", encoding="utf-8", newline="\n").write(h)
print("index.html patched")

C = os.path.join(ROOT, "app", "assets", "style.css")
c = io.open(C, encoding="utf-8").read()
if ".year-bar" not in c:
    c += """
/* 年份筛选条 */
.year-bar { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
.year-btn { padding: 5px 13px; border-radius: 999px; border: 1px solid #e2e8f0; background: #fff; cursor: pointer; font-size: 13px; color: #475569; font-family: inherit; }
.year-btn:hover { border-color: #94a3b8; }
.year-btn.active { background: #2563eb; border-color: #2563eb; color: #fff; }
"""
    io.open(C, "w", encoding="utf-8", newline="\n").write(c)
    print("style.css appended")
