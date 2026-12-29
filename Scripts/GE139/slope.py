import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def ground(x, y, ignore=None):
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,4600.0), unreal.Vector(x,y,2500.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore or [], unreal.DrawDebugTrace.NONE, True)
    if not res: return None
    for h in res:
        t = h.to_tuple()
        if not t[0]: continue
        a = t[9]
        lab = a.get_actor_label() if a else "?"
        if "Gantry" in lab: continue
        return (lab, t[4].z, t[7].z)
    return None

gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)

for s in range(-8, 30, 2):
    g = ground(gx + fx*s*100, gy + fy*s*100)
    print("S", s, g)

# collision complexity of track
for a in eas.get_all_level_actors():
    if a and a.get_actor_label()=="SM_Sachsenring_Strecke":
        smc = a.static_mesh_component
        sm = smc.static_mesh
        body = sm.get_editor_property("body_setup")
        print("COLL", smc.get_collision_enabled(), smc.get_collision_profile_name())
        try:
            print("TRACEFLAG", body.get_editor_property("collision_trace_flag"))
        except Exception as e:
            print("tf", e)
        print("MATS", [smc.get_material(i).get_path_name() if smc.get_material(i) else None for i in range(smc.get_num_materials())])

# compare offroad meshes
for p in ["/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar", "/Game/SektorC/UE5_AAA_Upgrade/Vehicles/BP_SektorC_Offroad_Patrol"]:
    gc = unreal.EditorAssetLibrary.load_blueprint_class(p)
    cdo = unreal.get_default_object(gc)
    mesh = cdo.get_editor_property("mesh")
    sk = mesh.get_editor_property("skeletal_mesh_asset")
    mats = [mesh.get_material(i).get_name() if mesh.get_material(i) else None for i in range(mesh.get_num_materials())]
    print("MESH", p, sk.get_path_name() if sk else None, mats)

print("DIRTY_MAPS", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("DIRTY_CONTENT", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
