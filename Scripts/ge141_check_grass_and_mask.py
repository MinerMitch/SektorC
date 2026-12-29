import unreal

m = unreal.load_asset('/Game/SektorC/Materials/GTA_Grass/M_GTA_Landscape_Grass')
mel = unreal.MaterialEditingLibrary
print("M_GTA_Landscape_Grass num_expressions:", mel.get_num_material_expressions(m))

# Check connected expressions for BaseColor, Roughness, Normal
for prop_name in ['MP_BASE_COLOR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_SPECULAR']:
    prop = getattr(unreal.MaterialProperty, prop_name)
    node = mel.get_material_property_input_node(m, prop)
    out = mel.get_material_property_input_node_output_name(m, prop)
    print(f"  PROP {prop_name}: node={node.get_class().get_name() if node else None} ({node.get_name() if node else None}) out={out!r}")

# Check LM_Wasser texture size & format
tex = unreal.load_asset('/Game/SektorC/Landscape/Masks/LM_Wasser')
if tex:
    print(f"LM_Wasser: {tex.blueprint_get_size_x()}x{tex.blueprint_get_size_y()} fmt={tex.compression_settings}")

# Check Landscape components & layer infos assigned on SC_Landscape_Schlossberg
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SC_Landscape_Schlossberg':
        loc = a.get_actor_location()
        scale = a.get_actor_scale3d()
        print(f"SC_Landscape_Schlossberg loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) scale=({scale.x:.1f},{scale.y:.1f},{scale.z:.1f})")
        comps = a.get_components_by_class(unreal.LandscapeComponent)
        print("  LandscapeComponents:", len(comps))
        if comps:
            c0 = comps[0]
            try:
                allocs = c0.get_editor_property('weightmap_layer_allocations')
                print("  Comp0 weightmap_layer_allocations:", [str(x.get_editor_property('layer_info').get_name()) if x.get_editor_property('layer_info') else None for x in allocs])
            except Exception as e:
                print("  weightmap err:", e)
        # Check if any component has Wasser_LayerInfo
        wasser_comps = 0
        for c in comps:
            try:
                for x in c.get_editor_property('weightmap_layer_allocations'):
                    li = x.get_editor_property('layer_info')
                    if li and 'wasser' in li.get_name().lower():
                        wasser_comps += 1
                        break
            except Exception:
                pass
        print("  Components with Wasser_LayerInfo:", wasser_comps)

# Also inspect SM_Karte_v5_Wasser bounds and check Z of water surface at Schlossteich vs Leipzig
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Leipzig_Wasser_OSM':
        ori, ext = a.get_actor_bounds(False)
        print(f"SM_Leipzig_Wasser_OSM bounds_ori=({ori.x:.0f},{ori.y:.0f},{ori.z:.0f}) ext=({ext.x:.0f},{ext.y:.0f},{ext.z:.0f})")
