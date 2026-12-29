import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

def hits_of(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, y, 3000), unreal.Vector(x, y, -1000),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not hits: return out
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        loc = d.get("impact_point")
        label = actor.get_actor_label() if actor else "?"
        if any(k in label for k in ("Baum", "Gras", "Bush", "Busch", "WaterVolume")):
            continue
        out.append((label.replace("SC_Landscape_Schlossberg","LAND").replace("SM_Strassen_Fahrbahn_v6","PATH").replace("SM_Strassen_Buergersteige_v6","WALK").replace("HISM_GTA_Bruecken_","BR_"), round(loc.z, 1)))
    return out

yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
ax = (math.cos(yaw), math.sin(yaw))

for rs in (-12000, -8000, -4500, -2000, 0, 500):
    cx = 27858 + px[0]*rs
    cy = -3227 + px[1]*rs
    print("=== RS", rs, round(cx), round(cy), "===")
    line = []
    for s in range(-1400, 1401, 100):
        x = cx + ax[0]*s
        y = cy + ax[1]*s
        hs = hits_of(x, y)
        line.append("%d:%s" % (s, hs[0][1] if hs else "-"))
    print(" ".join(line))

# bank profile: find where terrain rises from bed
print("=== outlet area group0 ===")
for rs in range(400, 1600, 200):
    cx = 27858 + px[0]*rs
    cy = -3227 + px[1]*rs
    line = []
    for s in range(-1200, 1201, 150):
        x = cx + ax[0]*s
        y = cy + ax[1]*s
        hs = hits_of(x, y)
        line.append("%d:%s" % (s, hs[0][1] if hs else "-"))
    print("RS", rs, " ".join(line))
