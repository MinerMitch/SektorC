
import unreal

eas = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()

RIG_DIR = "/Game/SektorC/PlayerCharacter_GE140/Rig"
ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/Anims"
BODY_ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/AnimsBody"

# 1. Inspect bone transform of foot_l / thigh_l at frame 0 vs frame 15 in current M002_MF_Unarmed_Jog_Fwd vs original MF_Unarmed_Jog_Fwd
def check_seq(path):
    seq = eas.load_asset(path)
    if not seq:
        return "MISSING"
    # Use AnimationLibrary to read bone pose at t=0.0 vs t=0.45
    t0 = unreal.AnimationLibrary.get_bone_pose_for_time(seq, "thigh_l", 0.0, False)
    t1 = unreal.AnimationLibrary.get_bone_pose_for_time(seq, "thigh_l", 0.45, False)
    f0 = unreal.AnimationLibrary.get_bone_pose_for_time(seq, "foot_l", 0.0, False)
    f1 = unreal.AnimationLibrary.get_bone_pose_for_time(seq, "foot_l", 0.45, False)
    d_thigh = unreal.MathLibrary.normalized_delta_rotator(t1.rotation.rotator(), t0.rotation.rotator())
    return f"thigh_l delta=({d_thigh.pitch:.1f}, {d_thigh.yaw:.1f}, {d_thigh.roll:.1f}) foot_l_t0={f0.translation.x:.1f},{f0.translation.z:.1f} t1={f1.translation.x:.1f},{f1.translation.z:.1f}"

print("BEFORE Original MF_Unarmed_Jog_Fwd:", check_seq("/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd"))
print("BEFORE Retarget M002_MF_Unarmed_Jog_Fwd:", check_seq(f"{ANIM_DIR}/M002_MF_Unarmed_Jog_Fwd"))

# 2. Disable Run IK Rig op (which pinned feet to ref-pose goals!) on both retargeters -> pure FK + Pelvis Motion!
for rtg_name in ["RTG_Mannequin_to_CrowdBase_GE140", "RTG_Mannequin_to_CrowdBody_GE140"]:
    rtg = eas.load_asset(f"{RIG_DIR}/{rtg_name}")
    rc = unreal.IKRetargeterController.get_controller(rtg)
    for i in range(rc.get_num_retarget_ops()):
        nm = rc.get_op_name(i)
        typ = str(rc.get_op_type_by_name(nm))
        if "RunIKRig" in typ or "IKRig" in str(nm):
            rc.set_retarget_op_enabled(i, False)
            print(f"Disabled op[{i}] {nm} ({typ}) on {rtg_name}")
    eas.save_loaded_asset(rtg, only_if_is_dirty=False)

# 3. Re-run batch retarget for Base and Body with pure FK + PelvisMotion
src_mesh = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
base_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
body_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body")
base_rtg = eas.load_asset(f"{RIG_DIR}/RTG_Mannequin_to_CrowdBase_GE140")
body_rtg = eas.load_asset(f"{RIG_DIR}/RTG_Mannequin_to_CrowdBody_GE140")
abp_data = ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed")

for label, tgt_mesh, rtg, prefix, out_dir in [
    ("Base", base_mesh, base_rtg, "M002_", ANIM_DIR),
    ("Body", body_mesh, body_rtg, "M002Body_", BODY_ANIM_DIR),
]:
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
        [abp_data], src_mesh, tgt_mesh, rtg,
        search="", replace="", prefix=prefix, suffix="",
        target_path=out_dir, use_source_path=False,
        include_referenced_assets=True, overwrite_existing_files=True
    )
    print(f"{label} FK retarget produced {len(res)} assets")

for folder in [ANIM_DIR, BODY_ANIM_DIR]:
    for a in ar.get_assets_by_path(folder, recursive=True):
        o = eas.load_asset(str(a.package_name))
        if o:
            if isinstance(o, unreal.AnimBlueprint):
                unreal.BlueprintEditorLibrary.compile_blueprint(o)
            eas.save_loaded_asset(o, only_if_is_dirty=False)

print("AFTER Retarget M002_MF_Unarmed_Jog_Fwd:", check_seq(f"{ANIM_DIR}/M002_MF_Unarmed_Jog_Fwd"))
print("AFTER Retarget M002_MF_Unarmed_Walk_Fwd:", check_seq(f"{ANIM_DIR}/M002_MF_Unarmed_Walk_Fwd"))
