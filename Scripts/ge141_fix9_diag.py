import unreal

mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
print("USE_MAT_ATTR:", m.get_editor_property('use_material_attributes'))
print("TANGENT_SPACE_NORMAL:", m.get_editor_property('tangent_space_normal'))
print("SHADING_MODEL:", m.get_editor_property('shading_model'))
print("BLEND_MODE:", m.get_editor_property('blend_mode'))
print("TLM:", m.get_editor_property('translucency_lighting_mode'))

for prop_name in ['MP_BASE_COLOR', 'MP_METALLIC', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_REFRACTION', 'MP_MATERIAL_ATTRIBUTES']:
    prop = getattr(unreal.MaterialProperty, prop_name, None)
    if prop is not None:
        node = mel.get_material_property_input_node(m, prop)
        print(f"  {prop_name}: {node.get_name() if node else 'NONE'} ({type(node).__name__ if node else '-'})")

# Check T_MediumWaves_N
tex = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')
print("TEX_MED:", tex.get_name(), "comp=", tex.get_editor_property('compression_settings'), "size=", tex.blueprint_get_size_x(), "x", tex.blueprint_get_size_y())

# Check SM_Karte_v5_Wasser_GE143 polygons around (28000, -3300): how many overlap, and what are their normals/tangents?
sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
md = sm.get_static_mesh_description(0)
polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
near = []
for p in polys:
    pts = [md.get_vertex_position(v) for v in md.get_polygon_vertices(p)]
    if any(27800 <= q.x <= 28300 and -3600 <= q.y <= -3000 for q in pts):
        zs = [round(q.z, 1) for q in pts]
        near.append((len(pts), min(zs), max(zs), [(round(q.x), round(q.y)) for q in pts]))
print(f"NEAR_BRIDGE_POLYS: {len(near)}")
for row in near[:12]:
    print(" ", row)
