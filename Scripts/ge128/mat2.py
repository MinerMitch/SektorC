import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
mf = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/WorldPositionOffset/SimpleGrassWind")
print("mf", mf)
for i in mel.get_material_function_inputs(mf):
    print(" ", i.to_dict() if hasattr(i, "to_dict") else i)
    try:
        print("    ", i.get_editor_property("name"), i.get_editor_property("type"))
    except Exception as ex:
        pass
for e in mel.get_material_expressions(m):
    if e.get_class().get_name() == "MaterialExpressionMaterialFunctionCall":
        try:
            print("call input names", [str(x) for x in mel.get_inputs_for_material_function_expression(e)])
        except Exception as ex:
            print("err", ex)
        try:
            fi = e.get_editor_property("function_inputs")
            for x in fi:
                d = x.to_dict()
                print("  fi", {k: str(v)[:120] for k, v in d.items()})
        except Exception as ex:
            print("fi err", ex)
