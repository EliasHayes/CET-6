const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const win = {};
new Function('window', fs.readFileSync(path.join(root, 'app/data/papers.js'), 'utf8'))(win);
const P = win.CET6_PAPERS;
const wt = P.filter(p => p.kind === 'writing_translation');
wt.forEach(p => {
  console.log(p.paper_id,
    'tr=' + (p.translation.reference_en || '').split(/\s+/).filter(Boolean).length,
    'es=' + (p.writing.sample_essay || '').split(/\s+/).filter(Boolean).length,
    'op=' + (p.writing.outline_points || []).length,
    '| ' + (p.translation.reference_en || '').slice(0, 60));
});
const bad = P.filter(p => !p.translation.reference_en || !p.writing.sample_essay || !(p.writing.outline_points || []).length);
console.log('缺译文/范文/提纲的套题:', bad.map(p => p.paper_id).join(',') || '无');
