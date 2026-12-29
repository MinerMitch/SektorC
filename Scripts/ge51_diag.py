
import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
maps = [str(a.package_name) for a in ar.get_assets_by_path("/Game", recursive=True) if str(a.asset_class_path.asset_name) == "World"]
print("MAPS:", maps)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("UES world:", ues.get_editor_world(), "Game world:", ues.get_game_world())
print("LES current level:", les.get_current_level())
# Try EditorLoadingAndSavingUtils or load_level with exact map path
for m in maps:
    if "Schlossberg" in m:
        print("TRYING load_level:", m)
        ok = les.load_level(m)
        print("RESULT:", ok, "WORLD NOW:", ues.get_editor_world())
        break
