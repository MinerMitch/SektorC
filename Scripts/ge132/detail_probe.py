import unreal, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
actors = eas.get_all_level_actors()

def trace_top(x, y):
    h = unreal.SystemLibrary.line_trace_single(
        w, unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, [],
        unreal.DrawDebugTrace.NONE, True
    )
    if not h: return None
    t = h.to_tuple()
    if not t[0]: return None
    return (round(t[4].z, 1), t[9].get_actor_label() if t[9] else "?")

print("=== Z PROBES AT KEY JUNCTIONS ===")
probes = [
    ("Kreuz center",         -504719, -104756),
    ("Kreuz A4 West -550k",  -550000,  -97000),
    ("Kreuz A4 East -455k",  -455000, -113000),
    ("Kreuz A72 South",      -490000,  -50000),
    ("Kreuz A72 Ext N end",  -502000, -148500),
    ("Kreuz A72 OSM NW",     -545000, -135000),
    ("AS Mitte center",      -319791, -189521),
    ("AS Mitte A4 SW",       -350000, -162000),
    ("AS Mitte A4 NE",       -285000, -220000),
    ("AS Mitte LP SE",       -295000, -175000),
    ("AS Mitte LP NW",       -345000, -202000),
    ("Leipziger x=-205k",    -205000, -107000),
    ("Leipziger x=-150k",    -150000,  -72000),
    ("Leipziger x=-100k",    -100000,  -45000),
]
for name, x, y in probes:
    print(f"  {name:24s} ({x:8.0f},{y:8.0f}): {trace_top(x, y)}")

# Check all actors in Kreuz box [-555000..-455000, -155000..-60000]
print("=== NON-TERRAIN ACTORS NEAR KREUZ ===")
for a in actors:
    loc = a.get_actor_location()
    org, ext = a.get_actor_bounds(False)
    if -555000 <= org.x <= -455000 and -155000 <= org.y <= -60000:
        if ext.x < 80000 and ext.y < 80000:
            print(f"  {a.get_actor_label():48s} | {a.get_class().get_name():24s} | loc=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f}) ext=({ext.x:.0f},{ext.y:.0f},{ext.z:.0f})")

# Check GE116 / GE117 actors (especially props/lights/signs on the fake Borna/B95 shortcut)
print("=== ALL GE116 / GE117 ACTORS ===")
g116 = [a for a in actors if a.get_actor_label().startswith(("GE116_", "GE117_"))]
print(f"Count: {len(g116)}")
by_pref = {}
for a in g116:
    p = "_".join(a.get_actor_label().split("_")[:3])
    by_pref[p] = by_pref.get(p, 0) + 1
for k, v in sorted(by_pref.items()):
    print(f"  {k:36s}: {v}")

# Check all actors with M_Asphalt_A72_Autobahn_GE113 or A4 in name
print("=== ALL ACTORS USING A72/A4 MATERIALS OR NAMED A4 ===")
for a in actors:
    if not isinstance(a, unreal.StaticMeshActor): continue
    smc = a.static_mesh_component
    mats = [smc.get_material(i).get_name() if smc.get_material(i) else "None" for i in range(smc.get_num_materials())]
    if "a4" in a.get_actor_label().lower() or "M_Asphalt_A72_Autobahn_GE113" in mats:
        print(f"  {a.get_actor_label():45s} | H={int(a.is_hidden_ed())} | mats={mats}")
