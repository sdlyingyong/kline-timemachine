"""
直接从 Binance 官方数据镜像 (data-api.binance.vision) 拉日线 OHLCV，存为 CSV。
不依赖 CCXT，走公开行情接口，地域不限、稳定。
输出列：date(UTC), open, high, low, close, volume（USDT 计价）
可直接用 Excel 打开做 R 值分析。
"""
import csv
import os
import time
from datetime import datetime, timezone

import requests

BASE = "https://data-api.binance.vision"
SYMBOLS = ["ONDOUSDT", "PEPEUSDT", "BTCUSDT", "ETHUSDT"]  # 想加币种直接往这里加
INTERVAL = "1d"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def fetch_klines(symbol, interval, start_ms):
    url = f"{BASE}/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "startTime": start_ms, "limit": 1000}
    r = requests.get(url, params=params, timeout=30)
    if r.status_code == 400 and "Invalid symbol" in r.text:
        return None  # 该交易对不存在
    r.raise_for_status()
    return r.json()


def download(symbol):
    all_rows = []
    start_ms = 0
    while True:
        bars = fetch_klines(symbol, INTERVAL, start_ms)
        if bars is None:
            return None
        if not bars:
            break
        all_rows.extend(bars)
        last_open = bars[-1][0]
        start_ms = last_open + 1  # 下一根从最后一根之后开始
        if len(bars) < 1000:
            break
        time.sleep(0.2)  # 轻量限速
    return all_rows


def to_csv(symbol, rows):
    path = os.path.join(OUT_DIR, f"{symbol}_{INTERVAL}.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["date", "open", "high", "low", "close", "volume"])
        for b in rows:
            dt = datetime.fromtimestamp(b[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
            w.writerow([dt, b[1], b[2], b[3], b[4], b[5]])
    return path, len(rows)


def main():
    print(f"数据源: {BASE}  时间框架: {INTERVAL}")
    for sym in SYMBOLS:
        try:
            print(f"拉取 {sym} ...", end=" ", flush=True)
            rows = download(sym)
            if rows is None:
                print("交易对不存在，已跳过")
                continue
            if not rows:
                print("无数据")
                continue
            path, n = to_csv(sym, rows)
            first = datetime.fromtimestamp(rows[0][0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
            last = datetime.fromtimestamp(rows[-1][0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
            print(f"完成 -> {path}  ({n} 根, {first} ~ {last})")
        except Exception as e:
            print(f"[错误] {sym}: {e}")
    print("全部完成。")


if __name__ == "__main__":
    main()
