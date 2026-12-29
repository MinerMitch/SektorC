import unreal, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
osm = json.load(open("D:/SektorC/Scripts/ge132/osm_projected_ue.json"))

# 1. Inspect material expressions for M_Asphalt_A72_Autobahn_GE113 and M_B95_Asphalt_4Lane_GE116
mel = unreal.MaterialEditingLibrary
for mpath in (
    "/Game/SektorC/PhotoPass2_GE113/Materials/M_Asphalt_A72_Autobahn_GE113",
    "/Game/SektorC/PhotoPass5_GE116/Materials/M_B95_Asphalt_4Lane_GE116",
):
    m = unreal.EditorAssetLibrary.load_asset(mpath)
    print("MAT:", mpath.split("/")[-1], "TwoSided:", m.get_editor_property("two_sided"))
    try:
        n = mel.get_num_material_expressions(m)
        print("  num_expressions:", n)
    except Exception as e:
        print("  expr err:", e)

# Also check UV range on SM_A72_Ext_Road_00_GE126 via GeometryScript
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_A72_Ext_Road_00":
        sm = a.static_mesh_component.static_mesh
        dm = unreal.DynamicMesh()
        r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        if isinstance(r, tuple): dm = r[0]
        print("SM_A72_Ext_Road_00 tris:", dm.get_triangle_count(), "verts:", dm.get_vertex_count())
        # sample 5 vertices & UVs
        for tid in range(min(5, dm.get_triangle_count())):
            ok, uv0, uv1, uv2 = unreal.GeometryScript_MeshQueries.get_triangle_u_vs(dm, 0, tid)
            ok2, p0, p1, p2 = unreal.GeometryScript_MeshQueries.get_triangle_positions(dm, tid)
            d_world = math.hypot(p1.x-p0.x, p1.y-p0.y)
            d_uv = math.hypot(uv1.x-uv0.x, uv1.y-uv0.y)
            print(f"  tri {tid}: d_world={d_world:.1f}cm, d_uv={d_uv:.4f}, uv0=({uv0.x:.2f},{uv0.y:.2f}), uv1=({uv1.x:.2f},{uv1.y:.2f})")
        break

# 2. Sample TERRAIN-ONLY Z along all relevant OSM ways!
# Collect non-terrain actors to ignore so we get pure terrain surface Z!
terrain_names = {
    "SM_Gelaende_Chemnitz_West", "SM_A4_West_Terrain", "SM_A72_Ext_Terrain_00",
    "SM_Gelaende_NordWest", "SM_Gelaende_West", "SM_Gelaende_Nord"
}
ignore_actors = [a for a in eas.get_all_level_actors() if a.get_actor_label() not in terrain_names]
print("Terrain actors kept:", len(eas.get_all_level_actors()) - len(ignore_actors))

def terrain_z(x, y):
    h = unreal.SystemLibrary.line_trace_single(
        w, unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore_actors,
        unreal.DrawDebugTrace.NONE, True
    )
    if h and h.to_tuple()[0]:
        return round(h.to_tuple()[4].z, 1)
    return None

def resample_and_z(pts, step=1500.0):
    out = []
    for i in range(len(pts)-1):
        ax, ay = pts[i]; bx, by = pts[i+1]
        L = math.hypot(bx-ax, by-ay)
        n = max(1, int(math.ceil(L / step)))
        for k in range(n):
            t = k / n
            x, y = ax+(bx-ax)*t, ay+(by-ay)*t
            z = terrain_z(x, y)
            out.append([round(x,1), round(y,1), z])
    x, y = pts[-1]
    out.append([round(x,1), round(y,1), terrain_z(x, y)])
    return out

# Filter OSM ways to our map region: X in [-565000..-160000], Y in [-278000..-40000]
def in_region(w_rec):
    return any(-565000 <= x <= -160000 and -278000 <= y <= -40000 for x, y in w_rec["pts"])

out_data = {"A4": [], "A72": [], "motorway_link": [], "Leipziger": []}
for key in ("A4", "A72", "motorway_link", "Leipziger"):
    for rw in osm[key]:
        if not in_region(rw): continue
        rec = dict(rw)
        rec["pts_z"] = resample_and_z(rw["pts"], 1500.0)
        out_data[key].append(rec)
    print(f"Sampled {key}: {len(out_data[key])} ways")

json.dump(out_data, open("D:/SektorC/Scripts/ge132/osm_terrain_z.json", "w"))
print("SAVED osm_terrain_z.json")
