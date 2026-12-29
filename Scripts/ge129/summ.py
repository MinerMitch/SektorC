from collections import Counter
import ast
c = Counter()
rows=[]
for line in open(r"D:\SektorC\Scripts\ge129\scan_inner.txt", encoding="utf-16", errors="ignore"):
    line=line.strip()
    if not line.startswith("("): continue
    t = ast.literal_eval(line)
    s, x, y, z, hs, flag = t
    top = hs[0][1] if hs else "NONE"
    c[top] += 1
    rows.append((s, top, flag))
for k,v in c.most_common(40): print(v,k)
prev=None; start=None; last=None
for s, top, flag in rows:
    if top != prev:
        if prev is not None: print("range", start, "-", last, prev)
        prev=top; start=s
    last=s
print("range", start, "-", last, prev)
