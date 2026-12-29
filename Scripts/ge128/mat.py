import unreal
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
print("mat", m)
mel = unreal.MaterialEditingLibrary
exprs = mel.get_material_expressions(m) if hasattr(mel, "get_material_expressions") else []
print("expr count", len(exprs))
for e in exprs:
    cn = e.get_class().get_name()
    if "FunctionCall" in cn or "Grass" in cn:
        try:
            mf = e.get_editor_property("material_function")
        except Exception:
            mf = None
        print(cn, e.get_name(), mf.get_path_name() if mf else None)
        if mf:
            try:
                print("   inputs", [str(x) for x in mel.get_material_function_inputs(mf)] if hasattr(mel, "get_material_function_inputs") else "?")
            except Exception as ex:
                print("   inputs err", ex)
            ins = mel.get_inputs_for_material_function_expression(m, e) if hasattr(mel, "get_inputs_for_material_function_expression") else None
            print("   call inputs", ins)
for nm in ["get_material_expressions", "get_inputs_for_material_expression", "get_material_function_inputs", "get_inputs_for_material_function_expression", "recompile_material"]:
    print(nm, hasattr(mel, nm))
