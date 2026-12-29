import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    names = [n for n in dir(unreal) if "GeometryScript" in n and ("Asset" in n or "Scene" in n)]
    P("GS", names)
    for n in names:
        cls = getattr(unreal, n)
        ms = [m for m in dir(cls) if "skeletal" in m.lower() or "static_mesh" in m.lower() or "copy_mesh" in m.lower()]
        if ms:
            P(n, ms)
    P("SKEL LIB", [n for n in dir(unreal) if "SkeletalMesh" in n and "Library" in n])
    for n in [n for n in dir(unreal) if "SkeletalMesh" in n and ("Library" in n or "Editor" in n)]:
        cls = getattr(unreal, n)
        P(n, [m for m in dir(cls) if "static" in m.lower() or "convert" in m.lower()])
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    if unreal.EditorAssetLibrary.does_directory_exist("/Game/CommonHazel"):
        for a in ar.get_assets_by_path("/Game/CommonHazel", recursive=True):
            if str(a.asset_class_path.asset_name) in ("StaticMesh", "MaterialInstanceConstant", "Material"):
                P(str(a.asset_class_path.asset_name), str(a.package_name))
    else:
        P("NO HAZEL DIR YET")
        P([str(x) for x in unreal.EditorAssetLibrary.list_assets("/Game", recursive=False, include_folder=True)])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\conv.txt","w",encoding="utf-8").write("\n".join(OUT))
