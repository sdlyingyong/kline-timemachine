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
        head = t[:80].replace("\n", " ")
        print("[%s] %s len=%d | %s" % (name, r.status_code, len(t), head))
    except Exception as e:
        print("[%s] ERR %s" % (name, str(e)[:90]))

# 百度原接口加 from=pc
show("百度-from=pc-day", "https://gushitong.baidu.com/api/getKline",
     {"from": "pc", "code": "sh000001", "period": "day", "type": "normal"})
# pae.baidu.com 系候选
show("pae-finance-day", "https://finance.pae.baidu.com/api/getKline",
     {"code": "sh000001", "period": "day", "type": "normal"})
show("pae-stock-day", "https://stock.pae.baidu.com/api/getKline",
     {"code": "sh000001", "period": "day", "type": "normal"})
# 百度股市通页面里可能的 kline 路径
show("pae-finance-kline", "https://finance.pae.baidu.com/vapi/v1/getkline",
     {"code": "sh000001", "period": "day"})
show("gushitong-kline2", "https://gushitong.baidu.com/vapi/v1/getkline",
     {"code": "sh000001", "period": "day"})
