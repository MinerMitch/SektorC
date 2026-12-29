import math
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}

ROAD_HINTS = (
    "kreuz", "road", "fahrbahn", "strassen", "a72", "nwo", "chemnitzwest",
    "leipzigsued", "leipziger", "asphalt", "ribbon", "cro_",
)

IGNORE_LABELS = {
    "BP_Auto_Salzstrasse37",
    "BP_SektorC_Offroad_Salzstrasse37",
    "SC_PlayerStart_Salzstrasse37",
}
ignore = [acts[n] for n in IGNORE_LABELS if n in acts]


def key_name(k):
    for attr in ("key_name", "KeyName"):
        try:
            return str(k.get_editor_property(attr))
        except Exception:
            pass
    try:
        return str(k)
    except Exception:
        return "?"


print("---IMC KEY NAMES---")
for path in [
    "/Game/Input/IMC_Default",
    "/Game/Input/IMC_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_Default",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_SteeringWheel",
]:
    imc = unreal.EditorAssetLibrary.load_asset(path)
    names = []
    try:
        dkm = imc.get_editor_property("default_key_mappings")
        mappings = dkm.get_editor_property("mappings") if dkm else []
    except Exception:
        mappings = []
    for m in mappings or []:
        try:
            names.append(key_name(m.get_editor_property("key")))
        except Exception as e:
            names.append("ERR:" + str(e))
    print(path, names)
    print("  HAS_M", any(n == "M" or n.endswith(".M") or n.endswith(":M") for n in names))


def trace(x, y, z_hint):
    start = unreal.Vector(x, y, z_hint + 2500.0)
    end = unreal.Vector(x, y, z_hint - 4000.0)
    res = unreal.SystemLibrary.line_trace_multi(
        w, start, end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore,
        unreal.DrawDebugTrace.NONE, True)
    hits = []
    for h in res or []:
        t = h.to_tuple()
        if not t[0]:
            continue
        actor = t[9]
        lab = actor.get_actor_label() if actor else "?"
        hits.append({
            "label": lab,
            "z": t[4].z,
            "nx": t[6].x, "ny": t[6].y, "nz": t[6].z,
            "x": t[4].x, "y": t[4].y,
        })
    return hits


def is_road_label(lab):
    l = lab.lower()
    return any(h in l for h in ROAD_HINTS)


def clearance_ok(x, y, z, radius=220.0):
    # Box above the road: buildings/lamps/trees/guardrails should not occupy the lane.
    center = unreal.Vector(x, y, z + 90.0)
    box = unreal.Vector(radius, radius, 80.0)
    # overlap via capsule traces around
    blocked = []
    for dx, dy in ((0, 0), (180, 0), (-180, 0), (0, 180), (0, -180), (280, 0), (-280, 0), (0, 280), (0, -280)):
        hits = trace(x + dx, y + dy, z)
        if not hits:
            if dx == 0 and dy == 0:
                return False, "nohit"
            continue
        top = hits[0]
        if abs(top["z"] - z) > 80.0 and not is_road_label(top["label"]):
            blocked.append("%s@%.0f" % (top["label"], top["z"]))
        elif not is_road_label(top["label"]) and abs(dx) <= 180 and abs(dy) <= 180:
            blocked.append(top["label"])
    if blocked:
        return False, ",".join(blocked[:4])
    return True, "ok"


def road_yaw(x, y, z):
    best = None
    for deg in range(0, 180, 10):
        rad = math.radians(deg)
        dx = math.cos(rad) * 600.0
        dy = math.sin(rad) * 600.0
        ok = 0
        for s in (-1.0, 1.0):
            hits = trace(x + dx * s, y + dy * s, z)
            if hits and is_road_label(hits[0]["label"]) and abs(hits[0]["z"] - z) < 60.0 and hits[0]["nz"] > 0.75:
                ok += 1
        if ok == 2:
            # prefer axis with both sides on road; score by lateral drop
            lat = math.radians(deg + 90)
            lx = math.cos(lat) * 350.0
            ly = math.sin(lat) * 350.0
            side_drop = 0
            for s in (-1.0, 1.0):
                hits = trace(x + lx * s, y + ly * s, z)
                if (not hits) or (not is_road_label(hits[0]["label"])) or abs(hits[0]["z"] - z) > 80.0:
                    side_drop += 1
            score = side_drop
            if best is None or score > best[0]:
                best = (score, float(deg))
    if best is None:
        return None
    return best[1]


def sample_region(name, actor_label, xs, ys, z_hint, want_actor=True, max_keep=8):
    print("====", name, actor_label)
    kept = []
    scanned = 0
    for x in xs:
        for y in ys:
            scanned += 1
            hits = trace(x, y, z_hint)
            if not hits:
                continue
            top = hits[0]
            if want_actor and top["label"] != actor_label:
                continue
            if not is_road_label(top["label"]):
                continue
            if top["nz"] < 0.82:
                continue
            ok, why = clearance_ok(x, y, top["z"])
            if not ok:
                continue
            yaw = road_yaw(x, y, top["z"])
            if yaw is None:
                continue
            kept.append((x, y, top["z"], yaw, top["nz"], top["label"]))
    print(" scanned", scanned, "kept", len(kept))
    # spread kept points
    kept.sort(key=lambda p: (p[0], p[1]))
    shown = kept[:: max(1, len(kept)//max_keep)][:max_keep] if kept else []
    for p in shown:
        print("  CAND %.1f %.1f z=%.1f yaw=%.1f nz=%.3f %s" % p)
    return kept


# 1 Autobahnkreuz: coarse grid over Kreuz bounds
kreuz = acts["SC_SM_KreuzChemnitz_OSM_GE132"]
ko, ke = kreuz.get_actor_bounds(False)
kx0, kx1 = ko.x - ke.x + 4000, ko.x + ke.x - 4000
ky0, ky1 = ko.y - ke.y + 4000, ko.y + ke.y - 4000
xs = [kx0 + i * 4000 for i in range(int((kx1-kx0)/4000)+1)]
ys = [ky0 + i * 4000 for i in range(int((ky1-ky0)/4000)+1)]
kreuz_kept = sample_region("KREUZ", "SC_SM_KreuzChemnitz_OSM_GE132", xs, ys, ko.z, True, 12)

# Prefer a straight stretch: neighbors along yaw stay on Kreuz
print("---KREUZ STRAIGHT---")
straight = []
for x, y, z, yaw, nz, lab in kreuz_kept:
    rad = math.radians(yaw)
    good = 0
    for dist in (-2500, -1200, 1200, 2500):
        hits = trace(x + math.cos(rad)*dist, y + math.sin(rad)*dist, z)
        if hits and hits[0]["label"] == lab and abs(hits[0]["z"]-z) < 80 and hits[0]["nz"] > 0.85:
            good += 1
    if good >= 3:
        straight.append((good, x, y, z, yaw, nz))
straight.sort(reverse=True)
for s in straight[:10]:
    print("  STRAIGHT good=%d %.1f %.1f z=%.1f yaw=%.1f nz=%.3f" % s)

# 2 Schlossberg near player start
ps = acts["SC_PlayerStart_Salzstrasse37"].get_actor_location()
xs = [ps.x + i * 400 for i in range(-12, 13)]
ys = [ps.y + i * 400 for i in range(-12, 13)]
sample_region("SCHLOSSBERG", "SM_Strassen_Fahrbahn_v6", xs, ys, ps.z, False, 10)

# 3 NWO: sample a band of the overlay, coarser
nwo = acts["CRO_NWO_Roads_Overlay"]
no, ne = nwo.get_actor_bounds(False)
# NWO city is roughly around origin-west; use a practical window from prior notes
xs = list(range(-80000, 90000, 5000))
ys = list(range(-160000, 20000, 5000))
sample_region("NWO", "CRO_NWO_Roads_Overlay", xs, ys, no.z, True, 12)

# 4 Chemnitz West
cw = acts["CRO_ChemnitzWest_Roads"]
co, ce = cw.get_actor_bounds(False)
xs = list(range(int(co.x-80000), int(co.x+80000), 6000))
ys = list(range(int(co.y-80000), int(co.y+80000), 6000))
sample_region("WEST", "CRO_ChemnitzWest_Roads", xs, ys, co.z, True, 12)

# 5 Chemnitz Sued / A72 south connection
# A) city sued mesh
sued = acts["SM_Chemnitz_Sued_Roads_Actor"]
so, se = sued.get_actor_bounds(False)
xs = list(range(int(so.x-se.x+4000), int(so.x+se.x-4000), 5000))
ys = list(range(int(so.y-se.y+4000), int(so.y+se.y-4000), 5000))
sample_region("SUED_CITY", "SM_Chemnitz_Sued_Roads_Actor", xs, ys, so.z, True, 8)

# B) A72 first south segment
a72 = acts["SM_A72_Ext_Road_00"]
ao, ae = a72.get_actor_bounds(False)
xs = list(range(int(ao.x-ae.x+3000), int(ao.x+ae.x-3000), 5000))
ys = list(range(int(ao.y-ae.y+3000), int(ao.y+ae.y-3000), 5000))
sample_region("A72_00", "SM_A72_Ext_Road_00", xs, ys, ao.z, True, 8)

# 6 Leipzig Sued near Voelkerschlachtdenkmal
denk = acts["LM_Voelkerschlachtdenkmal"].get_actor_location()
print("DENKMAL", denk.x, denk.y, denk.z)
xs = list(range(int(denk.x-25000), int(denk.x+25000), 1500))
ys = list(range(int(denk.y-25000), int(denk.y+25000), 1500))
sample_region("LEIPZIG_DENKMAL", "CRO_LeipzigSued_Roads", xs, ys, 50.0, True, 12)

# also a broader Leipzig south main road if denkmal area is park
xs = list(range(-180000, 40000, 8000))
ys = list(range(-1900000, -1780000, 8000))
sample_region("LEIPZIG_BROAD", "CRO_LeipzigSued_Roads", xs, ys, 50.0, True, 10)
