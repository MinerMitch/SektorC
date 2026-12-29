import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

def hits_of(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x,y,3000), unreal.Vector(x,y,-500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not hits: return out
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        lab = actor.get_actor_label() if actor else "?"
        if any(k in lab for k in ("Baum","Gras","Bush","WaterVolume")): continue
        short = lab.replace("SC_Landscape_Schlossberg","LAND").replace("SM_Strassen_Fahrbahn_v6","PATH").replace("HISM_GTA_Bruecken_Fussgaenger","BR")
        out.append("%s:%.0f" % (short, d["impact_point"].z))
    return out

# grid in bridge local coords
print("along across -> hits")
for along in range(-700, 701, 50):
    row = []
    for across in (-250, -150, 0, 150, 250):
        x = 27858 + ax[0]*along + px[0]*across
        y = -3227 + ax[1]*along + px[1]*across
        hs = hits_of(x, y)
        row.append("%d[%s]" % (across, ",".join(hs[:2]) if hs else "-"))
    print(along, " ".join(row))
