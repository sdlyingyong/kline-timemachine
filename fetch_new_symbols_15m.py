"""
抓取第11-20名品种的 15m K 线（Binance 镜像现货，本环境唯一可达源）。
输出到 crypto_15m_csv/<COIN>_15m.csv  (列: datetime_utc,open,high,low,close,volume)
"""
import os, csv, time, datetime, requests
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "crypto_15m_csv")
os.makedirs(OUT, exist_ok=True)

URL = "https://data-api.binance.vision/api/v3/klines"
SYMS = [
    ("DOGE", "DOGEUSDT"),
    ("GALA", "GALAUSDT"),
    ("LUNC", "LUNCUSDT"),
    ("BLUR", "BLURUSDT"),
    ("LTC",  "LTCUSDT"),
    ("ORDI", "ORDIUSDT"),
    ("FIL",  "FILUSDT"),
    ("BCH",  "BCHUSDT"),
    ("CHZ",  "CHZUSDT"),
    ("YGG",  "YGGUSDT"),
]
LIMIT = 1000


def fetch_one(name, sym):
    rows = []
    start = 0
    last = None
    while True:
        params = {"symbol": sym, "interval": "15m", "limit": LIMIT, "startTime": start}
        ok = False
        for attempt in range(5):
            try:
                r = requests.get(URL, params=params, timeout=30)
                if r.status_code != 200:
                    time.sleep(1.5)
                    continue
                data = r.json()
                ok = True
                break
            except Exception:
                time.sleep(2)
        if not ok:
            raise RuntimeError(f"{sym} HTTP 失败")
        if not data:
            break
        for k in data:
            ot = k[0]
            rows.append([
                datetime.datetime.utcfromtimestamp(ot / 1000).strftime("%Y-%m-%d %H:%M:%S"),
                float(k[1]), float(k[2]), float(k[3]), float(k[4]), float(k[5])
            ])
            last = ot
        if len(data) < LIMIT:
            break
        # 下一页从最后一根 +1ms 起
        start = last + 1
        time.sleep(0.15)  # 轻量限流
    # 写 CSV
    path = os.path.join(OUT, f"{name}_15m.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["datetime_utc", "open", "high", "low", "close", "volume"])
        w.writerows(rows)
    return name, len(rows), rows[0][0], rows[-1][0]


def main():
    results = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        fut = {ex.submit(fetch_one, n, s): n for n, s in SYMS}
        for f in as_completed(fut):
            name = fut[f]
            try:
                n, c, first, last = f.result()
                results[name] = (n, first, last)
                print(f"  {name:5s} 15m={n:>7d}  {first} ~ {last}", flush=True)
            except Exception as e:
                print(f"  {name:5s} ERROR {e}", flush=True)
    print("DONE", results)


if __name__ == "__main__":
    main()
