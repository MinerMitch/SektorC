import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

def hits_of(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x,y,3000), unreal.Vector(x,y,-500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not hits: return "-"
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        lab = actor.get_actor_label() if actor else "?"
        if any(k in lab for k in ("Baum","Gras","Bush","WaterVolume")): continue
        short = lab.replace("SC_Landscape_Schlossberg","L").replace("SM_Strassen_Fahrbahn_v6","P").replace("HISM_GTA_Bruecken_Fussgaenger","B")
        out.append("%s%.0f" % (short, d["impact_point"].z))
    return ",".join(out[:2]) if out else "-"

acrosses = list(range(-400, 401, 50))
print("along\\across", " ".join("%4d" % c for c in acrosses))
for along in range(-800, 801, 50):
    row = []
    for across in acrosses:
        x = 27858 + ax[0]*along + px[0]*across
        y = -3227 + ax[1]*along + px[1]*across
        row.append("%4s" % hits_of(x, y)[:4])
    print("%5d" % along, " ".join(row))

# camera from above, oblique
def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yawv = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yawv)
src = (27858.0 - px[0]*200.0 + ax[0]*200.0, -3227.0 - px[1]*200.0 + ax[1]*200.0, 1800.0)
dst = (27858.0, -3227.0, 350.0)
ues.set_level_viewport_camera_info(unreal.Vector(*src), look_at_rot(src, dst))
print("cam set")
