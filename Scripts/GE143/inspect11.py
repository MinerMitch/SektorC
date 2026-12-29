import unreal, math
from collections import defaultdict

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
        loc = d.get("impact_point")
        label = actor.get_actor_label() if actor else "?"
        if any(k in label for k in ("Baum", "Gras", "Bush", "Busch")):
            continue
        out.append((label, round(loc.z, 1)))
    return out

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

# stations along river
print("STATION river_s | bed | banks")
for rs in range(-6000, 8001, 1000):
    cx = 27858 + px[0]*rs
    cy = -3227 + px[1]*rs
    # cross section
    samples = []
    for s in range(-1600, 1601, 100):
        x = cx + ax[0]*s
        y = cy + ax[1]*s
        hs = hits_of(x, y)
        samples.append((s, hs[0] if hs else None, hs[1] if len(hs)>1 else None))
    # bed = lowest landscape/path hit near center
    beds = []
    tops = []
    for s, h0, h1 in samples:
        for h in (h0, h1):
            if not h: continue
            if h[0] == "SC_Landscape_Schlossberg" and abs(s) < 500:
                beds.append(h[1])
        if h0 and h0[0] in ("SC_Landscape_Schlossberg", "SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6") and h0[1] > 250:
            tops.append((s, h0[0], h0[1]))
    print("RS", rs, "center", round(cx), round(cy), "bedmin", min(beds) if beds else None, "high", tops[:8], "...", tops[-4:] if len(tops)>8 else "")

# water surface samples near bridge: already ~128
# check bridge underside: trace from below? upward traces
print("=== upward traces under bridge ===")
for s in range(-400, 301, 100):
    x = 27858 + ax[0]*s
    y = -3227 + ax[1]*s
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, y, -200), unreal.Vector(x, y, 800),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if hits:
        for h in hits:
            d = h.to_dict()
            actor = d.get("hit_actor")
            loc = d.get("impact_point")
            label = actor.get_actor_label() if actor else "?"
            out.append((label, round(loc.z,1)))
    print("UP", s, out[:6])
