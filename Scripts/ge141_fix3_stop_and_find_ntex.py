import unreal
n = unreal.unregister_tick_callbacks_for_module('__main__')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
print(f"UNREGISTERED={n} | IN_PIE={les.is_in_play_in_editor()}")

# Find the real water normal texture inside /Game/WaterPlane and /Game/WaterMaterials
eal = unreal.EditorAssetLibrary
for folder in ['/Game/WaterPlane', '/Game/WaterMaterials']:
    for p in eal.list_assets(folder, recursive=True):
        if 'Water' in p and ('_N' in p or 'Normal' in p or 'Wave' in p):
            print("TEX:", p)
