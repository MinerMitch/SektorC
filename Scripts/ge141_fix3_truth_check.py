import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

for a in eas.get_all_level_actors():
    if 'Wasser' in a.get_actor_label():
        c = a.static_mesh_component
        sm = c.static_mesh
        print(f"ACTOR={a.get_actor_label()} | SM={sm.get_path_name() if sm else None} | NUM_LODS={sm.get_num_lods() if sm else 0}")
        for i in range(c.get_num_materials()):
            mat = c.get_material(i)
            print(f"  SLOT[{i}]={mat.get_path_name() if mat else None} | parent={mat.get_editor_property('parent').get_path_name() if mat and hasattr(mat, 'get_editor_property') else None}")

# Check ALL properties of M_FabWater_Refraction_GE141
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
for prop in [
    unreal.MaterialProperty.MP_BASE_COLOR,
    unreal.MaterialProperty.MP_ROUGHNESS,
    unreal.MaterialProperty.MP_OPACITY,
    unreal.MaterialProperty.MP_NORMAL,
    unreal.MaterialProperty.MP_REFRACTION,
    unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET,
]:
    n = mel.get_material_property_input_node(m, prop)
    print(f"  PROP {prop}: {n.get_name() if n else None} ({n.get_class().get_name() if n else None})")

# Check if SM_Karte_v5_Wasser_GE143 has ANY vertices near (28200..28600, -3600..-3100) and print their EXACT X,Y,Z!
sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
md = sm.get_static_mesh_description(0)
pts = []
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for v in md.get_polygon_vertices(p):
        q = md.get_vertex_position(v)
        if 28000 <= q.x <= 28600 and -3700 <= q.y <= -2900:
            pts.append((round(q.x,1), round(q.y,1), round(q.z,1)))
pts = sorted(set(pts))
print(f"BRIDGE_EAST_RIVER_VERTS={len(pts)}")
for pt in pts[:25]:
    print(" ", pt)
