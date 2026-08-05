import baostock as bs

lg = bs.login()
print("login:", lg.error_code, lg.error_msg)

def q(code, freq, start='2006-01-01', end='2026-07-28'):
    rs = bs.query_history_k_data_plus(
        code, "date,time,open,high,low,close,volume,amount",
        start_date=start, end_date=end, frequency=freq, adjustflag='3')
    rows = []
    while (rs.error_code == '0') & rs.next():
        rows.append(rs.get_row_data())
    print("  [%s freq=%s] rows=%d  first=%s  last=%s" % (
        code, freq, len(rows), rows[0] if rows else None, rows[-1] if rows else None))
    return rows

print("指数日线:")
q('sh.000001', 'd')
print("指数60min:")
q('sh.000001', '60')
print("指数5min:")
q('sh.000001', '5')
print("个股(浦发600000)60min 验证分钟线功能:")
q('sh.600000', '60', start='2024-01-01', end='2024-02-01')

bs.logout()
