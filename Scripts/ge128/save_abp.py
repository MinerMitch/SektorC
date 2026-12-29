import unreal
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
print("saved", unreal.EditorAssetLibrary.save_loaded_asset(a, False))
print("dirty_content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
