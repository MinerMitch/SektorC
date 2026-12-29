
import unreal

for path in [
    "/Game/SektorC/PCG/Materials/MI_PCG_Gras_Sommer",
    "/Game/SektorC/PCG/Materials/MI_PCG_Wildkraut",
    "/Game/SektorC/Props/RQ_Bruchstein_Grau",
    "/Game/SektorC/Props/RQ_Abdeckplatte_Stein",
    "/Game/SektorC/Props/RQ_Anthrazit_Metall",
]:
    a = unreal.EditorAssetLibrary.load_asset(path)
    if not a:
        print("MISSING:", path)
        continue
    parent = a.get_editor_property("parent") if hasattr(a, "get_editor_property") else None
    print(f"ASSET: {path} [{a.get_class().get_name()}] parent={parent.get_path_name() if parent else None}")
    try:
        for sp in a.get_editor_property("scalar_parameter_values"):
            print("  S:", sp.parameter_info.name, "=", sp.parameter_value)
        for vp in a.get_editor_property("vector_parameter_values"):
            v = vp.parameter_value
            print(f"  V: {vp.parameter_info.name} = ({v.r:.3f},{v.g:.3f},{v.b:.3f})")
        for tp in a.get_editor_property("texture_parameter_values"):
            t = tp.parameter_value
            print("  T:", tp.parameter_info.name, "=", t.get_path_name() if t else None)
    except Exception as e:
        print("  err:", e)

print("\n=== PCG FOLDER ASSETS ===")
for p in unreal.EditorAssetLibrary.list_assets("/Game/SektorC/PCG", recursive=True):
    print(" ", p)

print("\n=== MATERIALS FOLDER ASSETS ===")
for p in unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Materials", recursive=False):
    print(" ", p)

