import unreal
mel = unreal.MaterialEditingLibrary
print(mel.get_inputs_for_material_function_expression.__doc__)
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
call = [e for e in mel.get_material_expressions(m) if e.get_class().get_name() == "MaterialExpressionMaterialFunctionCall"][0]
for args in [(call,), (call, m)]:
    try:
        print(args and [str(x) for x in mel.get_inputs_for_material_function_expression(*args)])
    except Exception as ex:
        print("err", str(ex)[:200])
for e in mel.get_material_expressions(m):
    if e.get_class().get_name() == "MaterialExpressionConstant3Vector":
        print("existing c3", e.get_name(), e.get_editor_property("constant"))
