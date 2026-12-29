import unreal, math, json
line=json.load(open("D:/SektorC/Scripts/ge130/ribbon_line.json"))
pts=[]
for i in range(len(line)-1):
    a=line[i]; b=line[i+1]
    d=math.hypot(b[0]-a[0], b[1]-a[1]); n=max(1,int(d/2500))
    for k in range(n):
        t=k/n; pts.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t))
pts.append(tuple(line[-1]))
for i,p in enumerate(pts):
    print(i, round(p[0]), round(p[1]), round(p[2]))
