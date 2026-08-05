import zipfile, os
D = r'c:\Users\Administrator\WorkBuddy\20260728022756'
src = os.path.join(D, 'k线时光机_15m单文件.html')
dst = os.path.join(D, 'k线时光机_15m单文件.zip')
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(src, os.path.basename(src))
print('zip size MB:', round(os.path.getsize(dst) / 1024 / 1024, 1))
