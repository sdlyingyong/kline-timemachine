# -*- coding: utf-8 -*-
import json, datetime

f = open('btc_fut_data.js', encoding='utf-8'); s = f.read(); f.close()
idx0 = s.index('{'); d = json.loads(s[idx0:s.rindex(';')])
arr = d['1h']
first = datetime.datetime.strptime(arr[0][0], '%Y-%m-%d %H:%M:%S')
print('1h first:', arr[0][0], '| total:', len(arr))

tj = open('btc_trades.js', encoding='utf-8').read()
ti = tj.index('['); tj_end = tj.rindex(']')
trades = json.loads(tj[ti:tj_end+1])
print('trades:', len(trades))

PERIOD_MS = {'1d':86400000,'4h':14400000,'1h':3600000,'15m':900000,'5m':300000}

def match(time_str, period, first_dt):
    tt = datetime.datetime.strptime(time_str + ':00', '%Y-%m-%d %H:%M:%S')
    return int((tt - first_dt).total_seconds() / (PERIOD_MS[period] / 1000))

print('--- 前 3 笔 1h 匹配 ---')
for t in trades[:3]:
    tt_o = datetime.datetime.strptime(t['open_time'] + ':00', '%Y-%m-%d %H:%M:%S')
    print('DEBUG open_time=%r tt_o=%s first=%s diff_h=%.2f' % (t['open_time'], tt_o, first, (tt_o - first).total_seconds()/3600))
    oi = match(t['open_time'], '1h', first); ci = match(t['close_time'], '1h', first)
    bar_o = arr[oi]; bar_c = arr[ci]
    # 允许开仓价落在 high/low 区间
    ok_o = bar_o[2] >= t['open_price'] >= bar_o[3]
    ok_c = bar_c[2] >= t['close_price'] >= bar_c[3]
    print('#%s %s %s->#%d(%s) openPx=%s inRange=%s | %s->#%d(%s) closePx=%s inRange=%s'
          % (t['idx'], t['dir'], t['open_time'], oi, bar_o[0], t['open_price'], ok_o,
             t['close_time'], ci, bar_c[0], t['close_price'], ok_c))

print('--- 各周期可匹配数 & 价格落在区间比例 ---')
for p in ['1d','4h','1h','15m','5m']:
    first_p = datetime.datetime.strptime(d[p][0][0] if not isinstance(d[p], dict) else d[p]['first'], '%Y-%m-%d %H:%M:%S')
    total = d[p] if isinstance(d[p], dict) else d[p]
    arr_p = None if isinstance(d[p], dict) else d[p]
    cnt = 0; in_range_o = 0; checked = 0
    for t in trades:
        oi = match(t['open_time'], p, first_p)
        ci = match(t['close_time'], p, first_p)
        if oi < 0 or ci < 0:
            continue
        cnt += 1
        if arr_p and 0 <= oi < len(arr_p) and 0 <= ci < len(arr_p):
            checked += 1
            bo = arr_p[oi]; bc = arr_p[ci]
            if bo[2] >= t['open_price'] >= bo[3]:
                in_range_o += 1
    rate = (in_range_o / checked * 100) if checked else 0
    print('%s: 匹配 %d 笔 | 开仓价落区间 %d/%d = %.1f%%' % (p, cnt, in_range_o, checked, rate))
