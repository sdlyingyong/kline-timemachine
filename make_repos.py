# -*- coding: utf-8 -*-
import os, shutil, zipfile

WS = r'c:\Users\Administrator\WorkBuddy\20260728022756'
CODE = os.path.join(WS, 'deploy', 'k线时光机')
DATA = os.path.join(WS, 'deploy', 'k线时光机-data')
os.makedirs(CODE, exist_ok=True)
os.makedirs(os.path.join(DATA, 'fut_data'), exist_ok=True)

# --- code repo binaries ---
for f in ['index.html', 'k线时光机_精简.html', 'data_slim.js']:
    shutil.copy2(os.path.join(WS, f), os.path.join(CODE, f))

# --- data repo binaries ---
for f in ['sh000001_data.js', 'btc_fut_data.js', 'eth_fut_data.js']:
    shutil.copy2(os.path.join(WS, f), os.path.join(DATA, f))
src_fd = os.path.join(WS, 'fut_data')
dst_fd = os.path.join(DATA, 'fut_data')
for fn in os.listdir(src_fd):
    shutil.copy2(os.path.join(src_fd, fn), os.path.join(dst_fd, fn))

print('code data_slim.js MB:', round(os.path.getsize(os.path.join(CODE, 'data_slim.js')) / 1024 / 1024, 1))
print('data fut_data files:', len(os.listdir(dst_fd)))
data_total = (sum(os.path.getsize(os.path.join(dst_fd, x)) for x in os.listdir(dst_fd))
              + sum(os.path.getsize(os.path.join(DATA, f)) for f in
                    ['sh000001_data.js', 'btc_fut_data.js', 'eth_fut_data.js']))
print('data total MB:', round(data_total / 1024 / 1024, 1))


def zipdir(folder, zipname):
    p = os.path.join(WS, zipname)
    z = zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED)
    for root, _, files in os.walk(folder):
        for fn in files:
            fp = os.path.join(root, fn)
            z.write(fp, os.path.relpath(fp, folder))
    z.close()
    print('zip', zipname, round(os.path.getsize(p) / 1024 / 1024, 1), 'MB')


zipdir(CODE, 'k线时光机.zip')
zipdir(DATA, 'k线时光机-data.zip')
print('ALL DONE')
