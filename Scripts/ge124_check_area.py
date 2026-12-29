import unreal

# 1. Check if anything exists in /Game/SektorC/UE5_AAA_Upgrade
ar = unreal.AssetRegistryHelpers.get_asset_registry()
existing = ar.get_assets_by_path("/Game/SektorC/UE5_AAA_Upgrade", recursive=True)
print("EXISTING_IN_UPGRADE:", len(existing))
for a in existing:
    print("  ", a.package_name, a.asset_class_path.asset_name)

# 2. Check VehicleTemplate textures & MaxTextureSize
veh_tex = [a for a in ar.get_assets_by_path("/Game/Vehicles", recursive=True) if a.asset_class_path.asset_name == "Texture2D"]
print("VEHICLE_TEXTURES:", len(veh_tex))
oversize = []
for a in veh_tex:
    t = a.get_asset()
    if t:
        sx = t.blueprint_get_size_x()
        sy = t.blueprint_get_size_y()
        mts = t.get_editor_property("max_texture_size")
        if max(sx, sy) > 1024 and (mts == 0 or mts > 1024):
            oversize.append((str(a.package_name), sx, sy, mts))
print("OVERSIZE_VEH_TEX (>1024 uncapped):", len(oversize))
for o in oversize[:15]:
    print("  ", o)

# 3. Check BP_Auto_Salzstrasse37 transform and nearby actors
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in actor_sub.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl in ("SC_PlayerStart_Salzstrasse37", "BP_Auto_Salzstrasse37"):
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        print(f"ACTOR {lbl}: loc=({loc.x:.1f}, {loc.y:.1f}, {loc.z:.1f}) rot=({rot.pitch:.1f}, {rot.yaw:.1f}, {rot.roll:.1f})")

# 4. Check current dirty state
print("DIRTY_MAPS:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("DIRTY_CONTENT:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))