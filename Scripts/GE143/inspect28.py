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
    return ",".join(out[:3]) if out else "-"

print("positive overlap")
for along in range(180, 480, 20):
    row = []
    for across in (-160, -80, 0, 80, 160):
        x = 27858 + ax[0]*along + px[0]*across
        y = -3227 + ax[1]*along + px[1]*across
        row.append("%d:%s" % (across, hits_of(x, y)))
    print(along, " | ".join(row))

print("negative end")
for along in range(-700, -380, 20):
    row = []
    for across in (-160, -80, 0, 80, 160):
        x = 27858 + ax[0]*along + px[0]*across
        y = -3227 + ax[1]*along + px[1]*across
        row.append("%d:%s" % (across, hits_of(x, y)))
    print(along, " | ".join(row))
