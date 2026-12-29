import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
mf = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/WorldPositionOffset/SimpleGrassWind")
for i in mel.get_material_function_inputs(mf):
    print("  fi-info", i.export_text())
for e in unreal.ObjectIterator(unreal.MaterialExpressionFunctionInput):
    if e.get_path_name().startswith(mf.get_path_name() + ":"):
        print("input", e.get_editor_property("input_name"), e.get_editor_property("input_type"), "previewDefault", e.get_editor_property("use_preview_value_as_default"))
for e in mel.get_material_expressions(m):
    cn = e.get_class().get_name()
    if cn == "MaterialExpressionMaterialFunctionCall":
        try:
            print("call inputs", [str(x) for x in mel.get_inputs_for_material_function_expression(m, e)])
        except Exception as ex:
            print("err", ex)
        print("call export", e.export_text() if hasattr(e, "export_text") else "")
    else:
        print(cn, e.get_name())
print("wpo node:", mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))
