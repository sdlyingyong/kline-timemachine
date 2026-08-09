// node 版单文件生成器：复制 gen_btc_single.py 逻辑（环境无 python 时的替代）
const fs = require('fs');
const path = require('path');

const ROOT = __dirname;
const TPL = path.join(ROOT, '多品种时光机', 'index.html');
const OUT = path.join(ROOT, 'BTC_时光机_单文件.html');
const LOCAL_FUT = path.join(ROOT, 'data', 'fut_data');

function em_of(tstr) {
  // "YYYY-MM-DD HH:MM:SS" → 分钟 epoch（UTC）
  const m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2}):(\d{2})/.exec(tstr);
  if (!m) throw new Error('bad ts ' + tstr);
  const [, y, mo, d, h, mi, s] = m.map(Number);
  const utc = Date.UTC(y, mo - 1, d, h, mi, s);
  return Math.floor(utc / 60000);
}

function loadLocal15m() {
  const bars = [];
  let i = 0;
  while (true) {
    const p = path.join(LOCAL_FUT, 'btc_15m_' + String(i).padStart(4, '0') + '.json');
    if (!fs.existsSync(p)) break;
    const arr = JSON.parse(fs.readFileSync(p, 'utf8'));
    for (const r of arr) bars.push([em_of(r[0]), r[1], r[2], r[3], r[4], r[5]]);
    i++;
  }
  return bars;
}

function aggregate(bars, M) {
  const out = [];
  let curKey = null, o, h, l, c, v;
  for (const bar of bars) {
    const t = bar[0], bo = bar[1], bh = bar[2], bl = bar[3], bc = bar[4], bv = bar[5];
    const k = Math.floor(t / M);
    if (curKey === null) { curKey = k; o = bo; h = bh; l = bl; c = bc; v = bv; }
    else if (k !== curKey) {
      out.push([curKey * M, o, h, l, c, Math.round(v * 1e6) / 1e6]);
      curKey = k; o = bo; h = bh; l = bl; c = bc; v = bv;
    } else {
      h = Math.max(h, bh); l = Math.min(l, bl); c = bc; v += bv;
    }
  }
  if (curKey !== null) out.push([curKey * M, o, h, l, c, Math.round(v * 1e6) / 1e6]);
  return out;
}

function mints(m) {
  const d = new Date(m * 60000);
  const p = n => String(n).padStart(2, '0');
  return d.getUTCFullYear() + '-' + p(d.getUTCMonth() + 1) + '-' + p(d.getUTCDate()) + ' ' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes()) + ':' + p(d.getUTCSeconds());
}

console.log('加载本地 BTC 永续 15m ...');
const bars15 = loadLocal15m();
console.log(`  15m 根数: ${bars15.length}  范围 ${mints(bars15[0][0])} ~ ${mints(bars15[bars15.length - 1][0])}`);
const d1d = aggregate(bars15, 1440);
const d4h = aggregate(bars15, 240);
const d1h = aggregate(bars15, 60);
const btc_data = { '1d': d1d, '4h': d4h, '1h': d1h, '15m': bars15 };
const data_json = JSON.stringify(btc_data);

console.log('读取 viewer 模板 ...');
let html = fs.readFileSync(TPL, 'utf8').replace(/\r\n/g, '\n');

// 0) 内联 SheetJS
const xlsxPath = path.join(path.dirname(TPL), 'xlsx.full.min.js');
if (fs.existsSync(xlsxPath)) {
  const xlsxJs = fs.readFileSync(xlsxPath, 'utf8');
  html = html.replace('<script src="xlsx.full.min.js"></script>', '<script>\n' + xlsxJs + '\n</script>');
  console.log('已内联 SheetJS（Excel 导入可用）');
} else {
  console.log('警告：未找到 xlsx.full.min.js');
}

// 1) 用内联数据脚本替换全部 20 个数据引用
html = html.replace(
  /<script src="data\/btc_data\.js"><\/script>[\s\S]*?<script>\nconst SYMBOLS/,
  '<script>window.BTCFUT_DATA=' + data_json + ';</script>\n<script>\nconst SYMBOLS'
);

// 2) SYMBOLS 仅保留 BTC
html = html.replace(
  /const SYMBOLS = \{[\s\S]*?\n\};/,
  'const SYMBOLS = {\n  "BTC": { data: window.BTCFUT_DATA, map: {\'1d\':\'1d\',\'4h\':\'4h\',\'1h\':\'1h\',\'15m\':\'15m\'} }\n};'
);

// 3) 标的按钮仅保留 BTC
html = html.replace(
  /  <div class="group symbols">[\s\S]*?<\/div>/,
  '  <div class="group symbols">\n    <span class="group-label">标的</span>\n    <button data-sym="BTC" class="active">BTC</button>\n  </div>'
);

// 4) 标题
html = html.replace('<title>多品种时光机 · BTC/ETH/PEPE/TRB/APT/WLD/LUNA/CFX/OP/SOL</title>', '<title>BTC 时光机 · 单文件离线版</title>');
html = html.replace('<div class="title" id="title">多品种时光机</div>', '<div class="title" id="title">BTC 时光机 · 单文件</div>');

fs.writeFileSync(OUT, html, 'utf8');
const size = fs.statSync(OUT).size;
console.log(`写出: ${OUT}`);
console.log(`大小: ${(size / 1024 / 1024).toFixed(1)} MB`);
console.log('完成。双击该 HTML 即可离线查看 BTC（日线/4h/1h/15分 + 对数 + EMA20/120）。');
