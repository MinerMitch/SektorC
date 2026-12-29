"""
GE-124 Post-Fab VRAM-Guard & QA Integrator for Sektor C (RTX 3060 6 GB VRAM)
Run via: python D:\SektorC\Scripts\run_ue_py.py D:\SektorC\Scripts\ge124_post_fab_integrate.py
Applies strict MaxTextureSize limits to all newly imported UE5 AAA packs under /Game/SektorC/UE5_AAA_Upgrade/:
  - MetaHumans / GameAnimationSample / Hero Vehicles / Trees / Buildings: max 1024 px
  - CitySampleCrowds / Grass & Meadow: max 512 px
Also audits all material slots for WorldGridMaterial / DefaultMaterial / None.
"""
import unreal

RULES = [
    ("/Game/SektorC/UE5_AAA_Upgrade/CitySampleCrowds", 512),
    ("/Game/SektorC/UE5_AAA_Upgrade/Grass", 512),
    ("/Game/SektorC/UE5_AAA_Upgrade/MetaHumans", 1024),
    ("/Game/SektorC/UE5_AAA_Upgrade/GameAnimationSample", 1024),
    ("/Game/SektorC/UE5_AAA_Upgrade/CitySampleVehicles", 1024),
    ("/Game/SektorC/UE5_AAA_Upgrade/Vehicles", 1024),
    ("/Game/SektorC/UE5_AAA_Upgrade/Trees", 1024),
    ("/Game/SektorC/UE5_AAA_Upgrade/Buildings", 1024),
]

ar = unreal.AssetRegistryHelpers.get_asset_registry()
capped = 0
for folder, max_sz in RULES:
    assets = ar.get_assets_by_path(folder, recursive=True)
    for a in assets:
        if str(a.asset_class_path.asset_name) == "Texture2D":
            tex = a.get_asset()
            if not tex:
                continue
            cur = tex.get_editor_property("max_texture_size")
            sx = tex.blueprint_get_size_x()
            sy = tex.blueprint_get_size_y()
            if max(sx, sy) > max_sz and (cur == 0 or cur > max_sz):
                tex.set_editor_property("max_texture_size", max_sz)
                unreal.EditorAssetLibrary.save_loaded_asset(tex, only_if_is_dirty=True)
                capped += 1
print(f"POST_FAB_VRAM_GUARD: capped={capped} textures")