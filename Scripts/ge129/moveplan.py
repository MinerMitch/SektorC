
import unreal, math, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
C=json.load(open("D:/SektorC/Scripts/ge129/route_center.json"))
inside=json.load(open("D:/SektorC/Scripts/ge129/inside.json"))
def stack(x,y):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((t[5].z, t[9].get_actor_label() if t[9] else "", m.get_name() if m else ""))
    return out
def roadinfo(x,y):
    k=min(range(len(C)), key=lambda i:(C[i][0]-x)**2+(C[i][1]-y)**2)
    a=C[max(k-1,0)]; b=C[min(k+1,len(C)-1)]
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); rx,ry=-dy/L,dx/L
    c=C[k]
    # lateral signed distance
    lat=(x-c[0])*rx+(y-c[1])*ry
    # asphalt extent
    left=right=0
    zref=None
    prof={}
    for off in range(-2200,2201,100):
        hs=stack(c[0]+rx*off, c[1]+ry*off)
        prof[off]=hs
    # road z near center
    for off in (0,-300,300,-600,600):
        for h in prof[off]:
            if "sphalt" in h[2]:
                zref=h[0]; break
        if zref is not None: break
    def isroad(off):
        hs=prof[off]
        for h in hs:
            if "sphalt" in h[2] and (zref is None or abs(h[0]-zref)<150) and hs[0][0]-h[0]<2500: return True
        return False
    lo=0
    while lo-100>=-2200 and isroad(lo-100): lo-=100
    hi=0
    while hi+100<=2200 and isroad(hi+100): hi+=100
    return dict(k=k, c=c, r=(rx,ry), lat=lat, lo=lo, hi=hi, zref=zref)
plan=[]
for it in inside:
    x,y,z=it["loc"]
    ri=roadinfo(x,y)
    rx,ry=ri["r"]
    yaw=math.radians(it["yaw"]); cy,sy=math.cos(yaw),math.sin(yaw)
    ex,ey=it["ext"]
    # corners lateral coords
    lats=[]
    for sx in (-1,1):
        for syy in (-1,1):
            px=x+sx*ex*cy - syy*ey*sy
            py=y+sx*ex*sy + syy*ey*cy
            lats.append((px-ri["c"][0])*rx+(py-ri["c"][1])*ry)
    mn,mx=min(lats),max(lats)
    margin=350
    # shift to positive side or negative side
    shift_pos = (ri["hi"]+margin) - mn
    shift_neg = (ri["lo"]-margin) - mx
    shift = shift_pos if abs(shift_pos) < abs(shift_neg) else shift_neg
    plan.append(dict(actor=it["actor"], idx=it["idx"], loc=it["loc"], road_lo=ri["lo"], road_hi=ri["hi"], fp=[round(mn),round(mx)], shift=round(shift), dir=[rx,ry], zref=ri["zref"]))
    print(it["actor"], it["idx"], [round(v) for v in it["loc"]], "road", ri["lo"], ri["hi"], "fp", round(mn), round(mx), "shift", round(shift))
json.dump(plan, open("D:/SektorC/Scripts/ge129/moveplan.json","w"))

