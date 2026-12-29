
import unreal

eal = unreal.EditorAssetLibrary
els = unreal.EditorLoadingAndSavingUtils

# Save all dirty assets in /Game/SektorC/Materials/Winter_v2 and any other dirty packages + map
ok_content = els.save_dirty_packages(True, True)
dc = len(els.get_dirty_content_packages())
dm = len(els.get_dirty_map_packages())
print(f"SAVE_RESULT: ok={ok_content}, dirty_content={dc}, dirty_maps={dm}")
if dc > 0:
    for p in els.get_dirty_content_packages():
        print("  STILL DIRTY CONTENT:", p.get_name())
if dm > 0:
    for p in els.get_dirty_map_packages():
        print("  STILL DIRTY MAP:", p.get_name())
