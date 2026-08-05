"""
拉取「浪浪交割单」交易次数前 10 品种的 15m K 线，导出为 CSV（utf-8-sig，可直接 Excel 打开做 R 值分析）。

- BTC / ETH：解析本地已有的全量永续分块数据（data/fut_data/btc_15m_*.json），不重复抓取。
- 其余 8 个（PEPE/TRB/APT/WLD/LUNA/CFX/OP/SOL）：本环境仅 Binance 镜像(data-api.binance.vision, 现货) 可达，
  故抓取现货 15m（与永续价格基本一致，足够按时间对齐交割单）。
输出目录：crypto_15m_csv/<品种>_15m.csv
"""
import csv, json, os, time, datetime, concurrent.futures, requests

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "crypto_15m_csv")
os.makedirs(OUT, exist_ok=True)
BASE = "https://data-api.binance.vision/api/v3/klines"
INTERVAL = "15m"

# 交易次数前 10（来自桌面浪浪交割单）：BTC 1036 / ETH 405 / PEPE 255 / TRB 184 / APT 184 /
# WLD 174 / LUNA 145 / CFX 134 / OP 121 / SOL 107
LOCAL = {"BTC": "btc", "ETH": "eth"}                      # 本地永续全量
REMOTE = {                                               # 需从镜像抓取（现货）
    "PEPE": ["PEPEUSDT"], "TRB": ["TRBUSDT"], "APT": ["APTUSDT"],
    "WLD": ["WLDUSDT"], "LUNA": ["LUNAUSDT", "LUNA2USDT"], "CFX": ["CFXUSDT"],
    "OP": ["OPUSDT"], "SOL": ["SOLUSDT"],
}


def export_local(name, prefix):
    rows = []
    i = 0
    while True:
        p = os.path.join(ROOT, "data", "fut_data", f"{prefix}_15m_{i:04d}.json")
        if not os.path.exists(p):
            break
        rows.extend(json.load(open(p, encoding="utf-8")))
        i += 1
    path = os.path.join(OUT, f"{name}_15m.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["datetime_utc", "open", "high", "low", "close", "volume"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], r[4], r[5]])
    first, last = rows[0][0], rows[-1][0]
    return len(rows), first, last, path


def fetch_remote(candidates):
    for symbol in candidates:
        rows = []
        start = 0
        ok = True
        while True:
            for _ in range(6):
                try:
                    r = requests.get(BASE, params={"symbol": symbol, "interval": INTERVAL,
                                                  "startTime": start, "limit": 1000}, timeout=20)
                    if r.status_code == 400 and "Invalid symbol" in r.text:
                        ok = False
                        break
                    if r.status_code in (429, 418):
                        time.sleep(5)
                        continue
                    r.raise_for_status()
                    data = r.json()
                    break
                except Exception:
                    time.sleep(1.5)
            else:
                data = []
            if not ok:
                break
            if not data:
                break
            rows.extend(data)
            start = data[-1][0] + 1
            if len(data) < 1000:
                break
            time.sleep(0.06)
        if rows:
            return rows
    return []


def to_csv(name, rows):
    path = os.path.join(OUT, f"{name}_15m.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["datetime_utc", "open", "high", "low", "close", "volume"])
        for b in rows:
            dt = datetime.datetime.utcfromtimestamp(b[0] / 1000).strftime("%Y-%m-%d %H:%M:%S")
            w.writerow([dt, b[1], b[2], b[3], b[4], b[5]])
    first = datetime.datetime.utcfromtimestamp(rows[0][0] / 1000).strftime("%Y-%m-%d %H:%M")
    last = datetime.datetime.utcfromtimestamp(rows[-1][0] / 1000).strftime("%Y-%m-%d %H:%M")
    return len(rows), first, last, path


def worker(item):
    name, cands = item
    rows = fetch_remote(cands)
    if not rows:
        return name, (0, None, None, "无数据/符号不存在")
    n, first, last, path = to_csv(name, rows)
    return name, (n, first, last, path)


summary = {}

# 本地已有的 BTC / ETH
for name, prefix in LOCAL.items():
    n, first, last, path = export_local(name, prefix)
    summary[name] = (n, first, last, path, "本地永续全量")
    print(f"{name}: {n} 根 {first} ~ {last}  (本地) -> {path}")

# 远程抓取其余 8 个（并行）
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    for name, res in ex.map(worker, REMOTE.items()):
        n, first, last, note = res
        summary[name] = (n, first, last, note, "Binance镜像现货")
        if isinstance(note, str) and n == 0:
            print(f"{name}: 失败 - {note}")
        else:
            print(f"{name}: {n} 根 {first} ~ {last} -> {note}")

# 汇总 manifest
mpath = os.path.join(OUT, "_manifest.csv")
with open(mpath, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["品种", "交易次数", "15m根数", "起始", "结束", "来源", "文件"])
    trade_counts = {"BTC": 1036, "ETH": 405, "PEPE": 255, "TRB": 184, "APT": 184,
                    "WLD": 174, "LUNA": 145, "CFX": 134, "OP": 121, "SOL": 107}
    for name in ["BTC", "ETH", "PEPE", "TRB", "APT", "WLD", "LUNA", "CFX", "OP", "SOL"]:
        n, first, last, path, src = summary[name]
        w.writerow([name, trade_counts[name], n, first, last, src, os.path.basename(path)])
print("\n完成。输出目录:", OUT)
