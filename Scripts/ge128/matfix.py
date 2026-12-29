import unreal
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
call = [e for e in mel.get_material_expressions(m) if e.get_class().get_name() == "MaterialExpressionMaterialFunctionCall"][0]
c3 = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 400)
c3.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
ok = mel.connect_material_expressions(c3, "", call, "AdditionalWPO")
print("connected", ok)
mel.recompile_material(m)
print("recompiled")
