# -*- coding: utf-8 -*-
"""从浪浪交割单提取 BTC 交易记录，输出 btc_trades.js 供 K 线图叠加标记"""
import openpyxl, json, os

XLSX = r'C:\Users\Administrator\Desktop\浪浪交割单 (复制分析用）.xlsx'
OUT  = r'c:\Users\Administrator\WorkBuddy\20260728022756\btc_trades.js'

wb = openpyxl.load_workbook(XLSX, data_only=True)
ws = wb['时间排列+去除金额错误单子']
rows = list(ws.iter_rows(values_only=True))

trades = []
for r in rows[2:]:  # skip two header rows
    if r[0] is None:
        continue
    pair = str(r[3] or '')
    if 'BTC' not in pair:
        continue
    trades.append({
        'idx': r[0],
        'open_time': r[1].strftime('%Y-%m-%d %H:%M') if r[1] else None,
        'close_time': r[2].strftime('%Y-%m-%d %H:%M') if r[2] else None,
        'pair': pair,
        'dir': r[4],          # '多' or '空'
        'lev': r[5],
        'margin': r[6],
        'open_price': r[7],
        'close_price': r[8],
        'return_rate': r[9],
        'profit': r[10],      # USDT
    })

print(f'BTC trades: {len(trades)}')
if trades:
    print(f'Range: {trades[0]["open_time"]} ~ {trades[-1]["close_time"]}')
    longs = sum(1 for t in trades if t['dir'] == '多')
    shorts = sum(1 for t in trades if t['dir'] == '空')
    wins = sum(1 for t in trades if t['profit'] and t['profit'] > 0)
    losses = sum(1 for t in trades if t['profit'] and t['profit'] < 0)
    total = sum(t['profit'] or 0 for t in trades)
    print(f'Long: {longs}, Short: {shorts}')
    print(f'Wins: {wins}, Losses: {losses}, Total PnL: {total:.2f} USDT')

# 写成 JS 文件（window.BTC_TRADES = [...])
js = 'window.BTC_TRADES = ' + json.dumps(trades, ensure_ascii=False, indent=2) + ';\n'
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(js)
print(f'Saved -> {OUT} ({os.path.getsize(OUT)} bytes)')
