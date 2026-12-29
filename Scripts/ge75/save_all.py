
import unreal

ls_utils = unreal.EditorLoadingAndSavingUtils
eal = unreal.EditorAssetLibrary

# Explicitly save our created/modified assets
for p in [
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Winter_D",
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Winter_N",
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Winter_R",
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Winter_H",
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Schnee_D",
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Schnee_N",
    "/Game/SektorC/Textures/Winter_v2/T_Wiese_Schnee_R",
    "/Game/SektorC/Materials/Winter_v2/M_Landscape_Winter_v2",
    "/Game/SektorC/Materials/Winter_v2/MI_Landscape_Winter_v2",
]:
    eal.save_asset(p, only_if_is_dirty=False)

ok = ls_utils.save_dirty_packages(True, True)
dirty_content = ls_utils.get_dirty_content_packages()
dirty_maps = ls_utils.get_dirty_map_packages()
print(f"SAVE_OK={ok} DIRTY_CONTENT={len(dirty_content)} DIRTY_MAPS={len(dirty_maps)}")
for p in dirty_content:
    print("  dirty_content:", p.get_name())
for p in dirty_maps:
    print("  dirty_map:", p.get_name())
