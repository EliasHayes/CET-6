import sys, io
sys.stdout.reconfigure(encoding='utf-8')

lines = open('tools/smoke_app.js', encoding='utf-8').read().splitlines()
head = '\n'.join(lines[:678])

dbg = r"""
console.log('--- DBG ---');
console.log('hash', hashValue);
console.log('has start-listening?', has('data-action="start-listening"'));
console.log('paper btns', (view.innerHTML.match(/data-paper="[^"]+"/g) || []).slice(0, 6));
console.log('has listening-submit?', has('data-action="listening-submit"'));
console.log('has ana?', has('ana-'));
console.log('len', view.innerHTML.length);
console.log(view.innerHTML.slice(0, 1500));
process.exit(0);
"""
open('tools/_dbg_lis.js', 'w', encoding='utf-8').write(head + dbg)
print('written')
