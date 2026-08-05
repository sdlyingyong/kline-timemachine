import requests, time, json

HDR = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
    "Accept": "*/*",
    "Referer": "https://gushitong.baidu.com/index/ab-000001",
}
BASE = "https://finance.pae.baidu.com/vapi/v1/getkline"

def q(params, name):
    try:
        r = requests.get(BASE, params=params, headers=HDR, timeout=20)
        try:
            d = json.loads(r.text)
        except Exception:
            print("[%s] non-json len=%d | %s" % (name, len(r.text), r.text[:80]))
            return
        res = d.get("Result")
        print("[%s] ResultCode=%s Num=%s hasResult=%s" % (
            name, d.get("ResultCode"), d.get("ResultNum"), bool(res)))
        if res and isinstance(res, (list, dict)):
            print("   结构样例:", str(res)[:160])
    except Exception as e:
        print("[%s] ERR %s" % (name, str(e)[:80]))

now = int(time.time() * 1000)
old = int(time.mktime(time.strptime("2006-01-01", "%Y-%m-%d")) * 1000)
end_s = "20260728150000"
beg_s = "20060101090000"

# 代码格式 + 周期 组合
for code in ["ab-000001", "sh000001", "1A0001", "000001"]:
    for period in ["day", "60", "60m", "5", "15"]:
        q({"code": code, "period": period, "type": "normal"}, "%s/%s" % (code, period))

print("=== 带时间范围尝试 ===")
for code in ["ab-000001", "sh000001"]:
    q({"code": code, "period": "day", "type": "normal", "begin": str(beg_s), "end": str(end_s)},
      "%s/day+range" % code)
    q({"code": code, "period": "60", "type": "normal", "begin": str(beg_s), "end": str(end_s)},
      "%s/60+range" % code)
