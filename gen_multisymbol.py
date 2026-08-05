"""
生成「多品种时光机」数据：
- BTC/ETH：复用本地已有的永续全量 15m 分块（data/fut_data/btc_15m_*.json），并聚合成 1d/4h/1h。
- 其余 8 个：读取 crypto_15m_csv/<COIN>_15m.csv（现货 15m），聚合成 1d/4h/1h，并分块 15m。
所有品种统一输出 1d/4h/1h（内联数组）+ 15m（分块），格式完全兼容原 index.html 数据层。
输出目录：多品种时光机/data 与 多品种时光机/data/fut_data
"""
import os, json, csv, calendar, datetime, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "多品种时光机")
DATA = os.path.join(OUT, "data")
FUT = os.path.join(DATA, "fut_data")
os.makedirs(FUT, exist_ok=True)

CHUNK = 20000

# (UI名, 全局变量名, 本地前缀或None, 来源)
COINS = [
    ("BTC",  "BTCFUT_DATA",  "btc",  "local"),
    ("ETH",  "ETHFUT_DATA",  "eth",  "local"),
    ("PEPE", "PEPEFUT_DATA", None,   "csv"),
    ("TRB",  "TRBFUT_DATA",  None,   "csv"),
    ("APT",  "APTFUT_DATA",  None,   "csv"),
    ("WLD",  "WLDFUT_DATA",  None,   "csv"),
    ("LUNA", "LUNAFUT_DATA", None,   "csv"),
    ("CFX",  "CFXFUT_DATA",  None,   "csv"),
    ("OP",   "OPFUT_DATA",   None,   "csv"),
    ("SOL",  "SOLFUT_DATA",  None,   "csv"),
    ("DOGE", "DOGEFUT_DATA", None,   "csv"),
    ("GALA", "GALAFUT_DATA", None,   "csv"),
    ("LUNC", "LUNCFUT_DATA", None,   "csv"),
    ("BLUR", "BLURFUT_DATA", None,   "csv"),
    ("LTC",  "LTCFUT_DATA",  None,   "csv"),
    ("ORDI", "ORDIFUT_DATA", None,   "csv"),
    ("FIL",  "FILFUT_DATA",  None,   "csv"),
    ("BCH",  "BCHFUT_DATA",  None,   "csv"),
    ("CHZ",  "CHZFUT_DATA",  None,   "csv"),
    ("YGG",  "YGGFUT_DATA",  None,   "csv"),
]


def em_of(tstr):
    dt = datetime.datetime.strptime(tstr, "%Y-%m-%d %H:%M:%S")
    return calendar.timegm(dt.timetuple()) // 60  # UTC epoch minutes


def aggregate(bars, M):
    """bars: list of [t,o,h,l,c,v,qv]; 返回按 M 分钟对齐聚合后的 9 字段 bar 列表"""
    out = []
    cur_key = None
    o = h = l = c = v = qv = None
    b0 = None
    for bar in bars:
        t, bo, bh, bl, bc, bv, bq = bar[0], bar[1], bar[2], bar[3], bar[4], bar[5], bar[6]
        k = em_of(t) // M
        if cur_key is None:
            cur_key, o, h, l, c, v, qv, b0 = k, bo, bh, bl, bc, bv, bq, t
        elif k != cur_key:
            bs = datetime.datetime.utcfromtimestamp(cur_key * M * 60).strftime("%Y-%m-%d %H:%M:%S")
            out.append([bs, o, h, l, c, round(v, 6), round(qv, 4), 0.0, ""])
            cur_key, o, h, l, c, v, qv, b0 = k, bo, bh, bl, bc, bv, bq, t
        else:
            h = max(h, bh); l = min(l, bl); c = bc; v += bv; qv += bq
    if cur_key is not None:
        bs = datetime.datetime.utcfromtimestamp(cur_key * M * 60).strftime("%Y-%m-%d %H:%M:%S")
        out.append([bs, o, h, l, c, round(v, 6), round(qv, 4), 0.0, ""])
    return out


def load_local_15m(prefix):
    bars = []
    i = 0
    while True:
        p = os.path.join(ROOT, "data", "fut_data", f"{prefix}_15m_{i:04d}.json")
        if not os.path.exists(p):
            break
        arr = json.load(open(p, encoding="utf-8"))
        for r in arr:
            bars.append([r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]), float(r[6])])
        i += 1
    return bars


def load_csv_15m(coin):
    bars = []
    p = os.path.join(ROOT, "crypto_15m_csv", f"{coin}_15m.csv")
    with open(p, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        next(rd)
        for row in rd:
            o, h, l, c, v = float(row[1]), float(row[2]), float(row[3]), float(row[4]), float(row[5])
            qv = v * c
            bars.append([row[0], o, h, l, c, v, qv, 0.0, ""])
    return bars


def write_chunks(coin, bars15):
    base = f"data/fut_data/{coin}_15m"
    n = len(bars15)
    nchunks = (n + CHUNK - 1) // CHUNK
    for ci in range(nchunks):
        seg = bars15[ci * CHUNK:(ci + 1) * CHUNK]
        arr_json = json.dumps(seg, ensure_ascii=False)
        with open(os.path.join(FUT, f"{coin}_15m_{ci:04d}.json"), "w", encoding="utf-8") as f:
            f.write(arr_json)
        with open(os.path.join(FUT, f"{coin}_15m_{ci:04d}.js"), "w", encoding="utf-8") as f:
            f.write('window.__CHUNK__=window.__CHUNK__||{};window.__CHUNK__["%s_%d"]=%s;' % (base, ci, arr_json))
    return {
        "__chunked": "True", "base": base, "chunkSize": str(CHUNK),
        "total": str(n), "chunks": str(nchunks),
        "first": bars15[0][0], "last": bars15[-1][0]
    }


def write_data_js(varname, coin, d1d, d4h, d1h, meta15):
    obj = {
        "1d": d1d, "4h": d4h, "1h": d1h, "15m": meta15
    }
    with open(os.path.join(DATA, f"{coin}_data.js"), "w", encoding="utf-8") as f:
        f.write("window.%s=" % varname)
        f.write(json.dumps(obj, ensure_ascii=False))
        f.write(";")


def main():
    for name, var, prefix, src in COINS:
        coin = name.lower()
        if src == "local":
            print(f"[{name}] 复用本地永续 15m ...", flush=True)
            bars15 = load_local_15m(prefix)
            # 复制已有分块文件
            i = 0
            while True:
                jp = os.path.join(ROOT, "data", "fut_data", f"{prefix}_15m_{i:04d}.json")
                if not os.path.exists(jp):
                    break
                shutil.copy(jp, os.path.join(FUT, f"{coin}_15m_{i:04d}.json"))
                shutil.copy(jp[:-5] + ".js", os.path.join(FUT, f"{coin}_15m_{i:04d}.js"))
                i += 1
            meta15 = {
                "__chunked": "True", "base": f"data/fut_data/{coin}_15m",
                "chunkSize": str(CHUNK), "total": str(len(bars15)),
                "chunks": str((len(bars15) + CHUNK - 1) // CHUNK),
                "first": bars15[0][0], "last": bars15[-1][0]
            }
        else:
            print(f"[{name}] 读取 CSV 15m ...", flush=True)
            bars15 = load_csv_15m(name)
            meta15 = write_chunks(coin, bars15)
        d1d = aggregate(bars15, 1440)
        d4h = aggregate(bars15, 240)
        d1h = aggregate(bars15, 60)
        write_data_js(var, coin, d1d, d4h, d1h, meta15)
        print(f"[{name}] done: 15m={len(bars15)}  1d={len(d1d)} 4h={len(d4h)} 1h={len(d1h)}  "
              f"range {bars15[0][0]} ~ {bars15[-1][0]}", flush=True)
    print("ALL DONE ->", OUT)


if __name__ == "__main__":
    main()
