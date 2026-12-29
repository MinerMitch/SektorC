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
    best = None
    if res:
        for h in res:
            t = h.to_tuple()
            if not t[0]:
                continue
            a = t[9]
            lab = a.get_actor_label() if a else "?"
            if "Gantry" in lab:
                continue
            if "Strecke" in lab or "Terrain" in lab or "Curbs" in lab:
                return lab, t[4].z
            if best is None:
                best = (lab, t[4].z)
    return best

actors = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}

# spawn template offroad if missing
label_off2 = "BP_VehicleAdvOffroadCar_Sachsenring"
if label_off2 not in actors:
    cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar")
    spawned = eas.spawn_actor_from_class(cls, unreal.Vector(gx, gy, 4100.0), unreal.Rotator(0.0, 0.0, track_yaw))
    spawned.set_actor_label(label_off2)
    actors[label_off2] = spawned
    print("SPAWNED", label_off2, spawned.get_class().get_name())
else:
    print("EXISTS", label_off2)

# layout
# front row s=+4: sports t=-3.0, patrol t=+3.0
# rear row s=-5: template offroad t=0
# player s=-12, t=+2.6 behind/beside, looking along track
plan = [
    ("BP_Auto_Salzstrasse37", 4.0, -3.0, 32.0),
    ("BP_SektorC_Offroad_Salzstrasse37", 4.0, 3.0, 22.0),
    (label_off2, -5.0, 0.0, 22.0),
]

ignore = [actors[n] for n,_,_,_ in plan if n in actors]
ps = actors.get("SC_PlayerStart_Salzstrasse37")
if ps:
    ignore.append(ps)

for name, s, t, lift in plan:
    a = actors[name]
    x, y = xy(s, t)
    g = ground(x, y, ignore)
    z = g[1] + lift
    a.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, track_yaw), False, True)
    loc = a.get_actor_location()
    print("PLACE|%s|%s|s=%.1f|t=%.1f|xyz=(%.1f, %.1f, %.1f)|ground=%s %.1f|yaw=%.1f" % (name, a.get_class().get_name(), s, t, loc.x, loc.y, loc.z, g[0], g[1], a.get_actor_rotation().yaw))

# player start
x, y = xy(-12.0, 2.6)
g = ground(x, y, ignore)
z = g[1] + 96.0
ps.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, track_yaw), False, True)
loc = ps.get_actor_location()
print("PLAYERSTART|%s|xyz=(%.1f, %.1f, %.1f)|ground=%s %.1f|yaw=%.1f" % (ps.get_actor_label(), loc.x, loc.y, loc.z, g[0], g[1], ps.get_actor_rotation().yaw))

# verify spacing
pts = []
for name, s, t, lift in plan:
    loc = actors[name].get_actor_location()
    pts.append((name, loc))
for i in range(len(pts)):
    for j in range(i+1, len(pts)):
        d = pts[i][1].distance(pts[j][1]) / 100.0
        print("DIST|%s|%s|%.2fm" % (pts[i][0], pts[j][0], d))
pl = ps.get_actor_location()
for name, loc in pts:
    print("DIST_PS|%s|%.2fm" % (name, pl.distance(loc)/100.0))

print("DIRTY_MAPS", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
