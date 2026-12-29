import unreal, struct, json
from collections import Counter
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
with open("D:/SektorC/Scripts/ge130/cur/GE118_LeipzigerStr_Asphalt_Ribbon.bin","rb") as f:
    nv,nt,nm=struct.unpack('iii',f.read(12))
    V=[struct.unpack('ddd',f.read(24)) for _ in range(nv)]
    T=[struct.unpack('iii',f.read(12)) for _ in range(nt)]
    M=[struct.unpack('i',f.read(4))[0] for _ in range(nm)]
cnt=Counter(); foreign=[]; n=0
objs=[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]
for ti in range(nt):
    if M[ti]==3: continue  # Bankett
    P=[V[k] for k in T[ti]]
    for (u,v) in ((1/3,1/3),(0.6,0.2),(0.2,0.6),(0.2,0.2)):
        ww=1-u-v
        x=u*P[0][0]+v*P[1][0]+ww*P[2][0]; y=u*P[0][1]+v*P[1][1]+ww*P[2][1]; z=u*P[0][2]+v*P[1][2]+ww*P[2][2]
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z+300), unreal.Vector(x,y,z-300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        n+=1
        if not hits:
            cnt['NO_HIT']+=1; continue
        best=None
        for h in hits:
            t=h.to_tuple()
            loc=t[5]; actor=t[9]; comp=t[10]
            if actor is None: continue
            if best is None or loc.z>best[0]:
                best=(loc.z, actor.get_actor_label(), comp.get_name() if comp else None)
        if best is None:
            cnt['NO_HIT']+=1; continue
        cnt[best[1]]+=1
        if best[1]!='GE118_LeipzigerStr_Asphalt_Ribbon' and best[0] > z-2.0:
            foreign.append((round(x),round(y),best[1],best[2],round(best[0]-z,1)))
print("samples", n)
for k,v in cnt.most_common(): print("  top", k, v)
print("foreign_above_ribbon", len(foreign))
fc=Counter(f[2] for f in foreign)
print(dict(fc))
for f in foreign[:25]: print("  ", f)
