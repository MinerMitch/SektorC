import unreal

sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
md = sm.get_static_mesh_description(0)
polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
pos_z = 0; neg_z = 0; z_vals = []
for p in polys:
    pts = [md.get_vertex_position(v) for v in md.get_polygon_vertices(p)]
    if any(27700 <= q.x <= 28400 and -3800 <= q.y <= -2800 for q in pts):
        z_vals.extend([q.z for q in pts])
        cz = (pts[1].x - pts[0].x)*(pts[2].y - pts[0].y) - (pts[1].y - pts[0].y)*(pts[2].x - pts[0].x)
        if cz >= 0: pos_z += 1
        else: neg_z += 1
print(f"BRIDGE_POLYS: pos_winding={pos_z}, neg_winding={neg_z}, z_range={min(z_vals):.2f}..{max(z_vals):.2f}")

# Check actor SM_Karte_v5_Wasser mesh & materials
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        smc = a.static_mesh_component
        print("ACTOR_MESH:", smc.static_mesh.get_path_name() if smc.static_mesh else None)
        for i in range(smc.get_num_materials()):
            mat = smc.get_material(i)
            print(f"  MAT[{i}]:", mat.get_path_name() if mat else None)

# Check M_FabWater_Refraction_GE141 MP_NORMAL connection & custom node inputs
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
n_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
r_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_REFRACTION)
print("MP_NORMAL_NODE:", n_in.get_name() if n_in else None, type(n_in).__name__ if n_in else None)
print("MP_REFRACTION_NODE:", r_in.get_name() if r_in else None, type(r_in).__name__ if r_in else None)
if n_in:
    for inp in mel.get_inputs_for_material_expression(m, n_in):
        print("  NORM_INPUT:", inp.get_name() if inp else None, type(inp).__name__ if inp else None)
