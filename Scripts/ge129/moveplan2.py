
import unreal, math, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
inside=json.load(open("D:/SektorC/Scripts/ge129/inside.json"))
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in"]
LS=[]
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length(); d=0
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        f=sp.get_direction_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        LS.append((p.x,p.y,p.z,f.x,f.y,lab))
        d+=200
def stack(x,y):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((t[5].z, t[9].get_actor_label() if t[9] else "", m.get_name() if m else ""))
    return out
plan=[]
for it in inside:
    x,y,z=it["loc"]
    s=min(LS, key=lambda s:(s[0]-x)**2+(s[1]-y)**2)
    fx,fy=s[3],s[4]; L=math.hypot(fx,fy); rx,ry=-fy/L,fx/L
    # find cross-section center: sample along right axis from lane point, asphalt if any hit asphalt within 25m below top and near road height
    prof={}
    for off in range(-2400,2401,100):
        prof[off]=stack(s[0]+rx*off, s[1]+ry*off)
    # road z: median of asphalt hits close to lane z
    zs=[h[0] for off,hs in prof.items() for h in hs if "sphalt" in h[2] and abs(h[0]-s[2])<200]
    zref=sorted(zs)[len(zs)//2] if zs else s[2]
    def isroad(off):
        hs=prof[off]
        return any("sphalt" in h[2] and abs(h[0]-zref)<150 and hs[0][0]-h[0]<2500 for h in hs)
    # find asphalt run containing lane offset 0 or nearest
    offs=list(range(-2400,2401,100))
    runs=[]; cur=[]
    for off in offs:
        if isroad(off): cur.append(off)
        else:
            if cur: runs.append(cur); cur=[]
    if cur: runs.append(cur)
    if not runs:
        print("norun", it["actor"], it["idx"]); continue
    run=min(runs, key=lambda r: 0 if r[0]<=0<=r[-1] else min(abs(r[0]),abs(r[-1])))
    lo,hi=run[0]-50, run[-1]+50
    yaw=math.radians(it["yaw"]); cy,sy=math.cos(yaw),math.sin(yaw)
    ex,ey=it["ext"]
    lats=[]
    for sx in (-1,1):
        for syy in (-1,1):
            px=x+sx*ex*cy - syy*ey*sy
            py=y+sx*ex*sy + syy*ey*cy
            lats.append((px-s[0])*rx+(py-s[1])*ry)
    mn,mx=min(lats),max(lats)
    margin=400
    shift_pos=(hi+margin)-mn
    shift_neg=(lo-margin)-mx
    shift = shift_pos if abs(shift_pos)<abs(shift_neg) else shift_neg
    overlap = not (mx < lo or mn > hi)
    plan.append(dict(actor=it["actor"], idx=it["idx"], loc=it["loc"], road=[lo,hi], fp=[mn,mx], shift=shift, dir=[rx,ry], overlap=overlap, zref=zref))
    print(it["actor"], it["idx"], [round(v) for v in it["loc"]], "road", lo, hi, "fp", round(mn), round(mx), "shift", round(shift), "overlap", overlap)
json.dump(plan, open("D:/SektorC/Scripts/ge129/moveplan.json","w"))
