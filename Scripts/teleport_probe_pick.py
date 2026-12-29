import math
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
ignore = [acts[n] for n in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37", "SC_PlayerStart_Salzstrasse37") if n in acts]


def trace(x, y, z_hint):
    res = unreal.SystemLibrary.line_trace_multi(
        w, unreal.Vector(x, y, z_hint + 2500.0), unreal.Vector(x, y, z_hint - 4000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    hits = []
    for h in res or []:
        t = h.to_tuple()
        if t[0]:
            actor = t[9]
            hits.append((actor.get_actor_label() if actor else "?", round(float(t[4].z), 2), round(float(t[6].z), 3)))
    return hits


def check(tag, x, y, z, yaw):
    print("CHECK", tag, round(x,1), round(y,1), "expectZ", z, "yaw", yaw)
    print("  center", trace(x, y, z)[:4])
    rad = math.radians(yaw)
    lat = math.radians(yaw + 90.0)
    for dist in (-800, -400, 400, 800):
        print("  along", dist, trace(x + math.cos(rad)*dist, y + math.sin(rad)*dist, z)[:2])
    for dist in (-350, 350, -700, 700):
        print("  side", dist, trace(x + math.cos(lat)*dist, y + math.sin(lat)*dist, z)[:2])
    # car offset 380cm to the right
    cx = x + math.cos(lat) * 380.0
    cy = y + math.sin(lat) * 380.0
    print("  car+380", round(cx,1), round(cy,1), trace(cx, cy, z)[:3])
    cx = x - math.cos(lat) * 380.0
    cy = y - math.sin(lat) * 380.0
    print("  car-380", round(cx,1), round(cy,1), trace(cx, cy, z)[:3])


# Salzstrasse lane points nearest player start
pts = [
    ("SW16", -16034.7, -7282.5, 1918.8),
    ("SW17", -16279.9, -7156.4, 1930.6),
    ("SW18", -16521.3, -6978.8, 1942.0),
    ("SW19", -16748.7, -6811.6, 1953.5),
    ("NE23", -16139.6, -6861.0, 1930.6),
    ("NE24", -15856.1, -6985.5, 1918.8),
    ("NE25", -15595.4, -7168.5, 1906.5),
    ("MID", -16400.0, -7068.0, 1936.0),
]
for tag, x, y, z in pts:
    # yaw from neighboring SW direction approx 148 / -32; compute from local
    check(tag, x, y, z, 148.0)

print("==== LEIPZIG NEAR DENKMAL OUTSIDE")
# monument bounds x 46755..67896, y -1841090..-1819961
for x, y in (
    (70000, -1828000),
    (71000, -1826000),
    (72000, -1824000),
    (74000, -1822500),
    (69000, -1825000),
    (45000, -1824000),
    (43000, -1827000),
    (70000, -1819000),
    (62000, -1818500),
    (50000, -1818500),
):
    hits = trace(x, y, 40)
    print(" ", x, y, hits[:3])

print("==== SUED WIDTH EDGE")
for x, y in ((149000, 155000), (120000, 140000), (100000, 160000), (80000, 180000)):
    print(" ", x, y, trace(x, y, 1600)[:3])
