import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
off = A["BP_SektorC_Offroad_Salzstrasse37"]
eau = A["BP_Auto_Salzstrasse37"]
for c in off.get_components_by_class(unreal.StaticMeshComponent):
    if c.get_name() == "Chassis":
        c.set_collision_profile_name("NoCollision")
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        print("chassis coll now", c.get_collision_enabled(), c.get_collision_profile_name())
cars = [off, eau]
def ground(x, y):
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, cars, unreal.DrawDebugTrace.NONE, True)
    for h in hs or []:
        t = h.to_tuple()
        return t[4].z, t[9].get_actor_label()
    return None, None
# slots on the parking strip NW of SM_Salz_GE111_Car_10
slots = {"BP_Auto_Salzstrasse37": (-19222.0, -3367.0), "BP_SektorC_Offroad_Salzstrasse37": (-19808.0, -2900.0)}
for lab, (x, y) in slots.items():
    a = A[lab]
    z, g = ground(x, y)
    a.set_actor_location_and_rotation(unreal.Vector(x, y, z + 6.0), unreal.Rotator(0.0, 0.0, 141.0), False, True)
    print(lab, a.get_actor_location(), a.get_actor_rotation(), "ground", z, g)
print("dirty", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
