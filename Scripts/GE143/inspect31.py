import unreal
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
print([m for m in dir(sm) if "mesh" in m.lower() or "build" in m.lower() or "lod" in m.lower()])
print("dup", hasattr(unreal.EditorAssetLibrary, "duplicate_asset"))
print("geom", [m for m in dir(unreal.GeometryScript_AssetUtils) if not m.startswith("_")])
