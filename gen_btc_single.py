"""
生成「只含 BTC 的单文件离线 HTML 查看器」。
- 复用多品种时光机/index.html 的全部 viewer 代码（样式、交互、对数坐标、EMA、画线、键盘步进、滚轮缩放）。
- 把 BTC 的 1d/4h/1h（聚合）+ 15m（全量 241370 根，9 字段）全部内联进 HTML，
  不引用任何外部 data/*.js / data/fut_data/* 文件，file:// 双击即可离线用。
输出：BTC_时光机_单文件.html
"""
import os, re, json, calendar, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(ROOT, "多品种时光机", "index.html")
OUT = os.path.join(ROOT, "BTC_时光机_单文件.html")
LOCAL_FUT = os.path.join(ROOT, "data", "fut_data")


def load_local_15m():
    """读取本地永续全量 15m 分块，精简为 6 字段 [t(分钟epoch),o,h,l,c,v]"""
    bars = []
    i = 0
    while True:
        p = os.path.join(LOCAL_FUT, f"btc_15m_{i:04d}.json")
        if not os.path.exists(p):
            break
        arr = json.load(open(p, encoding="utf-8"))
        for r in arr:
            bars.append([em_of(r[0]), r[1], r[2], r[3], r[4], r[5]])
        i += 1
    return bars


def em_of(tstr):
    dt = datetime.datetime.strptime(tstr, "%Y-%m-%d %H:%M:%S")
    return calendar.timegm(dt.timetuple()) // 60


def aggregate(bars, M):
    out = []
    cur_key = None
    o = h = l = c = v = None
    for bar in bars:
        t = bar[0]; bo, bh, bl, bc, bv = bar[1], bar[2], bar[3], bar[4], bar[5]
        k = t // M
        if cur_key is None:
            cur_key, o, h, l, c, v = k, bo, bh, bl, bc, bv
        elif k != cur_key:
            out.append([cur_key * M, o, h, l, c, round(v, 6)])
            cur_key, o, h, l, c, v = k, bo, bh, bl, bc, bv
        else:
            h = max(h, bh); l = min(l, bl); c = bc; v += bv
    if cur_key is not None:
        out.append([cur_key * M, o, h, l, c, round(v, 6)])
    return out


def mints_str(m):
    return datetime.datetime.fromtimestamp(m * 60, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


print("加载本地 BTC 永续 15m ...", flush=True)
bars15 = load_local_15m()
print(f"  15m 根数: {len(bars15)}  范围 {mints_str(bars15[0][0])} ~ {mints_str(bars15[-1][0])}", flush=True)
d1d = aggregate(bars15, 1440)
d4h = aggregate(bars15, 240)
d1h = aggregate(bars15, 60)
btc_data = {"1d": d1d, "4h": d4h, "1h": d1h, "15m": bars15}
data_json = json.dumps(btc_data, ensure_ascii=False, separators=(",", ":"))

print("读取 viewer 模板 ...", flush=True)
html = open(TPL, encoding="utf-8").read()

# 0) 内联 SheetJS（xlsx.full.min.js），使单文件也能离线导入 Excel
import os as _os
_xlsx_path = _os.path.join(_os.path.dirname(TPL), "xlsx.full.min.js")
if _os.path.exists(_xlsx_path):
    _xlsx_js = open(_xlsx_path, encoding="utf-8").read()
    html = html.replace(
        '<script src="xlsx.full.min.js"></script>',
        '<script>\n' + _xlsx_js + '\n</script>'
    )
    print("已内联 SheetJS（Excel 导入可用）", flush=True)
else:
    print("警告：未找到 xlsx.full.min.js，单文件将不支持 Excel 导入", flush=True)

# 1) 用内联数据脚本替换全部 20 个 <script src="data/..._data.js"> 数据引用
html = re.sub(
    r'<script src="data/btc_data\.js"></script>.*?<script>\nconst SYMBOLS',
    '<script>window.BTCFUT_DATA=' + data_json + ';</script>\n<script>\nconst SYMBOLS',
    html, count=1, flags=re.S
)

# 2) SYMBOLS 仅保留 BTC
html = re.sub(
    r'const SYMBOLS = \{.*?\n\};',
    "const SYMBOLS = {\n"
    "  \"BTC\": { data: window.BTCFUT_DATA, map: {'1d':'1d','4h':'4h','1h':'1h','15m':'15m'} }\n"
    "};",
    html, count=1, flags=re.S
)

# 3) 标的按钮仅保留 BTC
symbols_block = (
    '  <div class="group symbols">\n'
    '    <span class="group-label">标的</span>\n'
    '    <button data-sym="BTC" class="active">BTC</button>\n'
    '  </div>'
)
html = re.sub(r'  <div class="group symbols">.*?</div>', symbols_block, html, count=1, flags=re.S)

# 4) 标题
html = html.replace(
    '<title>多品种时光机 · BTC/ETH/PEPE/TRB/APT/WLD/LUNA/CFX/OP/SOL</title>',
    '<title>BTC 时光机 · 单文件离线版</title>'
)
html = html.replace('<div class="title" id="title">多品种时光机</div>',
                    '<div class="title" id="title">BTC 时光机 · 单文件</div>')

open(OUT, "w", encoding="utf-8").write(html)

size = os.path.getsize(OUT)
print(f"写出: {OUT}")
print(f"大小: {size/1024/1024:.1f} MB")
print("完成。双击该 HTML 即可离线查看 BTC（日线/4h/1h/15分 + 对数 + EMA20/120）。")
