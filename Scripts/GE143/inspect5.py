import unreal, math
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
md = sm.get_static_mesh_description(0)
print("methods", [m for m in dir(md) if not m.startswith("_")])
print("GS", hasattr(unreal, "GeometryScript_AssetUtils"), hasattr(unreal, "GeometryScriptLibrary_StaticMeshFunctions"))
print([n for n in dir(unreal) if "GeometryScript" in n and ("Asset" in n or "StaticMesh" in n or "Mesh" == n[-4:])][:40])

# polygon groups
for gi in range(md.get_polygon_group_count()):
    pg = unreal.PolygonGroupID(gi)
    print("PG", gi, "polys", md.get_num_polygon_group_polygons(pg) if hasattr(md, "get_num_polygon_group_polygons") else "?")

# slot names
try:
    print("slots", [(s.material_slot_name, s.imported_material_slot_name) for s in sm.get_editor_property("static_materials")])
except Exception as e:
    print("slot err", e)

# section info
try:
    nsec = sm.get_num_sections(0)
    print("nsec", nsec)
except Exception as e:
    print("nsec err", e)
