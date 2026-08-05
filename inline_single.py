import os
D = r'c:\Users\Administrator\WorkBuddy\20260728022756'
html = open(os.path.join(D, 'k线时光机_精简.html'), encoding='utf-8').read()
data = open(os.path.join(D, 'data_slim.js'), encoding='utf-8').read()
marker = '<script src="data_slim.js"></script>'
assert marker in html, 'marker not found in html'
single = html.replace(marker, '<script>\n' + data + '\n</script>')
out = os.path.join(D, 'k线时光机_单文件.html')
open(out, 'w', encoding='utf-8').write(single)
print('single size MB:', round(os.path.getsize(out) / 1024 / 1024, 1))
