import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print("ENDED_PIE")

m = unreal.load_asset('/Game/WaterPlane/Translucent/Materials/M_TranslucentWater')
assert m, "Missing M_TranslucentWater"
mel = unreal.MaterialEditingLibrary

print("M_TranslucentWater:", m.get_path_name())
print("  blend_mode:", m.get_editor_property('blend_mode'))
print("  two_sided:", m.get_editor_property('two_sided'))
print("  translucency_lighting_mode:", m.get_editor_property('translucency_lighting_mode'))
for prop_attr in ['refraction_method', 'refraction_mode', 'refraction_depth_bias']:
    try:
        print(f"  {prop_attr}:", m.get_editor_property(prop_attr))
    except Exception as e:
        print(f"  {prop_attr}: ERR({e})")

for mp_name in ['MP_BASE_COLOR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_REFRACTION', 'MP_WORLD_POSITION_OFFSET']:
    mp = getattr(unreal.MaterialProperty, mp_name)
    node = mel.get_material_property_input_node(m, mp)
    out = mel.get_material_property_input_node_output_name(m, mp)
    print(f"  PIN {mp_name}: node={node.get_class().get_name() if node else None} ({node.get_name() if node else None}) out={out!r}")

# Check available RefractionMode enum values in UE 5.9
for enum_name in ['RefractionMode', 'MaterialRefractionMode']:
    if hasattr(unreal, enum_name):
        en = getattr(unreal, enum_name)
        print(f"ENUM {enum_name}:", [x for x in dir(en) if x.isupper()])
