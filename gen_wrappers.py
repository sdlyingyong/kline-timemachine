#!/usr/bin/env python3
# 把每个分块 JSON 包成 .js 文件（window.__CHUNK__[key_ci] = [...]），
# 供 file:// 下用 <script> 标签懒加载（绕过浏览器对本地 fetch 的限制）。
import os, glob, re

OUT_DIR = 'fut_data'
KEYS = ['btc_15m', 'btc_5m', 'eth_15m', 'eth_5m']

def num_key(p):
    m = re.search(r'_(\d+)\.json$', p)
    return int(m.group(1)) if m else -1

total_files = 0
for key in KEYS:
    files = sorted(glob.glob(os.path.join(OUT_DIR, f'{key}_*.json')), key=num_key)
    if not files:
        print(f'[SKIP] {key}: 未找到分块文件')
        continue
    for fp in files:
        ci = num_key(fp)
        with open(fp, 'r', encoding='utf-8') as r:
            content = r.read().strip()
        out = os.path.join(OUT_DIR, f'{key}_{ci:04d}.js')
        with open(out, 'w', encoding='utf-8') as w:
            w.write('window.__CHUNK__=window.__CHUNK__||{};window.__CHUNK__["fut_data/%s_%d"]=%s;' % (key, ci, content))
        total_files += 1
    print(f'[OK] {key}: {len(files)} 个 wrapper 已生成')
print(f'总计生成 {total_files} 个 .js wrapper 文件')
