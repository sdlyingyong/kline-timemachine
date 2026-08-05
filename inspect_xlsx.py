import openpyxl, collections, os

PATH = r'C:\Users\Administrator\Desktop\浪浪交割单 (复制分析用）.xlsx'
wb = openpyxl.load_workbook(PATH, read_only=True, data_only=True)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("\n==== SHEET:", ws.title, " dims:", ws.max_row, "x", ws.max_column, "====")
    rows = ws.iter_rows(values_only=True)
    try:
        header = next(rows)
    except StopIteration:
        print("  (empty)")
        continue
    print("HEADER:", header)
    # show first 3 data rows
    for i, r in enumerate(rows):
        if i >= 3:
            break
        print("  ROW%d:" % i, r)
    # try to find a symbol-like column
    sym_cands = []
    for idx, h in enumerate(header):
        if h is None:
            continue
        s = str(h)
        if any(k in s for k in ['币种','交易对','symbol','合约','标的','品种','币','pair','Pair']):
            sym_cands.append((idx, s))
    print("SYM_COL_CANDIDATES:", sym_cands)
    if sym_cands:
        for idx, name in sym_cands:
            cnt = collections.Counter()
            n = 0
            for r in ws.iter_rows(values_only=True):
                n += 1
                if n == 1:
                    continue
                v = r[idx] if idx < len(r) else None
                if v is not None and str(v).strip() != '':
                    cnt[str(v).strip()] += 1
            print("  >>> counts by [%s] (col %d):" % (name, idx))
            for k, v in cnt.most_common(20):
                print("      %-20s %d" % (k, v))
            print("  total rows counted:", sum(cnt.values()))
