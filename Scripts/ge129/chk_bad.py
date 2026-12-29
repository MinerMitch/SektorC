
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l]
def st(x,y,z):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z+250), unreal.Vector(x,y,z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((round(t[5].z), t[9].get_actor_label()[:30], m.get_name() if m else None))
    return out[:3]
checks={"GE127_Lane_CityRing_CCW":[265],"GE127_Lane_CityRing_CW":[125],"GE129_Lane_B95_out":[10,15,2670],"GE129_Lane_B95_in":[710]}
for lab,ds in checks.items():
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    for dm in ds:
        for dd in range(dm-15, dm+16, 5):
            p=sp.get_location_at_distance_along_spline(dd*100, unreal.SplineCoordinateSpace.WORLD)
            r=sp.get_right_vector_at_distance_along_spline(dd*100, unreal.SplineCoordinateSpace.WORLD)
            row=[]
            for off in (-200,-100,0,100,200):
                row.append((off, st(p.x+r.x*off,p.y+r.y*off,p.z)))
            print(lab, dd, round(p.z), row)
    print()
for lab in ("HISM_NWO_Infotafel",):
    if lab in acts:
        o,e=acts[lab].get_actor_bounds(False); print(lab,o,e)
