import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
gx, gy = -942108.2, 167468.2
track_yaw = -34.7
yaw = math.radians(track_yaw)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)

def xy(s_m, t_m):
    return (gx + fx*s_m*100 + rx*t_m*100, gy + fy*s_m*100 + ry*t_m*100)

def ground(x, y, ignore):
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,4600.0), unreal.Vector(x,y,2500.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    if res:
        for h in res:
            t = h.to_tuple()
            if not t[0]:
                continue
            a = t[9]
            lab = a.get_actor_label() if a else "?"
            if "Gantry" in lab:
                continue
            return lab, t[4].z
    return None

actors = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
ps = actors["SC_PlayerStart_Salzstrasse37"]
ignore = [ps] + [actors[n] for n in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","BP_VehicleAdvOffroadCar_Sachsenring")]
x, y = xy(-8.2, 2.4)
g = ground(x, y, ignore)
ps.set_actor_location_and_rotation(unreal.Vector(x, y, g[1] + 96.0), unreal.Rotator(0.0, 0.0, track_yaw), False, True)
loc = ps.get_actor_location()
print("PLAYERSTART xyz=(%.1f, %.1f, %.1f) ground=%s %.1f yaw=%.1f" % (loc.x, loc.y, loc.z, g[0], g[1], ps.get_actor_rotation().yaw))
for n in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","BP_VehicleAdvOffroadCar_Sachsenring"):
    print("DIST", n, round(loc.distance(actors[n].get_actor_location())/100.0, 2))
print("SAVE", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
print("DIRTY_MAPS", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
