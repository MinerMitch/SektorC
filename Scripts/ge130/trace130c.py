import unreal, struct
from collections import Counter
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
with open("D:/SektorC/Scripts/ge130/cur/GE118_LeipzigerStr_Asphalt_Ribbon.bin","rb") as f:
    nv,nt,nm=struct.unpack('iii',f.read(12))
    V=[struct.unpack('ddd',f.read(24)) for _ in range(nv)]
    T=[struct.unpack('iii',f.read(12)) for _ in range(nt)]
    M=[struct.unpack('i',f.read(4))[0] for _ in range(nm)]
rows=[]
for ti in range(nt):
    P=[V[k] for k in T[ti]]
    for (u,v) in ((1/3,1/3),(0.6,0.2),(0.2,0.6),(0.2,0.2)):
        ww=1-u-v
        x=u*P[0][0]+v*P[1][0]+ww*P[2][0]; y=u*P[0][1]+v*P[1][1]+ww*P[2][1]; z=u*P[0][2]+v*P[1][2]+ww*P[2][2]
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z+300), unreal.Vector(x,y,z-300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        best=None
        for h in hits or []:
            t=h.to_tuple(); loc=t[5]; actor=t[9]
            if actor is None: continue
            if best is None or loc.z>best[0]: best=(loc.z, actor.get_actor_label())
        rows.append((x,y,M[ti],best[1] if best else 'NO_HIT',(best[0]-z) if best else 0))
def fr(sel): return [(round(x),round(y),m,lab,round(dz,1)) for x,y,m,lab,dz in sel if lab!='GE118_LeipzigerStr_Asphalt_Ribbon' and dz>-2.0]
j=[r for r in rows if -156000<=r[0]<=-134000 and -90000<=r[1]<=-78000 and r[2]!=3]
f=fr(j); print("Kreuzung Fahrbahn samples",len(j),"foreign",len(f)); [print("  ",q) for q in f]
c=[r for r in rows if -200000<=r[0]<=-60000 and r[2]!=3]
f=fr(c); print("Korridor Fahrbahn samples",len(c),"foreign",len(f))
for q in f:
    if q[3]!='GE117_SM_Borna_Bridge': print("  ",q)
