import unreal, math
from collections import defaultdict

src = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
dst = unreal.load_asset("/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143")

def get_chemnitz_verts(sm):
    md = sm.get_static_mesh_description(0)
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
                pos[vid] = md.get_vertex_position(v)
            ids.append(vid)
        for i in range(1, len(ids)):
            union(ids[0], ids[i])
    comps = defaultdict(list)
    for vid in parent:
        comps[find(vid)].append(vid)
    best = min(comps.values(), key=lambda ids: min(math.hypot(pos[i].x - 27858, pos[i].y + 3227) for i in ids))
    return {vid: pos[vid] for vid in best}

src_v = get_chemnitz_verts(src)
dst_v = get_chemnitz_verts(dst)
print(f"CHEMNITZ_VERTS: src={len(src_v)} dst={len(dst_v)}")

# Check near bridge (27600..28800, -4000..-2800)
near = []
for vid, q in src_v.items():
    if 27600 <= q.x <= 28800 and -4000 <= q.y <= -2800:
        dq = dst_v[vid]
        near.append((q.x, q.y, q.z, dq.z, dq.z - q.z))
near.sort()
print(f"NEAR_BRIDGE_COUNT={len(near)}")
for row in near[:30]:
    print(f"  x={row[0]:.1f} y={row[1]:.1f} | srcZ={row[2]:.1f} -> dstZ={row[3]:.1f} (dz={row[4]:.1f})")

# Overall Z range of src_v
zs = [q.z for q in src_v.values()]
print(f"SRC_Z: min={min(zs):.1f} max={max(zs):.1f}")

# Inspect M_FabWater_Refraction_GE141 custom node + normal inputs
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
norm_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
print("=== MP_NORMAL NODE ===")
print("name=", norm_in.get_name(), "class=", norm_in.get_class().get_name())
if isinstance(norm_in, unreal.MaterialExpressionCustom):
    print("code=", repr(norm_in.get_editor_property("code")))
    for inp in norm_in.get_editor_property("inputs"):
        print("  input:", inp.get_editor_property("input_name"))
