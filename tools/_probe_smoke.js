const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const src = fs.readFileSync(path.join(root, 'app/data/papers.js'), 'utf8');
const anaSrc = fs.readFileSync(path.join(root, 'app/data/analysis.js'), 'utf8');
const win = {};
new Function('window', src)(win);
new Function('window', anaSrc)(win);
const P = win.CET6_PAPERS, A = win.CET6_ANALYSIS;
console.log('papers', P.length, 'first', P[0].paper_id);
console.log('first with reading:', P.filter(p => p.reading)[0].paper_id);
// cloze shared sentence
const shared = [];
Object.keys(A).forEach(pid => {
  const items = A[pid];
  const groups = {};
  for (let n = 26; n <= 35; n++) {
    const it = items[String(n)];
    if (!it || !it.ev) continue;
    const k = it.blk + '|' + it.s;
    (groups[k] = groups[k] || []).push(n);
  }
  Object.keys(groups).forEach(k => { if (groups[k].length > 1) shared.push(pid + ' ' + k + ' -> ' + groups[k].join(',')); });
});
console.log('shared groups:', shared.length);
console.log(shared.slice(0, 12).join('\n'));
// 2024-06-1 Q46 options
const p = P.filter(x => x.paper_id === '2024-06-1')[0];
const cr = p.reading.careful_reading.passages[0].questions.filter(q => q.no === 46)[0];
console.log('2024-06-1 Q46 opts:', JSON.stringify(cr.options || cr, null, 1).slice(0, 600));
