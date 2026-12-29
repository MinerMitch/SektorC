import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print("ENDED_PIE")

# 1. Check all water actors currently in L_Schlossberg
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print("=== WATER ACTORS IN LEVEL ===")
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if any(k in lbl.lower() for k in ['wasser', 'water']):
        if any(skip in lbl.lower() for skip in ['schild', 'gelaender', 'infotafel', 'building', 'sidewalk', 'cam_', 'lamp', 'volume']):
            continue
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc and smc.static_mesh:
            mats = [smc.get_material(i).get_path_name() if smc.get_material(i) else None for i in range(smc.get_num_materials())]
            print(f"  ACTOR: {lbl} | mesh={smc.static_mesh.get_path_name()} | col={smc.get_collision_enabled()} | mats={mats}")

# 2. Inspect M_FabWater_Refraction_GE141
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
print("=== MASTER M_FabWater_Refraction_GE141 ===")
print("  blend_mode:", m.get_editor_property('blend_mode'))
print("  two_sided:", m.get_editor_property('two_sided'))
print("  translucency_lighting_mode:", m.get_editor_property('translucency_lighting_mode'))
print("  refraction_method:", m.get_editor_property('refraction_method'))
print("  refraction_depth_bias:", m.get_editor_property('refraction_depth_bias'))
for mp_name in ['MP_BASE_COLOR', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_REFRACTION']:
    mp = getattr(unreal.MaterialProperty, mp_name)
    node = mel.get_material_property_input_node(m, mp)
    out = mel.get_material_property_input_node_output_name(m, mp)
    print(f"  PIN {mp_name}: {node.get_class().get_name() if node else None} ({node.get_name() if node else None}) out={out!r}")

# 3. Inspect both Material Instances
for mi_path in ['/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich', '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz']:
    mi = unreal.load_asset(mi_path)
    par = mi.get_editor_property('parent')
    print(f"=== MI {mi_path} (parent={par.get_path_name() if par else None}) ===")
    sc = [(str(sp.get_editor_property('parameter_info').get_editor_property('name')), round(sp.get_editor_property('parameter_value'), 4)) for sp in mi.get_editor_property('scalar_parameter_values')]
    vc = [(str(vp.get_editor_property('parameter_info').get_editor_property('name')), [round(vp.get_editor_property('parameter_value').r,3), round(vp.get_editor_property('parameter_value').g,3), round(vp.get_editor_property('parameter_value').b,3)]) for vp in mi.get_editor_property('vector_parameter_values')]
    print("  SCALARS:", sc)
    print("  VECTORS:", vc)
