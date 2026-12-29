import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

def hits_of(x, y, z0=3000, z1=-1000):
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, y, z0), unreal.Vector(x, y, z1),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not hits:
        return out
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        loc = d.get("location") or d.get("impact_point")
        comp = d.get("hit_component")
        label = actor.get_actor_label() if actor else "?"
        out.append((label, round(loc.z, 1) if loc else None))
    return out

# probe dict keys once
hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(27858, -3227, 3000), unreal.Vector(27858, -3227, -1000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
print("KEYS", list(hits[0].to_dict().keys()) if hits else None)

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

print("=== bridge axis all hits, ignore trees by listing ===")
for s in range(-900, 901, 50):
    x = 27858 + ax[0]*s
    y = -3227 + ax[1]*s
    hs = hits_of(x, y)
    hs = [h for h in hs if "Baum" not in h[0] and "Gras" not in h[0] and "Bush" not in h[0]]
    print("A", s, round(x), round(y), hs)

print("=== offset +250 along river (downstream side of bridge) ===")
for s in range(-900, 901, 100):
    x = 27858 + ax[0]*s + px[0]*250
    y = -3227 + ax[1]*s + px[1]*250
    hs = [h for h in hits_of(x, y) if "Baum" not in h[0] and "Gras" not in h[0]]
    print("D", s, round(x), round(y), hs)

print("=== offset -250 along river ===")
for s in range(-900, 901, 100):
    x = 27858 + ax[0]*s - px[0]*250
    y = -3227 + ax[1]*s - px[1]*250
    hs = [h for h in hits_of(x, y) if "Baum" not in h[0] and "Gras" not in h[0]]
    print("U", s, round(x), round(y), hs)
