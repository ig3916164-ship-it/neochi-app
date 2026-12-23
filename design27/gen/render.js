// アートボード（.dc.html）を、手元で見え方を確かめるためのふつうのHTMLに直す
// 使い方: node render.js <File.dc.html> <out.html> ['{"tab":"m"}']
const fs = require('fs');
const [, , f, out, st] = process.argv;
const src = fs.readFileSync(f, 'utf8');
const body = src.match(/<x-dc>([\s\S]*?)<\/x-dc>/)[1];
const helmet = (body.match(/<helmet>([\s\S]*?)<\/helmet>/) || [, ''])[1].replace(/<link[^>]*>/g, '');
const tpl = body.replace(/<helmet>[\s\S]*?<\/helmet>/, '');
const code = src.match(/<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/)[1];
class DCLogic { constructor(p) { this.props = p || {}; this.state = {}; } setState(s) { Object.assign(this.state, s); } }
const Component = new Function('DCLogic', code + ';return Component')(DCLogic);
const c = new Component({});
if (st) Object.assign(c.state, JSON.parse(st));
const vals = c.renderVals();
const look = (path, scope) => {
  const p = path.trim().split('.');
  for (const s of scope) { if (s && p[0] in s) { let v = s; for (const k of p) v = v == null ? undefined : v[k]; return v; } }
  if (path.trim() === 'true') return true; if (path.trim() === 'false') return false; return undefined;
};
const fill = (t, scope) => t.replace(/\{\{([^}]+)\}\}/g, (_, p) => { const v = look(p, scope); return typeof v === 'function' ? '' : v == null ? '' : String(v); });
function run(t, scope) {
  let o = '';
  for (;;) {
    const m = /<sc-(for|if)\b([^>]*)>/.exec(t);
    if (!m) return o + fill(t, scope);
    o += fill(t.slice(0, m.index), scope);
    const tag = 'sc-' + m[1]; let i = m.index + m[0].length, depth = 1;
    const re = new RegExp('<(/?)' + tag + '\\b[^>]*>', 'g'); re.lastIndex = i; let mm, end = -1, endLen = 0;
    while ((mm = re.exec(t))) { depth += mm[1] ? -1 : 1; if (!depth) { end = mm.index; endLen = mm[0].length; break; } }
    if (end < 0) throw new Error('閉じていない ' + tag);
    const inner = t.slice(i, end), attr = (n) => (new RegExp(n + '="([^"]*)"').exec(m[2]) || [, ''])[1];
    if (m[1] === 'if') { const v = look(attr('value').replace(/[{}]/g, ''), scope); if (v) o += run(inner, scope); }
    else { const list = look(attr('list').replace(/[{}]/g, ''), scope) || []; for (const it of list) o += run(inner, [{ [attr('as')]: it }, ...scope]); }
    t = t.slice(end + endLen);
  }
}
const W = '/home/claude/neochi-app/www/fonts/';
const face = (fam, w, file) => `@font-face{font-family:'${fam}';font-weight:${w};src:url('file://${W}${file}') format('woff')}`;
fs.writeFileSync(out, `<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>${face('Zen Maru Gothic', 500, 'zenmaru-500.woff')}${face('Zen Maru Gothic', 700, 'zenmaru-700.woff')}${face('Noto Sans JP', 400, 'noto-400.woff')}${face('Noto Sans JP', 500, 'noto-500.woff')}${face('Noto Sans JP', 700, 'noto-700.woff')}</style>${helmet}</head><body>${run(tpl, [vals])}</body></html>`);
