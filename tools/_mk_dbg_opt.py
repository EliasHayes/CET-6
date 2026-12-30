import sys
sys.stdout.reconfigure(encoding='utf-8')

lines = open('tools/smoke_app.js', encoding='utf-8').read().splitlines()
head = '\n'.join(lines[:757])

dbg = r"""
console.log('--- DBG14 ---');
console.log('p0', typeof p0 === 'undefined' ? 'undef' : p0);
console.log('CUR_TITLE', typeof CUR_TITLE === 'undefined' ? 'undef' : CUR_TITLE);
console.log('notes keys', Object.keys(stateNow().notes));
console.log('note counts', Object.keys(stateNow().notes).map(k => k + '=' + stateNow().notes[k].length).join(', '));
console.log('vocab', JSON.stringify(stateNow().vocab.slice(-2)));
console.log('UI.reading.paperId', win.CET6_UI ? JSON.stringify(win.CET6_UI.reading && win.CET6_UI.reading.paperId) : 'n/a');
process.exit(0);
"""
open('tools/_dbg_opt.js', 'w', encoding='utf-8').write(head + dbg)
print('written')
