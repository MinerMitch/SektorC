import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

# Check if unregister_tick_callbacks_for_module exists
print("HAS_UNREG_MOD=", hasattr(unreal, "unregister_tick_callbacks_for_module"))
if hasattr(unreal, "unregister_tick_callbacks_for_module"):
    print("UNREG_MAIN=", unreal.unregister_tick_callbacks_for_module("__main__"))

# Inspect SM_Karte_v5_Wasser_GE143
sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
print("SM_LOADED=", sm is not None)
if sm:
    print("NUM_SECTIONS_LOD0=", sm.get_num_sections(0))
    for i in range(sm.get_num_sections(0)):
        print(f"  MAT[{i}]=", sm.get_material(i))

# Inspect water actor transform
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if 'Wasser' in lbl or 'Bridge' in lbl or 'Bruecke' in lbl or 'Fussgaenger' in lbl:
        if 'Wasser' in lbl or a.get_actor_location().distance(unreal.Vector(28000, -3300, 400)) < 2500:
            print(f"ACTOR: {lbl} | loc={a.get_actor_location()} | rot={a.get_actor_rotation()} | scale={a.get_actor_scale3d()}")

# Inspect M_FabWater_Refraction_GE141 MP_NORMAL input
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
norm_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
norm_out = mel.get_material_property_input_node_output_name(m, unreal.MaterialProperty.MP_NORMAL)
refr_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_REFRACTION)
print(f"MP_NORMAL: node={norm_in.get_name() if norm_in else None} ({norm_in.get_class().get_name() if norm_in else None}) out={norm_out}")
print(f"MP_REFRACTION: node={refr_in.get_name() if refr_in else None} ({refr_in.get_class().get_name() if refr_in else None})")
print("SCALAR_PARAMS=", mel.get_scalar_parameter_names(m))
print("TEXTURE_PARAMS=", mel.get_texture_parameter_names(m))
