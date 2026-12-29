import ast
for line in open(r"D:\SektorC\Scripts\ge129\scan_inner.txt", encoding="utf-16", errors="ignore"):
    line=line.strip()
    if not line.startswith("("): continue
    s = ast.literal_eval(line)[0]
    if 80 <= s <= 130 or 1050 <= s <= 1130 or 2210 <= s <= 2245 or 3080 <= s <= 3105 or 3960 <= s <= 3980 or s in (1171,):
        print(line)