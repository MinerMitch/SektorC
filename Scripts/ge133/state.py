import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("WORLD", w.get_path_name())
tex = unreal.load_asset("/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig")
for p in ("compression_settings","lod_group","mip_gen_settings","srgb","never_stream","filter"):
    print(p, tex.get_editor_property(p))
refs = unreal.EditorAssetLibrary.find_package_referencers_for_asset("/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig", True)
print("REFS", refs)
