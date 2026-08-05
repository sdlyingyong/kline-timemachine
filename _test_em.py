import requests

hdr = {"User-Agent": "Mozilla/5.0"}
em = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
for klt, name in [(101, "day"), (5, "5min"), (15, "15min"), (30, "30min"), (60, "60min")]:
    params = {
        "fields1": "f1,f2,f3,f4,f5,f6",
        "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
        "ut": "fa5fd194cee8f7f5c25d1b5c7b21d1d9",
        "secid": "1.600519",
        "klt": str(klt),
        "fqt": "1",
        "beg": "0",
        "end": "20500101",
    }
    try:
        r = requests.get(em, params=params, headers=hdr, timeout=20)
        txt = r.text
        # 提取 klines 数量
        try:
            d = r.json()
            kls = d.get("data", {}).get("klines", []) if d.get("data") else []
            print(f"{name:6} status={r.status_code} klines={len(kls)} sample={kls[-1] if kls else 'NONE'}")
        except Exception as e:
            print(f"{name:6} status={r.status_code} json-err={e} head={txt[:120]}")
    except Exception as e:
        print(f"{name:6} REQ-ERR {e}")
