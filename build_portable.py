# -*- coding: utf-8 -*-
"""生成自包含 data.js + 单文件 html（file:// 双击即用，跨平台）。
mode=full  : 含 5m/15m 全历史（体积大，首次打开慢几秒）
mode=slim : 仅 1d/4h/1h + 上证全周期（体积小，秒开，日常推荐）
"""
import json, os

D = r'c:\Users\Administrator\WorkBuddy\20260728022756'


def load_obj(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('{'); j = s.rindex('}')
    return json.loads(s[i:j + 1])


def merge_chunks(base, chunks, key, out):
    prefix = base.split('/')[-1]
    folder = os.path.join(D, *base.split('/')[:-1])
    out.write('"%s":[' % key)
    first = True
    for ci in range(chunks):
        fp = os.path.join(folder, '%s_%04d.json' % (prefix, ci))
        txt = open(fp, encoding='utf-8').read().strip()
        assert txt[0] == '[', fp
        inner = txt[1:txt.rindex(']')].strip()
        if inner:
            if not first:
                out.write(',')
            out.write(inner)
            first = False
    out.write(']')


def inline_part(obj, keys):
    return ','.join('"%s":%s' % (k, json.dumps(obj[k], separators=(',', ':'))) for k in keys)


def build(mode):
    print('== 模式', mode, '==')
    sh = load_obj(os.path.join(D, 'data', 'sh000001_data.js'))
    btc = load_obj(os.path.join(D, 'data', 'btc_fut_data.js'))
    eth = load_obj(os.path.join(D, 'data', 'eth_fut_data.js'))

    data_name = 'data.js' if mode == 'full' else 'data_slim.js'
    html_name = 'k线时光机.html' if mode == 'full' else 'k线时光机_精简.html'
    with open(os.path.join(D, data_name), 'w', encoding='utf-8') as f:
        f.write('window.ALL = {')
        f.write('"SH":'); json.dump(sh, f, separators=(',', ':'))
        f.write(',"BTC":{')
        f.write(inline_part(btc, ['1d', '4h', '1h']))
        if mode == 'full':
            f.write(',')
            merge_chunks(btc['5m']['base'], btc['5m']['chunks'], '5m', f)
            f.write(',')
            merge_chunks(btc['15m']['base'], btc['15m']['chunks'], '15m', f)
        f.write('},"ETH":{')
        f.write(inline_part(eth, ['1d', '4h', '1h']))
        if mode == 'full':
            f.write(',')
            merge_chunks(eth['5m']['base'], eth['5m']['chunks'], '5m', f)
            f.write(',')
            merge_chunks(eth['15m']['base'], eth['15m']['chunks'], '15m', f)
        f.write('}};')
    print('  %s 大小(MB):' % data_name, round(os.path.getsize(os.path.join(D, data_name)) / 1024 / 1024, 1))

    html = open(os.path.join(D, 'index.html'), encoding='utf-8').read()
    html = html.replace(
        '<script src="data/sh000001_data.js"></script>\n<script src="data/btc_fut_data.js"></script>\n<script src="data/eth_fut_data.js"></script>',
        '<script src="%s"></script>' % data_name)
    html = html.replace('data: window.SH_DATA', 'data: window.ALL.SH')
    html = html.replace('data: window.BTCFUT_DATA', 'data: window.ALL.BTC')
    html = html.replace('data: window.ETHFUT_DATA', 'data: window.ALL.ETH')
    note = ('5分/15分全历史已内置，直接拖拽即可（Mac/Win 双击本文件即用，无需服务器）'
            if mode == 'full' else
            '精简版含 1d/4h/1h + 上证全周期；5分/15分全历史见「完整版」（k线时光机.html）')
    html = html.replace(
        '5分/15分全历史按需加载（往左拖自动载入更早数据，浏览器已缓存）', note)
    html = html.replace('<body>',
        '<body>\n<div id="boot" style="position:fixed;inset:0;background:#0e1117;color:#9aa6bd;'
        'display:flex;align-items:center;justify-content:center;font-size:15px;z-index:99">'
        '正在加载数据，请稍候…（首次约数秒，之后走浏览器缓存）</div>')
    html = html.replace("setView('上证指数', '1d');",
        "setView('上证指数', '1d');\ndocument.getElementById('boot').style.display='none';")
    open(os.path.join(D, html_name), 'w', encoding='utf-8').write(html)
    print('  生成', html_name)


if __name__ == '__main__':
    build('slim')
    print('全部完成。')
