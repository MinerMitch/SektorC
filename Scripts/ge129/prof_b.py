
import unreal, math, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
inside=json.load(open("D:/SektorC/Scripts/ge129/inside.json"))
def stack(x,y):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((round(t[5].z), (t[9].get_actor_label() if t[9] else "")[:18], (m.get_name() if m else "")[:16]))
    return out[:3]
lanes=["GE129_Lane_B95_out","GE129_Lane_B95_in"]
LS=[]
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length(); d=0
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        f=sp.get_direction_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        LS.append((p.x,p.y,p.z,f.x,f.y,lab))
        d+=200
for it in inside:
    x,y,z=it["loc"]
    s=min(LS, key=lambda s:(s[0]-x)**2+(s[1]-y)**2)
    fx,fy=s[3],s[4]; L=math.hypot(fx,fy); rx,ry=-fy/L,fx/L
    print("##", it["actor"], it["idx"], "lane", s[5], "lanez", round(s[2]))
    row=[]
    for off in range(-2400,2401,200):
        hs=stack(s[0]+rx*off, s[1]+ry*off)
        row.append(f"{off//100}:" + ",".join(f"{h[0]}{'A' if 'sphalt' in h[2] else h[1][:8]}" for h in hs))
    print("  "+" | ".join(row))
