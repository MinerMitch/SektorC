import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# Save any dirty packages just in case
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
lake = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
river = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')

dirty_maps = len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
dirty_content = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())

print(f"IN_PIE={les.is_in_play_in_editor()}")
print(f"DIRTY_MAPS={dirty_maps}")
print(f"DIRTY_CONTENT={dirty_content}")
print(f"MASTER_TWO_SIDED={m.get_editor_property('two_sided')}")
print(f"MASTER_REFRACTION_METHOD={m.get_editor_property('refraction_method')}")
print(f"LAKE_BASE_OPACITY={mel.get_material_instance_scalar_parameter_value(lake, 'BaseOpacity')}")
print(f"LAKE_REFRACTION_IOR={mel.get_material_instance_scalar_parameter_value(lake, 'RefractionIOR')}")
print(f"LAKE_NORMAL_STRENGTH={mel.get_material_instance_scalar_parameter_value(lake, 'NormalStrength')}")
print(f"RIVER_BASE_OPACITY={mel.get_material_instance_scalar_parameter_value(river, 'BaseOpacity')}")
print(f"RIVER_REFRACTION_IOR={mel.get_material_instance_scalar_parameter_value(river, 'RefractionIOR')}")
print(f"RIVER_NORMAL_STRENGTH={mel.get_material_instance_scalar_parameter_value(river, 'NormalStrength')}")
