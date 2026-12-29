import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def hits(x, y, ztop, zbot, ignore):
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,ztop), unreal.Vector(x,y,zbot), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    out = []
    if not res: return out
    for h in res:
        t = h.to_tuple()
        if not t[0]: continue
        a = t[9]
        out.append((a.get_actor_label() if a else "?", round(t[4].z,1)))
    return out

for a in eas.get_all_level_actors():
    if a and a.get_actor_label() in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37"):
        loc = a.get_actor_location()
        print(a.get_actor_label(), "z", round(loc.z,1), "under", hits(loc.x, loc.y, loc.z+200, loc.z-800, [a]))
        mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
        if mesh:
            try:
                sk = mesh.get_editor_property("skeletal_mesh_asset")
                b = sk.get_bounds()
                print("  mesh", sk.get_name(), "origin", b.origin, "extent", b.box_extent)
            except Exception as e:
                print("  mesh err", e)

paths = [
"/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar",
"/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
"/Game/CitySampleVehicles/Blueprint/BP_Vehicle",
"/Game/CitySampleVehicles/vehicle02_Car/BP_vehicle02_Car",
"/Game/CitySampleVehicles/vehicle08_Trailer/BP_trailer01_Truck",
]
for p in paths:
    gc = unreal.EditorAssetLibrary.load_blueprint_class(p)
    cdo = unreal.get_default_object(gc)
    mv = cdo.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
    wheels = None
    if mv:
        try:
            ws = mv.get_editor_property("wheel_setups")
            wheels = len(ws)
            names = []
            for s in ws:
                wc = s.get_editor_property("wheel_class")
                names.append(wc.get_name() if wc else "None")
            wheels = (len(ws), names)
        except Exception as e:
            wheels = str(e)
    print("WHEELS", p, wheels)
