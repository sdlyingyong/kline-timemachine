import os, json, re

ROOT = r'c:\Users\Administrator\WorkBuddy\20260728022756\多品种时光机'
DATA = os.path.join(ROOT, 'data')

NAMES = ['BTC','ETH','PEPE','TRB','APT','WLD','LUNA','CFX','OP','SOL',
         'DOGE','GALA','LUNC','BLUR','LTC','ORDI','FIL','BCH','CHZ','YGG']

def load_data(coin):
    p = os.path.join(DATA, f'{coin.lower()}_data.js')
    s = open(p, encoding='utf-8').read()
    i = s.index('=') + 1
    j = s.rindex('}')
    return json.loads(s[i:j + 1])

def load_chunk(coin, ci):
    p = os.path.join(DATA, 'fut_data', f'{coin.lower()}_15m_{ci:04d}.json')
    return json.load(open(p, encoding='utf-8'))

print('=== 数据文件结构校验（20 品种）===')
allok = True
for n in NAMES:
    d = load_data(n.lower())
    for per in ['1d','4h','1h']:
        arr = d[per]
        assert isinstance(arr, list) and len(arr) > 0, f'{n} {per} 空'
        bar = arr[0]
        assert len(bar) == 9, f'{n} {per} 字段数={len(bar)}'
        assert isinstance(bar[0], str) and len(bar[0]) == 19, f'{n} {per} 时间格式={bar[0]}'
    m = d['15m']
    assert m.get('__chunked') == 'True', f'{n} 15m 非分块'
    total = int(m['total']); chunks = int(m['chunks'])
    got = 0
    for ci in range(chunks):
        seg = load_chunk(n.lower(), ci)
        # 检查每根 K 线 9 字段
        for b in seg:
            if len(b) != 9:
                allok = False
                print(f'  !! {n} 15m chunk{ci} 字段数异常={len(b)}')
                break
        got += len(seg)
    ok = (got == total)
    allok = allok and ok
    print(f'  {n:5s} 1d={len(d["1d"]):>5d} 4h={len(d["4h"]):>6d} 1h={len(d["1h"]):>6d} '
          f'15m={total:>7d} chunks={chunks} sum={got}({"OK" if ok else "MISMATCH"}) '
          f'{m["first"]} ~ {m["last"]}')
print('ALL OK' if allok else '!!! 有异常')

# index.html 引用一致性
html = open(os.path.join(ROOT,'index.html'), encoding='utf-8').read()
btns = re.findall(r'data-sym="([^"]+)"', html)
syms = re.findall(r'window\.(\w+_DATA)', html)
tags = re.findall(r'src="data/([a-z]+)_data\.js"', html)
print()
print('按钮标的:', len(btns), '个;  数据变量:', len(syms), '个;  脚本引用:', len(tags), '个')
missing_btn = [n for n in NAMES if n not in btns]
missing_tag = [n for n in NAMES if n.lower() not in tags]
print('按钮缺失:', missing_btn or '无')
print('脚本缺失:', missing_tag or '无')
