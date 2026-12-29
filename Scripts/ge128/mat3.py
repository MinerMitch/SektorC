import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
mf = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/WorldPositionOffset/SimpleGrassWind")
for i in mel.get_material_function_inputs(mf):
    print(" ", [a for a in dir(i) if not a.startswith("_")])
    break
for e in mel.get_material_expressions(mf):
    if e.get_class().get_name() == "MaterialExpressionFunctionInput":
        print("input", e.get_editor_property("input_name"), e.get_editor_property("input_type"), "preview", e.get_editor_property("use_preview_value_as_default"))
for e in mel.get_material_expressions(m):
    cn = e.get_class().get_name()
    if cn == "MaterialExpressionMaterialFunctionCall":
        try:
            print("call inputs", [str(x) for x in mel.get_inputs_for_material_function_expression(m, e)])
        except Exception as ex:
            print("err", ex)
        try:
            fi = e.get_editor_property("function_inputs")
        except Exception as ex:
            print("fi err", str(ex)[:200])
    else:
        print(cn, e.get_name())
print("wpo connected node:", mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))
