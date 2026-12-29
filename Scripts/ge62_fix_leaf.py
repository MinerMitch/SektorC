
import unreal, os

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
RL = unreal.RenderingLibrary

m_leaf = EAL.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic")
m_bark = EAL.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Bark_Realistic")

# 1. Inspect WPO node on M_Foliage_Leaf_Realistic and fix SimpleGrassWind AdditionalWPO
wpo_node = MEL.get_material_property_input_node(m_leaf, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
print("WPO node:", wpo_node)
if wpo_node and isinstance(wpo_node, unreal.MaterialExpressionMaterialFunctionCall):
    zero3 = MEL.create_material_expression(m_leaf, unreal.MaterialExpressionConstant3Vector, -200, 900)
    zero3.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
    ok = MEL.connect_material_expressions(zero3, "", wpo_node, "AdditionalWPO")
    print("Connected zero3 -> AdditionalWPO:", ok)
else:
    # Search all expressions for SimpleGrassWind
    print("WPO was not direct FunctionCall; checking graph...")
    # Try connecting zero3 to any MaterialExpressionMaterialFunctionCall found via reflection/outer
    for prop in [unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET]:
        n = MEL.get_material_property_input_node(m_leaf, prop)
        if n:
            print("  WPO input:", n.get_name(), type(n))
            # If it's a Multiply or Add wrapping SimpleGrassWind, inspect or disconnect WPO if needed
            for inp_name in ["A", "B", "Input", "AdditionalWPO"]:
                try:
                    sub = MEL.get_inputs_for_material_expression(m_leaf, n)
                    print("  inputs:", sub)
                    for s in sub:
                        if isinstance(s, unreal.MaterialExpressionMaterialFunctionCall):
                            zero3 = MEL.create_material_expression(m_leaf, unreal.MaterialExpressionConstant3Vector, -200, 900)
                            zero3.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
                            ok = MEL.connect_material_expressions(zero3, "", s, "AdditionalWPO")
                            print("  Connected zero3 -> sub AdditionalWPO:", ok)
                    break
                except Exception as e:
                    print("  err:", e)
                    break

# 2. Ensure usage flags are enabled on both masters
for m in (m_leaf, m_bark):
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("used_with_nanite", True)
    MEL.recompile_material(m)
    stats = MEL.get_statistics(m)
    print(f"COMPILED {m.get_name()} OK! pixel_instructions={stats.num_pixel_shader_instructions}")
    EAL.save_asset(m.get_path_name().split(".")[0])

# Update winter needle instances
for p in ["/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter", "/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Winter"]:
    mi = EAL.load_asset(p)
    MEL.update_material_instance(mi)
    EAL.save_asset(p)

# Wait briefly for shaders to flush
unreal.SystemLibrary.collect_garbage()
print("LEAF_FIX_DONE")

