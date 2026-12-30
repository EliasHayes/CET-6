# -*- coding: utf-8 -*-
"""调整 smoke_app.js 的解析断言：固定用 2024-06-1 做解析用例，解析数量断言放宽为「所有已生成套均 55 题」。"""
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "smoke_app.js")
t = io.open(p, encoding="utf-8").read()


def rep(old, new):
    global t
    assert old in t, old[:90]
    t = t.replace(old, new, 1)


rep("ok(anaKeys.length === 2 && Object.keys(ANA[anaKeys[0]]).length === 55, '解析数据按试卷组织，每套 55 题');",
    "ok(anaKeys.length >= 2 && anaKeys.every(function (k) { return Object.keys(ANA[k]).length === 55; }), '解析数据按试卷组织，每套 55 题');\nconst AP = '2024-06-1';")
rep("const a26 = ANA[p0] ? ANA[p0]['26'] : null;", "const a26 = ANA[AP] ? ANA[AP]['26'] : null;")
rep("ok(ANA[p0]['46'] && typeof ANA[p0]['46'].s === 'number' && ANA[p0]['46'].blk === 'c:0',",
    "ok(ANA[AP]['46'] && typeof ANA[AP]['46'].s === 'number' && ANA[AP]['46'].blk === 'c:0',")
rep("ok(ANA[p0]['22'] && ANA[p0]['22'].blk.indexOf('l:') === 0 && ANA[p0]['22'].zh,",
    "ok(ANA[AP]['22'] && ANA[AP]['22'].blk.indexOf('l:') === 0 && ANA[AP]['22'].zh,")
rep("""click('[data-subtype]', { subtype: 'careful' });
click('[data-action="start-reading"]');""",
    """click('[data-subtype]', { subtype: 'careful' });
if (has('data-paper')) click('[data-paper]', { paper: '2024-06-1' });
click('[data-action="start-reading"]');""")
rep("""go('listening');
click('[data-action="listening-submit"]');""",
    """go('listening');
if (has('data-action="listening-setup"')) click('[data-action="listening-setup"]');
if (has('data-action="start-listening"')) { click('[data-paper]', { paper: '2024-06-1' }); click('[data-action="start-listening"]'); }
click('[data-action="listening-submit"]');""")
rep("""ok(has('data-jtgo="' + p0 + ':'), '听力解析带「去精听这句」按钮');""",
    """ok(has('data-jtgo="' + AP + ':'), '听力解析带「去精听这句」按钮');""")
rep("""click('[data-jtgo]', { jtgo: p0 + ':20' });""", """click('[data-jtgo]', { jtgo: AP + ':20' });""")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("smoke_app.js patched")
