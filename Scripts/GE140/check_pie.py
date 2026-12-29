
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE:", les.is_in_play_in_editor())
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print("Requested end play")
print("load_asset src:", unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple"))
print("eas.load_asset src:", unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple"))
