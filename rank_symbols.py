import openpyxl, collections, os, re

XLSX = r'C:\Users\Administrator\Desktop\浪浪交割单 (复制分析用）.xlsx'
TOP = 20

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
counter = collections.Counter()
total_rows = 0
note = []
for ws in wb.worksheets:
    rows = ws.iter_rows(values_only=True)
    header = None
    col_idx = None
    for r in rows:
        r = list(r)
        # 找表头：某单元格为“交易对”
        if header is None:
            for i, c in enumerate(r):
                if c is not None and str(c).strip() == '交易对':
                    header = r
                    col_idx = i
                    break
            if header is None:
                continue
            else:
                continue
        # 数据行
        if col_idx >= len(r):
            continue
        v = r[col_idx]
        if v is None:
            continue
        s = str(v).strip()
        if s == '' or s == '交易对':
            continue
        # 只统计永续/交割类交易对（含 USDT-SWAP）
        if not re.search(r'USDT', s, re.I):
            continue
        counter[s] += 1
        total_rows += 1

print('总有效交易行:', total_rows)
print('出现交易对种类数:', len(counter))
print()
print('前 %d 名（按交易次数）:' % TOP)
ranked = counter.most_common(TOP)
for i, (sym, n) in enumerate(ranked, 1):
    print(f'{i:2d}. {sym:20s} {n}')

# 输出为方便解析的列表
print()
print('SYMBOL_LIST=' + '|'.join(f'{s},{n}' for s, n in ranked))
