import os, glob, json

SRC = r'contract_data/BTC_ETH合约复盘包'
SYMS = {'btc': 'BTCFUT_DATA', 'eth': 'ETHFUT_DATA'}
CHUNK = 20000                       # 每个分块根数
CHUNKED = {'5m', '15m'}             # 仅超细周期分块懒加载；1h/4h/1d 仍内联（体量小、已全量）
PERIODS = ['5m', '15m', '1h', '4h', '1d']
OUT_DIR = 'fut_data'
os.makedirs(OUT_DIR, exist_ok=True)


def find(sym, period):
    fs = glob.glob(os.path.join(SRC, f'{sym}_{period}_binance_*_fut_full.csv'))
    if not fs:
        raise FileNotFoundError(f'{sym}_{period}')
    return fs[0]


def load_rows(path):
    rows = []
    with open(path, encoding='utf-8-sig') as f:
        f.readline()  # 跳过中文表头
        prev = None
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            p = line.split(',')
            t = p[0]
            o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
            v, amt = float(p[5]), float(p[6])
            pct = 0.0 if prev is None else (c - prev) / prev * 100
            prev = c
            rows.append([t, o, h, l, c, v, amt, pct, ""])
    return rows


for sym, var in SYMS.items():
    parts = {}
    for period in PERIODS:
        rows = load_rows(find(sym, period))
        n = len(rows)
        if period in CHUNKED:
            chunks = (n + CHUNK - 1) // CHUNK
            base = f'{OUT_DIR}/{sym}_{period}'
            for ci in range(chunks):
                seg = rows[ci * CHUNK:(ci + 1) * CHUNK]
                with open(f'{base}_{ci:04d}.json', 'w', encoding='utf-8') as f:
                    json.dump(seg, f, separators=(',', ':'))
            parts[period] = {
                '__chunked': True, 'base': base,
                'chunkSize': CHUNK, 'total': n, 'chunks': chunks,
                'first': rows[0][0], 'last': rows[-1][0]
            }
            print(f'{sym} {period}: {n} 根 -> {chunks} 块 (每块 {CHUNK})')
        else:
            parts[period] = rows  # 内联全量
            print(f'{sym} {period}: {n} 根 (内联)')
    with open(f'{sym}_fut_data.js', 'w', encoding='utf-8') as f:
        f.write(f'window.{var} = ')
        json.dump(parts, f, separators=(',', ':'))
        f.write(';')
    print('写出', f'{sym}_fut_data.js')
