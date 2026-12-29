import math
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
ignore = [acts[n] for n in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37", "SC_PlayerStart_Salzstrasse37") if n in acts]

ROAD_HINTS = ("kreuz", "road", "fahrbahn", "strassen", "a72", "nwo", "chemnitzwest", "leipzigsued", "leipziger", "asphalt", "ribbon", "cro_", "sued", "corridor", "salzstrasse")


def is_road(lab):
    l = lab.lower()
    return any(h in l for h in ROAD_HINTS)


def trace(x, y, z_hint):
    res = unreal.SystemLibrary.line_trace_multi(
        w, unreal.Vector(x, y, z_hint + 3000.0), unreal.Vector(x, y, z_hint - 5000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    hits = []
    for h in res or []:
        t = h.to_tuple()
        if not t[0]:
            continue
        actor = t[9]
        hits.append((actor.get_actor_label() if actor else "?", float(t[4].z), float(t[6].z)))
    return hits


def top(x, y, z_hint):
    hits = trace(x, y, z_hint)
    return hits[0] if hits else None


def yaw_run(x, y, z, want):
    best = (0.0, 0.0)
    for deg in range(0, 180, 5):
        rad = math.radians(deg)
        total = 0.0
        for sign in (-1.0, 1.0):
            run = 0.0
            for dist in range(200, 5000, 200):
                h = top(x + math.cos(rad)*dist*sign, y + math.sin(rad)*dist*sign, z)
                if (not h) or h[0] != want or abs(h[1]-z) > 80 or h[2] < 0.8:
                    break
                run = float(dist)
            total += run
        if total > best[1]:
            best = (float(deg), total)
    return best


def width(x, y, z, yaw, want):
    rad = math.radians(yaw + 90.0)
    out = []
    for sign in (-1.0, 1.0):
        run = 0.0
        for dist in range(40, 1600, 40):
            h = top(x + math.cos(rad)*dist*sign, y + math.sin(rad)*dist*sign, z)
            if (not h) or (not is_road(h[0])) or abs(h[1]-z) > 45:
                break
            run = float(dist)
        out.append(run)
    return out[0], out[1]


def profile(x, y, z, yaw, want):
    rad = math.radians(yaw)
    zs = []
    for dist in range(-3000, 3001, 500):
        h = top(x + math.cos(rad)*dist, y + math.sin(rad)*dist, z)
        zs.append(None if not h else (h[0], round(h[1],1)))
    return zs


def blockers(x, y, z):
    bad = []
    for dx in range(-300, 301, 100):
        for dy in range(-300, 301, 100):
            h = top(x+dx, y+dy, z)
            if h and (not is_road(h[0])) and h[1] > z + 20:
                bad.append("%s@%.0f,%.0f" % (h[0], dx, dy))
    return bad[:8]


def report(tag, x, y, z_hint, want=None):
    h = top(x, y, z_hint)
    print("REPORT", tag, round(x,1), round(y,1), "top", h)
    if not h:
        return
    use = want or h[0]
    yaw, run = yaw_run(x, y, h[1], use if h[0]==use else h[0])
    wl, wr = width(x, y, h[1], yaw, h[0])
    print("  yaw=%.1f run=%.0f width=%.0f/%.0f blockers=%s" % (yaw, run, wl, wr, blockers(x,y,h[1]) or "none"))
    print("  profile", profile(x, y, h[1], yaw, h[0]))


# Schlossberg: nearest drivable surface to player start
print("==== SCHLOSS NEAREST")
psx, psy, psz = -16559.3, -7214.9, 2044.8
cands = []
for ix in range(-20, 21):
    for iy in range(-20, 21):
        x = psx + ix * 250.0
        y = psy + iy * 250.0
        h = top(x, y, psz)
        if not h or not is_road(h[0]) or h[2] < 0.85:
            continue
        dist = math.hypot(x-psx, y-psy)
        cands.append((dist, x, y, h[0], h[1], h[2]))
cands.sort()
print(" nearest road hits", len(cands))
for row in cands[:15]:
    print("  d=%.0f %.1f %.1f %s z=%.1f nz=%.3f" % row)

# traffic lane spline points if available
print("==== SALZ LANES")
for lab in ("GE127_Lane_Salzstrasse_NE", "GE127_Lane_Salzstrasse_SW"):
    a = acts.get(lab)
    if not a:
        print(" missing", lab)
        continue
    print(" lane", lab, a.get_actor_location(), a.get_actor_rotation())
    try:
        spline = a.get_component_by_class(unreal.SplineComponent)
    except Exception:
        spline = None
    if not spline:
        # try all components
        for c in a.get_components_by_class(unreal.SplineComponent):
            spline = c
            break
    if spline:
        n = spline.get_number_of_spline_points()
        print("  points", n, "len", spline.get_spline_length())
        for i in range(n):
            p = spline.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
            print("   ", i, round(p.x,1), round(p.y,1), round(p.z,1))

# Final candidate reports
report("KREUZ_A", -480000.0, -108000.0, 2423.5, "SC_SM_KreuzChemnitz_OSM_GE132")
report("KREUZ_B", -494933.8, -107771.4, 2457.0, "SC_SM_KreuzChemnitz_OSM_GE132")
report("KREUZ_C", -478000.0, -108000.0, 2420.8, "SC_SM_KreuzChemnitz_OSM_GE132")
report("NWO_A", 77500.0, -22500.0, 431.6, "CRO_NWO_Roads_Overlay")
report("NWO_B", 25000.0, -130000.0, 528.7, "CRO_NWO_Roads_Overlay")
report("NWO_C", 67500.0, -35000.0, 206.8, "CRO_NWO_Roads_Overlay")
report("WEST_A", -314000.0, -156000.0, 2995.7, "CRO_ChemnitzWest_Roads")
report("WEST_B", -322000.0, -160000.0, 2868.7, "CRO_ChemnitzWest_Roads")
report("SUED_A", 149000.0, 155000.0, 1677.5, "SM_Chemnitz_Sued_Roads_Actor")
report("SUED_B", 96000.0, 185674.0, 1635.1, "SM_Chemnitz_Sued_Roads_Actor")
report("SUED_C", 120000.0, 155000.0, 1600.0, "SM_Chemnitz_Sued_Roads_Actor")
report("LEIP_A", 74000.0, -1822500.0, 16.9, "CRO_LeipzigSued_Roads")
report("LEIP_B", 80000.0, -1818000.0, 16.9, "CRO_LeipzigSued_Roads")
report("LEIP_C", 90000.0, -1828000.0, 20.0, "CRO_LeipzigSued_Roads")
report("PS", -16559.3, -7214.9, 2044.8)
report("CORRIDOR_NEAR", -16559.3, -7214.9, 1948.8)
