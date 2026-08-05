import requests

HDR = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
    "Accept": "*/*",
    "Referer": "https://gushitong.baidu.com/",
}

def show(name, url, p=None):
    try:
        r = requests.get(url, params=p, headers=HDR, timeout=20)
        t = r.text
        head = t[:90].replace("\n", " ").replace("\r", " ")
        print("[%s] %s len=%d head=%s" % (name, r.status_code, len(t), head))
    except Exception as e:
        print("[%s] ERR %s" % (name, str(e)[:90]))

# 百度股市通候选
show("百度A-day", "https://gushitong.baidu.com/api/getKline", {"code": "sh000001", "period": "day", "type": "normal"})
show("百度B-60", "https://gushitong.baidu.com/api/getKline", {"code": "sh000001", "period": "60", "type": "normal"})
show("百度C-60m", "https://gushitong.baidu.com/api/getKline", {"code": "sh000001", "period": "60m", "type": "normal"})

# 雪球
show("雪球60m", "https://stock.xueqiu.com/v5/stock/chart/kline.json", {"symbol": "SH000001", "period": "60m", "one_day": "1"})

# 雅虎原始
try:
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5ESSEC",
                     params={"interval": "1h", "range": "1y"},
                     headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    print("[Yahoo] %s len=%d head=%s" % (r.status_code, len(r.text), r.text[:90]))
except Exception as e:
    print("[Yahoo] ERR", str(e)[:90])
