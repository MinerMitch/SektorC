
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
c=comp("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg"); t=c.get_instance_transform(44,True); L=t.translation
print("sign44", round(L.x), round(L.y), round(L.z), t.scale3d, c.is_visible())
ign=[]; z0=L.z+3000; hits=[]
for n in range(8):
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(L.x,L.y,z0), unreal.Vector(L.x,L.y,L.z-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    if h is None: break
    tt=h.to_tuple()
    if not tt[0]: break
    a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z))); ign.append(a); z0=tt[4].z-0.5
print("stack", hits)
# road direction from ribbon triangles of material 0 near point: use longest edge direction histogram
def roaddir(x,y,R=1500):
    hist=[0.0]*180
    for ti in range(len(RT)):
        if RM[ti]!=0: continue
        p=[RV[k] for k in RT[ti]]
        cx=sum(q[0] for q in p)/3; cy=sum(q[1] for q in p)/3
        if (cx-x)**2+(cy-y)**2>R*R: continue
        for a_,b_ in ((0,1),(1,2),(2,0)):
            dx=p[b_][0]-p[a_][0]; dy=p[b_][1]-p[a_][1]
            ln=math.hypot(dx,dy)
            ang=math.degrees(math.atan2(dy,dx))%180
            hist[int(ang)%180]+=ln
    # smooth
    best=max(range(180), key=lambda a: sum(hist[(a+k)%180] for k in (-2,-1,0,1,2)))
    return best
cars=[("HISM_NWO_Auto_Limousine_Rot",1),("HISM_NWO_Auto_Limousine_Grau",5),("HISM_NWO_Auto_Limousine_Grau",19),("HISM_NWO_Auto_Kombi_Gruen",7)]
for lb,i in cars:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation
    print(lb, i, "yaw", round(t.rotation.rotator().yaw,1), "roaddir", roaddir(L.x,L.y))

