#!/usr/bin/env python3
# 把分块 JSON 合并成单个 .js 数据文件，供 file:// 下用 <script> 标签加载（绕过 fetch 限制）
import os, glob, re

OUT_DIR = 'fut_data'
KEYS = ['btc_15m', 'btc_5m', 'eth_15m', 'eth_5m']

def num_key(p):
    m = re.search(r'_(\d+)\.json$', p)
    return int(m.group(1)) if m else -1

for key in KEYS:
    files = sorted(glob.glob(os.path.join(OUT_DIR, f'{key}_*.json')), key=num_key)
    if not files:
        print(f'[SKIP] {key}: 未找到分块文件')
        continue
    out = os.path.join(OUT_DIR, f'{key}.js')
    total = 0
    with open(out, 'w', encoding='utf-8') as w:
        w.write('window.__FUT__=window.__FUT__||{};window.__FUT__["%s"]=[' % key)
        first = True
        for fp in files:
            with open(fp, 'r', encoding='utf-8') as r:
                txt = r.read().strip()
            # 去掉首尾的 [ ]
            if txt.startswith('['):
                txt = txt[1:]
            if txt.endswith(']'):
                txt = txt[:-1]
            txt = txt.strip()
            if not first and txt:
                w.write(',')
            if txt:
                w.write(txt)
            first = False
            # 粗略计数
            total += txt.count('[')
        w.write('];')
    size = os.path.getsize(out)
    print(f'[OK] {key}: {len(files)} 块 -> {out} ({size/1024/1024:.1f} MB, 约 {total} 根)')
