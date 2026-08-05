import csv

def load(csv_path):
    rows = []
    prev_close = None
    with open(csv_path, encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        for row in r:
            d = row['date']
            o, h, l, c, v = (float(row[k]) for k in ('open', 'high', 'low', 'close', 'volume'))
            pct = 0.0 if prev_close is None else (c - prev_close) / prev_close * 100
            prev_close = c
            rows.append([d, f"{o:.2f}", f"{h:.2f}", f"{l:.2f}", f"{c:.2f}",
                         f"{v:.2f}", "", f"{pct:.2f}", ""])
    return rows

def emit(var, rows, path):
    lines = [', '.join(f'["{r[0]}", "{r[1]}", "{r[2]}", "{r[3]}", "{r[4]}", "{r[5]}", "{r[6]}", "{r[7]}", "{r[8]}"]')
             for r in rows]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'window.{var} = {{"1d": [\n')
        f.write(",\n".join(lines))
        f.write("\n]};\n")
    print(f"{var}: {len(rows)} 根 -> {path}")

if __name__ == '__main__':
    emit("BTC_DATA", load("BTCUSDT_1d.csv"), "btc_data.js")
    emit("ETH_DATA", load("ETHUSDT_1d.csv"), "eth_data.js")
