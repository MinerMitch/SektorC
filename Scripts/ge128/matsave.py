import unreal
m = unreal.load_asset("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic")
print("saved", unreal.EditorAssetLibrary.save_loaded_asset(m, False))
mel = unreal.MaterialEditingLibrary
st = mel.get_statistics(m)
print("stats", st)
print("dirty_content", [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
