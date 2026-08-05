"""拉取上证指数分钟线（新浪源，能拿到的最长历史），写 CSV + 生成 data.js"""
import csv
import json
import os
import time

import requests

HDR = {"User-Agent": "Mozilla/5.0", "Referer": "https://finance.sina.com.cn/"}
SYM = "sh000001"
HEADER = ["datetime", "open", "high", "low", "close", "volume", "amount", "pct_change", "turnover"]
OUT = os.path.dirname(os.path.abspath(__file__))


def fetch(symbol, scale, datalen=8000):
    u = (f"https://money.finance.sina.com.cn/quotes_service/api/json_v2.php/"
         f"CN_MarketData.getKLineData?symbol={symbol}&scale={scale}&ma=no&datalen={datalen}")
    for _ in range(4):
        try:
            d = json.loads(requests.get(u, headers=HDR, timeout=20).text)
            if isinstance(d, list):
                return d
        except Exception:
            time.sleep(1.5)
    return []


def to_rows(d):
    rows, prev = [], None
    for k in d:
        o = float(k["open"]); c = float(k["close"]); h = float(k["high"]); l = float(k["low"]); v = float(k["volume"])
        pct = (c - prev) / prev * 100 if prev else 0.0
        prev = c
        rows.append([k["day"], f"{o:.2f}", f"{h:.2f}", f"{l:.2f}", f"{c:.2f}", f"{v:.0f}", "", f"{pct:.2f}", ""])
    return rows


data = {}
for scale, tf in [(5, "5min"), (15, "15min"), (60, "60min")]:
    d = fetch(SYM, scale)
    rows = to_rows(d)
    with open(os.path.join(OUT, f"{SYM}_{tf}.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(HEADER); w.writerows(rows)
    print(f"{tf}: {len(rows)} 根, {rows[0][0]} ~ {rows[-1][0]}")
    data[tf] = rows

# 4h 由 60min 聚合（每 4 根 60min 合一）
src = data["60min"]
h4 = []
for i in range(0, len(src), 4):
    g = src[i:i + 4]
    if not g:
        continue
    o = float(g[0][1]); c = float(g[-1][4]); h = max(float(x[2]) for x in g); l = min(float(x[3]) for x in g)
    v = sum(float(x[5]) for x in g); pct = (c - o) / o * 100 if o else 0
    h4.append([g[0][0], f"{o:.2f}", f"{h:.2f}", f"{l:.2f}", f"{c:.2f}", f"{v:.0f}", "", f"{pct:.2f}", ""])
with open(os.path.join(OUT, f"{SYM}_4h.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(HEADER); w.writerows(h4)
print(f"4h: {len(h4)} 根, {h4[0][0]} ~ {h4[-1][0]}")
data["4h"] = h4

# 日线读已下好的东方财富全历史 CSV
dr = list(csv.reader(open(os.path.join(OUT, f"{SYM}_1d.csv"), encoding="utf-8-sig")))[1:]
data["1d"] = [[c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8]] for c in dr]
print(f"1d: {len(data['1d'])} 根, {data['1d'][0][0]} ~ {data['1d'][-1][0]}")

with open(os.path.join(OUT, f"{SYM}_data.js"), "w", encoding="utf-8") as f:
    f.write("window.SH_DATA = " + json.dumps(data, ensure_ascii=False) + ";")
print("data.js 已生成")
