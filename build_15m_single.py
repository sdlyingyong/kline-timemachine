# -*- coding: utf-8 -*-
"""生成含 BTC/ETH 15分钟全历史的单文件 HTML（数据内联，双击即用）。"""
import json, os

D = r'c:\Users\Administrator\WorkBuddy\20260728022756'


def load_obj(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('{'); j = s.rindex('}')
    return json.loads(s[i:j + 1])


def merge_chunks(base, chunks):
    """读取分块 json，拼接为单个数组（去外层 []）"""
    folder = os.path.join(D, *base.split('/')[:-1])
    prefix = base.split('/')[-1]
    out = []
    for ci in range(chunks):
        fp = os.path.join(folder, '%s_%04d.json' % (prefix, ci))
        txt = open(fp, encoding='utf-8').read().strip()
        assert txt[0] == '[', fp
        inner = txt[1:txt.rindex(']')].strip()
        if inner:
            out.extend(json.loads('[' + inner + ']'))
    return out


def inline_part(obj, keys):
    return ','.join('"%s":%s' % (k, json.dumps(obj[k], separators=(',', ':'))) for k in keys)


# ---- 读源 ----
sh = load_obj(os.path.join(D, 'data', 'sh000001_data.js'))
btc = load_obj(os.path.join(D, 'data', 'btc_fut_data.js'))
eth = load_obj(os.path.join(D, 'data', 'eth_fut_data.js'))

# ---- 合并 15m 全历史 ----
print('合并 BTC 15m ...')
btc15 = merge_chunks(btc['15m']['base'], btc['15m']['chunks'])
print('  BTC 15m 根数:', len(btc15))
print('合并 ETH 15m ...')
eth15 = merge_chunks(eth['15m']['base'], eth['15m']['chunks'])
print('  ETH 15m 根数:', len(eth15))

# ---- 组装 window.ALL ----
ALL = {
    'SH': sh,
    'BTC': json.loads('{' + inline_part(btc, ['1d', '4h', '1h']) + ',"15m":' + json.dumps(btc15, separators=(',', ':')) + '}'),
    'ETH': json.loads('{' + inline_part(eth, ['1d', '4h', '1h']) + ',"15m":' + json.dumps(eth15, separators=(',', ':')) + '}'),
}

data_js = 'window.ALL = ' + json.dumps(ALL, separators=(',', ':')) + ';'

# ---- 改造 index.html ----
html = open(os.path.join(D, 'index.html'), encoding='utf-8').read()
html = html.replace(
    '<script src="data/sh000001_data.js"></script>\n<script src="data/btc_fut_data.js"></script>\n<script src="data/eth_fut_data.js"></script>',
    '<script>\n' + data_js + '\n</script>')
html = html.replace('data: window.SH_DATA', 'data: window.ALL.SH')
html = html.replace('data: window.BTCFUT_DATA', 'data: window.ALL.BTC')
html = html.replace('data: window.ETHFUT_DATA', 'data: window.ALL.ETH')
note = 'BTC/ETH 15分钟全历史已内置（2019~至今）；5分钟未含，详见完整目录版'
html = html.replace(
    '5分/15分全历史按需加载（往左拖自动载入更早数据，浏览器已缓存）', note)
html = html.replace('<body>',
    '<body>\n<div id="boot" style="position:fixed;inset:0;background:#0e1117;color:#9aa6bd;'
    'display:flex;align-items:center;justify-content:center;font-size:15px;z-index:99">'
    '正在加载数据，请稍候…（首次约数秒，之后走浏览器缓存）</div>')
html = html.replace("setView('上证指数', '1d');",
    "setView('上证指数', '1d');\ndocument.getElementById('boot').style.display='none';")

out = os.path.join(D, 'k线时光机_15m单文件.html')
open(out, 'w', encoding='utf-8').write(html)
print('单文件大小(MB):', round(os.path.getsize(out) / 1024 / 1024, 1))
print('完成。')
