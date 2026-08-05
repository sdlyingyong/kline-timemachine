import re, os, json

p = r'BTC_时光机_单文件.html'
html = open(p, encoding='utf-8').read()
print('文件大小: %.1f MB' % (os.path.getsize(p) / 1024 / 1024))
print('残留 script src=data 引用数:', html.count('script src="data/'))
print('以 </html> 结尾:', html.rstrip().endswith('</html>'))
print('含 window.BTCFUT_DATA:', 'window.BTCFUT_DATA=' in html)

m = re.search(r'window\.BTCFUT_DATA=(\{.*?\});</script>', html, re.S)
d = json.loads(m.group(1))
print('数据键:', list(d.keys()))
print('15m 根数:', len(d['15m']), ' 首:', d['15m'][0][0], ' 末:', d['15m'][-1][0])
print('1d:', len(d['1d']), ' 4h:', len(d['4h']), ' 1h:', len(d['1h']))
print('15m 每根字段数:', len(d['15m'][0]))
print('SYMBOLS 中 BTC 条目数:', html.count('"BTC":'))
# 确认没有其他币种 SYMBOLS 引用（除 BTC 外不应有 ETHFUT_DATA 等）
for s in ['ETHFUT_DATA', 'PEPEFUT_DATA', 'SOLFUT_DATA', 'DOGEFUT_DATA']:
    print('  残留', s, ':', s in html)
