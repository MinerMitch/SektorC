import math
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
ignore = [acts[n] for n in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37", "SC_PlayerStart_Salzstrasse37") if n in acts]

ROAD_HINTS = ("kreuz", "road", "fahrbahn", "strassen", "a72", "nwo", "chemnitzwest", "leipzigsued", "leipziger", "asphalt", "ribbon", "cro_", "sued")


def is_road(lab):
    l = lab.lower()
    return any(h in l for h in ROAD_HINTS)


def trace(x, y, z_hint):
    res = unreal.SystemLibrary.line_trace_multi(
        w,
        unreal.Vector(x, y, z_hint + 3000.0),
        unreal.Vector(x, y, z_hint - 5000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, ignore, unreal.DrawDebugTrace.NONE, True)
    hits = []
    for h in res or []:
        t = h.to_tuple()
        if not t[0]:
            continue
        actor = t[9]
        hits.append({
            "label": actor.get_actor_label() if actor else "?",
            "z": float(t[4].z),
            "nz": float(t[6].z),
        })
    return hits


def top_road(x, y, z_hint, want=None):
    hits = trace(x, y, z_hint)
    if not hits:
        return None, hits
    top = hits[0]
    if want and top["label"] != want:
        return None, hits
    if not is_road(top["label"]):
        return None, hits
    if top["nz"] < 0.80:
        return None, hits
    return top, hits


def longest_yaw(x, y, z, want):
    best = (-1.0, 0.0)
    for deg in range(0, 180, 5):
        rad = math.radians(deg)
        length = 0.0
        for sign in (-1.0, 1.0):
            run = 0.0
            for dist in range(250, 4500, 250):
                hit, _ = top_road(x + math.cos(rad) * dist * sign, y + math.sin(rad) * dist * sign, z, want)
                if not hit or abs(hit["z"] - z) > 90.0:
                    break
                run = float(dist)
            length += run
        if length > best[0]:
            best = (length, float(deg))
    return best[1], best[0]


def lane_width(x, y, z, yaw, want):
    rad = math.radians(yaw + 90.0)
    left = right = 0.0
    for sign, setter in ((-1.0, "L"), (1.0, "R")):
        run = 0.0
        for dist in range(50, 900, 50):
            hit, _ = top_road(x + math.cos(rad) * dist * sign, y + math.sin(rad) * dist * sign, z, want)
            if not hit or abs(hit["z"] - z) > 50.0:
                break
            run = float(dist)
        if setter == "L":
            left = run
        else:
            right = run
    return left, right


def obstacle_scan(x, y, z):
    blockers = []
    for dx in range(-250, 251, 125):
        for dy in range(-250, 251, 125):
            hits = trace(x + dx, y + dy, z)
            if not hits:
                continue
            top = hits[0]
            if (not is_road(top["label"])) and top["z"] > z + 25.0:
                blockers.append("%s dz=%.0f" % (top["label"], top["z"] - z))
            elif is_road(top["label"]) and top["z"] > z + 120.0:
                blockers.append("OVERPASS %s dz=%.0f" % (top["label"], top["z"] - z))
    # vertical clearance: anything between road+30 and road+280
    res = unreal.SystemLibrary.line_trace_multi(
        w,
        unreal.Vector(x, y, z + 30.0),
        unreal.Vector(x, y, z + 320.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, ignore, unreal.DrawDebugTrace.NONE, True)
    for h in res or []:
        t = h.to_tuple()
        if t[0]:
            actor = t[9]
            lab = actor.get_actor_label() if actor else "?"
            blockers.append("ABOVE " + lab)
    return blockers


def evaluate(tag, x, y, z_hint, want):
    hit, hits = top_road(x, y, z_hint, want)
    print("EVAL", tag, "xy", round(x,1), round(y,1))
    if not hit:
        labs = [(h["label"], round(h["z"],1), round(h["nz"],3)) for h in hits[:4]]
        print("  REJECT top", labs)
        return None
    yaw, length = longest_yaw(x, y, hit["z"], want)
    left, right = lane_width(x, y, hit["z"], yaw, want)
    blockers = obstacle_scan(x, y, hit["z"])
    print("  HIT %s z=%.2f nz=%.3f yaw=%.1f run=%.0f widthL=%.0f widthR=%.0f blockers=%s" % (
        hit["label"], hit["z"], hit["nz"], yaw, length, left, right, blockers[:6] if blockers else "none"))
    return {
        "x": x, "y": y, "z": hit["z"], "yaw": yaw, "run": length,
        "left": left, "right": right, "blockers": blockers, "label": hit["label"], "nz": hit["nz"],
    }


def search(tag, want, x0, x1, y0, y1, step, z_hint, min_run=2500.0, min_width=250.0):
    print("==== SEARCH", tag, want)
    best = []
    x = x0
    while x <= x1:
        y = y0
        while y <= y1:
            hit, _ = top_road(x, y, z_hint, want)
            if hit:
                yaw, length = longest_yaw(x, y, hit["z"], want)
                left, right = lane_width(x, y, hit["z"], yaw, want)
                if length >= min_run and (left + right) >= min_width and min(left, right) >= 80.0:
                    blockers = obstacle_scan(x, y, hit["z"])
                    if not blockers:
                        best.append((length + left + right, x, y, hit["z"], yaw, left, right, hit["nz"]))
            y += step
        x += step
    best.sort(reverse=True)
    print("  kept", len(best))
    for row in best[:8]:
        print("  BEST score=%.0f %.1f %.1f z=%.2f yaw=%.1f L=%.0f R=%.0f nz=%.3f" % row)
    return best


# Diagnose Chemnitz West top hits at a few known points
print("==== WEST DIAG")
for x, y in ((-378358, -105909), (-314358, -155909), (-428358, -119909), (-250000, -80000), (-200000, -40000), (-300000, -50000)):
    hits = trace(x, y, 3500)
    print(" ", x, y, [(h["label"], round(h["z"],1), round(h["nz"],3)) for h in hits[:5]])

# Fine local searches
search("KREUZ", "SC_SM_KreuzChemnitz_OSM_GE132", -530000, -450000, -120000, -70000, 2000, 2500, 3000, 300)
search("SCHLOSS", "SM_Strassen_Fahrbahn_v6", -23000, -10000, -14000, -2000, 500, 2000, 1800, 220)
search("NWO", "CRO_NWO_Roads_Overlay", -20000, 80000, -90000, -20000, 2500, 3000, 2500, 250)
search("WEST", "CRO_ChemnitzWest_Roads", -450000, -220000, -200000, 20000, 4000, 3500, 2500, 250)
search("SUED", "SM_Chemnitz_Sued_Roads_Actor", 50000, 150000, 80000, 250000, 3000, 1500, 2500, 250)
search("LEIPZIG", "CRO_LeipzigSued_Roads", 20000, 90000, -1860000, -1810000, 1500, 40, 2500, 250)

# Explicit nearby checks
print("==== EXPLICIT")
evaluate("PS_NEAR", -16559.3, -7214.9, 2045, None)
evaluate("SALZ_LANE_NE", -21458.6, -2258.6, 2216, None)
evaluate("SALZ_LANE_SW", -12233.6, -10889.1, 1739, None)
evaluate("KREUZ_CAND", -494933.8, -107771.4, 2457, "SC_SM_KreuzChemnitz_OSM_GE132")
evaluate("NWO_CAND", 25000.0, -130000.0, 529, "CRO_NWO_Roads_Overlay")
evaluate("WEST_CAND", -314358.0, -155909.0, 3021, "CRO_ChemnitzWest_Roads")
evaluate("SUED_CAND", 96000.0, 185674.0, 1635, "SM_Chemnitz_Sued_Roads_Actor")
evaluate("LEIP_CAND", 74816.0, -1820442.0, 17, "CRO_LeipzigSued_Roads")
evaluate("LEIP_OUT", 29816.0, -1850442.0, 17, "CRO_LeipzigSued_Roads")
