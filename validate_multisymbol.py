import os, json

ROOT = r'c:\Users\Administrator\WorkBuddy\20260728022756\多品种时光机'
DATA = os.path.join(ROOT, 'data')
COINS = [('btc','BTCFUT_DATA'),('eth','ETHFUT_DATA'),('pepe','PEPEFUT_DATA'),('trb','TRBFUT_DATA'),
         ('apt','APTFUT_DATA'),('wld','WLDFUT_DATA'),('luna','LUNAFUT_DATA'),('cfx','CFXFUT_DATA'),
         ('op','OPFUT_DATA'),('sol','SOLFUT_DATA')]

ok = True
for coin, var in COINS:
    p = os.path.join(DATA, f'{coin}_data.js')
    src = open(p, encoding='utf-8').read()
    i = src.index('=') + 1
    j = src.rstrip().rfind(';')
    obj = json.loads(src[i:j])
    for per in ('1d','4h','1h'):
        assert isinstance(obj[per], list) and len(obj[per]) > 0, f'{coin} {per} empty'
        b = obj[per][0]
        assert isinstance(b[0], str) and len(b) >= 6, f'{coin} {per} bad bar'
    m = obj['15m']
    assert m.get('__chunked') == 'True', f'{coin} 15m not chunked'
    # 校验首块 json + 包装键
    base = m['base']                      # data/fut_data/<coin>_15m
    cdir = os.path.join(DATA, 'fut_data')
    arr = json.load(open(os.path.join(cdir, f'{coin}_15m_0000.json'), encoding='utf-8'))
    assert isinstance(arr, list) and len(arr) > 0, f'{coin} chunk0 empty'
    assert isinstance(arr[0][0], str) and len(arr[0]) >= 9, f'{coin} chunk0 bad bar'
    js = open(os.path.join(cdir, f'{coin}_15m_0000.js'), encoding='utf-8').read()
    assert f'window.__CHUNK__["{base}_0"]' in js, f'{coin} wrapper key mismatch'
    print(f"{coin.upper():5s} OK  1d={len(obj['1d']):>5d} 4h={len(obj['4h']):>5d} 1h={len(obj['1h']):>5d} "
          f"15m={m['total']:>7s} chunks={m['chunks']:>2s} range {m['first']} ~ {m['last']}")
print('ALL VALIDATED' if ok else 'VALIDATION FAILED')
