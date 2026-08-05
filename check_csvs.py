import os, csv

OUT = r'crypto_15m_csv'
names = ['DOGE','GALA','LUNC','BLUR','LTC','ORDI','FIL','BCH','CHZ','YGG']
for n in names:
    p = os.path.join(OUT, f'{n}_15m.csv')
    if not os.path.exists(p):
        print(f'{n:5s} MISSING')
        continue
    rows = sum(1 for _ in open(p, encoding='utf-8-sig')) - 1
    with open(p, encoding='utf-8-sig', newline='') as f:
        rd = csv.reader(f)
        header = next(rd)
        first = next(rd)
        last = first
        for last in rd:
            pass
    print(f'{n:5s} rows={rows:>7d}  first={first[0]}  last={last[0]}')
