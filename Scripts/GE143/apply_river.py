import unreal, math
from collections import defaultdict

SRC = "/Game/SektorC/Environment/SM_Karte_v5_Wasser"
DST_DIR = "/Game/SektorC/RiverBridgeFix_GE143"
DST = DST_DIR + "/SM_Karte_v5_Wasser_GE143"
DZ = 170.0

if not unreal.EditorAssetLibrary.does_directory_exist(DST_DIR):
    unreal.EditorAssetLibrary.make_directory(DST_DIR)

if unreal.EditorAssetLibrary.does_asset_exist(DST):
    print("DST exists, reusing")
    dst = unreal.load_asset(DST)
else:
    dst = unreal.EditorAssetLibrary.duplicate_asset(SRC, DST)
    print("duplicated", dst)

# component vertex ids of chemnitz
md = dst.get_static_mesh_description(0)
parent = {}
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra

pos = {}
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in md.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            q = md.get_vertex_position(v)
            pos[vid] = q
        ids.append(vid)
    for i in range(1, len(ids)):
        union(ids[0], ids[i])

comps = defaultdict(list)
for vid in parent:
    comps[find(vid)].append(vid)
best = None
for root, ids in comps.items():
    d = min(math.hypot(pos[i].x - 27858, pos[i].y + 3227) for i in ids)
    if best is None or d < best[0]:
        best = (d, ids)
ids = best[1]
print("component", len(ids), "dist", round(best[0],1))

# record slot0 z before
g0 = []
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in md.get_polygon_vertices(p):
        g0.append(round(md.get_vertex_position(v).z, 3))
print("slot0 count", len(g0), "zmin", min(g0), "zmax", max(g0))

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ignore = []
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("HISM_GTA_Bruecken") or "WaterVolume" in lab or lab == "SM_Karte_v5_Wasser":
        ignore.append(a)

def ground_z(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, y, 3000), unreal.Vector(x, y, -800),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    if not hits:
        return None
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        lab = actor.get_actor_label() if actor else ""
        if any(k in lab for k in ("Baum", "Gras", "Bush", "Busch")):
            continue
        if lab in ("SC_Landscape_Schlossberg", "SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6"):
            return d["impact_point"].z
    return None

changed = 0
clamped = 0
raised_vals = []
for vid in ids:
    q = pos[vid]
    z = q.z
    proposed = z + DZ
    gz = ground_z(q.x, q.y)
    # If local ground is a bank/path above the river bed and the raised vertex would pierce it, clamp.
    if gz is not None and gz > 180 and proposed > gz - 4.0:
        new_z = max(z, gz - 4.0)
        if new_z < proposed - 0.1:
            clamped += 1
        proposed = new_z
    if abs(proposed - z) > 0.01:
        md.set_vertex_position(unreal.VertexID(vid), unreal.Vector(q.x, q.y, proposed))
        changed += 1
    raised_vals.append(proposed - z)

dst.build_from_static_mesh_descriptions([md])
unreal.EditorAssetLibrary.save_asset(DST, only_if_is_dirty=False)
print("changed", changed, "clamped", clamped, "dz min/max", round(min(raised_vals),1), round(max(raised_vals),1))

# verify slot0 unchanged and slot1
md2 = dst.get_static_mesh_description(0)
g0b = []
for p in md2.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in md2.get_polygon_vertices(p):
        g0b.append(round(md2.get_vertex_position(v).z, 3))
print("slot0 after", len(g0b), "same", g0 == g0b)

# assign mesh to actor
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_Karte_v5_Wasser":
        c = a.static_mesh_component
        c.set_static_mesh(dst)
        # restore materials and collision
        lake = unreal.load_asset("/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich")
        river = unreal.load_asset("/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz")
        c.set_material(0, lake)
        c.set_material(1, river)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        print("assigned", c.static_mesh.get_path_name())
        print("mats", [c.get_material(i).get_path_name() for i in range(c.get_num_materials())])
        print("collision", c.get_collision_enabled())
        print("loc", a.get_actor_location())

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("saved level")
