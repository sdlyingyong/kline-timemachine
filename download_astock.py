"""
A股历史 K线下载器（数据源：东方财富 push2his，免 token）
支持周期：1d / 5min / 15min / 30min / 60min(=1h)
4h 由 60min 聚合得到（A股每天仅 4 个交易小时，4h≈一个交易日，属派生周期）

用法：
  # 默认示例（茅台/平安/万科）全周期
  python download_astock.py
  # 指定股票 + 周期
  python download_astock.py --codes sh600519,sz000001 --timeframes 1d,60min
  # 下载全部 A股 日线（约 5000 只，会跑几分钟）
  python download_astock.py --all --timeframes 1d
  # 前复权(默认) / 后复权 / 不复权
  python download_astock.py --fqt 2        # 1=前复权 2=后复权 0=不复权

输出 CSV 列：datetime, open, high, low, close, volume(手), amount(元), pct_change(%), turnover(%)
"""
import argparse
import csv
import os
import sys
import time

import requests

BASE = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
LIST = "https://push2.eastmoney.com/api/qt/clist/get"
HDR = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Referer": "https://quote.eastmoney.com/",
    "Accept": "*/*",
}
UT = "fa5fd194cee8f7f5c25d1b5c7b21d1d9"

KLT = {"1d": 101, "5min": 5, "15min": 15, "30min": 30, "60min": 60, "1h": 60}
HEADER = ["datetime", "open", "high", "low", "close", "volume", "amount", "pct_change", "turnover"]

# 分段拉取（避开东方财富对超大区间 beg=0 的限流/重置）
BEG_END_SEGMENTS = [("19900101", "20091231"), ("20100101", "20191231"), ("20200101", "20500101")]


def to_secid(code):
    m = code[:2].lower()
    num = code[2:]
    return f"1.{num}" if m == "sh" else f"0.{num}"


def fetch_kline(secid, klt, fqt=1, beg="19900101", end="20500101"):
    params = {
        "fields1": "f1,f2,f3,f4,f5,f6",
        "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
        "ut": UT, "secid": secid, "klt": str(klt),
        "fqt": str(fqt), "beg": beg, "end": end,
    }
    for _ in range(5):
        try:
            r = requests.get(BASE, params=params, headers=HDR, timeout=30)
            d = r.json()
            if d.get("data") and d["data"].get("klines"):
                return d["data"]["klines"]
            return []
        except Exception:
            time.sleep(1.5)
    return []


def fetch_kline_full(secid, klt, fqt=1):
    """日线用 beg=0 全量（接口支持，返回真实全历史）；
    分钟线 beg=0 易被限流重置，故先试 beg=0，失败再分段合并。"""
    if klt == 101:  # 日线
        return fetch_kline(secid, klt, fqt, beg="0", end="20500101")
    rows = fetch_kline(secid, klt, fqt, beg="0", end="20500101")
    if rows:
        return rows
    merged = []
    seen = set()
    for beg, end in BEG_END_SEGMENTS:
        seg = fetch_kline(secid, klt, fqt, beg, end)
        for s in seg:
            if s not in seen:
                seen.add(s)
                merged.append(s)
        time.sleep(0.3)
    return merged


def reorder(parsed):
    """parsed: [date,open,close,high,low,vol,amt,amp,pct,chg,turn] -> HEADER 顺序"""
    return [parsed[0], parsed[1], parsed[3], parsed[4], parsed[2], parsed[5], parsed[6], parsed[8], parsed[10]]


def resample_4h(rows):
    """rows: 已 reorder 的 60min 行列表；每 4 根合并为 1 根 4h（≈一个交易日）"""
    out = []
    for i in range(0, len(rows), 4):
        g = rows[i:i + 4]
        if not g:
            continue
        o = float(g[0][1])
        c = float(g[-1][4])
        high = max(float(x[2]) for x in g)
        low = min(float(x[3]) for x in g)
        vol = sum(float(x[5]) for x in g)
        amt = sum(float(x[6]) for x in g)
        pct = (c - o) / o * 100 if o else 0.0
        turn = sum(float(x[8]) for x in g)
        out.append([g[0][0], f"{o:.2f}", f"{high:.2f}", f"{low:.2f}", f"{c:.2f}",
                    f"{vol:.0f}", f"{amt:.2f}", f"{pct:.2f}", f"{turn:.2f}"])
    return out


def fetch_all_codes():
    fs = "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81"
    params = {"pn": "1", "pz": "6000", "po": "1", "np": "1", "fltt": "2",
              "invt": "2", "fs": fs, "fields": "f12,f13,f14"}
    r = requests.get(LIST, params=params, headers=HDR, timeout=30)
    items = r.json().get("data", {}).get("diff", []) or []
    codes = []
    for it in items:
        num = it["f12"]
        market = it.get("f13")
        prefix = "sh" if market == 1 else ("bj" if num.startswith(("8", "92", "4")) else "sz")
        codes.append(f"{prefix}{num}")
    return codes


def download_one(code, timeframes, fqt, out_dir):
    secid = to_secid(code)
    cache = {}
    for tf in timeframes:
        klt = 60 if tf == "4h" else KLT[tf]
        if klt not in cache:
            cache[klt] = [reorder(b.split(",")) for b in fetch_kline_full(secid, klt, fqt)]
            time.sleep(0.25)
        rows = cache[klt]
        if not rows:
            print(f"    {tf}: 无数据")
            continue
        if tf == "4h":
            rows = resample_4h(rows)
        path = os.path.join(out_dir, f"{code}_{tf}.csv")
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(HEADER)
            w.writerows(rows)
        print(f"    {tf}: {len(rows)} 根 -> {os.path.basename(path)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codes", default="sh600519,sh600000,sz000001")
    ap.add_argument("--timeframes", default="1d,1h,4h,15min,5min")
    ap.add_argument("--fqt", type=int, default=1, help="1前复权 2后复权 0不复权")
    ap.add_argument("--all", action="store_true", help="下载全部A股")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()

    tfs = [x.strip() for x in args.timeframes.split(",") if x.strip()]
    codes = fetch_all_codes() if args.all else [c.strip() for c in args.codes.split(",") if c.strip()]
    if args.all:
        print(f"全部A股代码数: {len(codes)}，开始下载（周期: {tfs}）...")
    for code in codes:
        print(f"[ {code} ]")
        download_one(code, tfs, args.fqt, args.out)
    print("完成。")


if __name__ == "__main__":
    main()
