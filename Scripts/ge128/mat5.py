import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
call = None
for e in mel.get_material_expressions(m):
    if e.get_class().get_name() == "MaterialExpressionMaterialFunctionCall":
        call = e
print("call inputs", [str(x) for x in mel.get_inputs_for_material_function_expression(call)])
# existing constant3 zero?
for e in mel.get_material_expressions(m):
    if e.get_class().get_name() == "MaterialExpressionConstant3Vector":
        print("existing c3", e.get_name(), e.get_editor_property("constant"))
