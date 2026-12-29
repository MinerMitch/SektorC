import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
gx, gy = -942108.2, 167468.2
track_yaw = -34.7
yaw = math.radians(track_yaw)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
def xy(s_m, t_m):
    return (gx + fx*s_m*100 + rx*t_m*100, gy + fy*s_m*100 + ry*t_m*100)
actors = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
ps = actors["SC_PlayerStart_Salzstrasse37"]
ignore = [ps] + [a for a in actors.values() if isinstance(a, unreal.WheeledVehiclePawn)]
x, y = xy(-9.3, 0.0)
res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,4600), unreal.Vector(x,y,2500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
g = None
for h in res or []:
    t = h.to_tuple()
    if t[0] and t[9] and "Gantry" not in t[9].get_actor_label():
        g = (t[9].get_actor_label(), t[4].z)
        break
ps.set_actor_location_and_rotation(unreal.Vector(x, y, g[1] + 96.0), unreal.Rotator(0, 0, track_yaw), False, True)
loc = ps.get_actor_location()
print("PS (%.1f, %.1f, %.1f) ground %s %.1f" % (loc.x, loc.y, loc.z, g[0], g[1]))
for n in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","BP_VehicleAdvOffroadCar_Sachsenring"):
    a = actors[n]
    print(n, a.get_actor_location(), "dist %.2f" % (loc.distance(a.get_actor_location())/100))
print("SAVE", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
