
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

print("=== 1. Check BP_ThirdPersonCharacter Movement & Components ===")
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = unreal.get_default_object(bp.generated_class())
mc = cdo.get_editor_property("character_movement")
for p in ["max_walk_speed", "max_acceleration", "braking_deceleration_walking", "jump_z_velocity", "air_control", "orient_rotation_to_movement", "rotation_rate", "use_controller_desired_rotation"]:
    try:
        print(f"  CMC.{p} = {mc.get_editor_property(p)}")
    except Exception as e:
        print(f"  CMC.{p} err: {e}")
print("  Pawn.use_controller_rotation_yaw =", cdo.get_editor_property("use_controller_rotation_yaw"))
cap = cdo.get_editor_property("capsule_component")
print("  Capsule:", cap.get_editor_property("capsule_half_height"), cap.get_editor_property("capsule_radius"))
mesh = cdo.get_editor_property("mesh")
print("  Mesh RelLoc:", mesh.get_editor_property("relative_location"), "RelRot:", mesh.get_editor_property("relative_rotation"))

print("\n=== 2. Check Groom components & Hair_S_CurlyFade details ===")
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent):
        print(f"  {nm}:")
        print("    groom_asset:", obj.get_editor_property("groom_asset"))
        print("    binding_asset:", obj.get_editor_property("binding_asset"))
        print("    attachment_name:", repr(obj.get_editor_property("attachment_name")))
        print("    rel_loc:", obj.get_editor_property("relative_location"))
        print("    rel_rot:", obj.get_editor_property("relative_rotation"))
        print("    use_attach_parent_bound:", obj.get_editor_property("use_attach_parent_bound"))

# Check Hair_S_CurlyFade LODs / Groups / Binding
for gname in ["Hair_S_CurlyFade", "Beard_S_Full", "Mustache_L_Messy"]:
    g = eas.load_asset(f"/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/{gname}")
    if g:
        print(f"\n  GroomAsset {gname}:")
        for prop in ["hair_groups_rendering", "hair_groups_lod", "hair_groups_cards", "hair_groups_meshes"]:
            try:
                v = g.get_editor_property(prop)
                print(f"    {prop}: len={len(v)}")
            except Exception as e:
                print(f"    {prop} err: {e}")

print("\n=== 3. Check SkeletalMesh RefPose heights (Pelvis & Head) via IKRigController ===")
for label, mpath, rpath in [
    ("Quinn", "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple", "/Game/SektorC/PlayerCharacter_GE140/Rig/IK_Mannequin_GE140"),
    ("CrowdBase", "/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base", "/Game/SektorC/PlayerCharacter_GE140/Rig/IK_CrowdBase_GE140"),
    ("CrowdBody", "/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body", "/Game/SektorC/PlayerCharacter_GE140/Rig/IK_CrowdBody_GE140"),
]:
    rig = eas.load_asset(rpath)
    if rig:
        ctrl = unreal.IKRigController.get_controller(rig)
        pelvis = ctrl.get_ref_pose_transform_of_bone("pelvis")
        head = ctrl.get_ref_pose_transform_of_bone("head")
        foot_l = ctrl.get_ref_pose_transform_of_bone("foot_l")
        print(f"  {label}: pelvis.z={pelvis.translation.z:.2f}, head.z={head.translation.z:.2f}, foot_l.z={foot_l.translation.z:.2f}")

# Check SKM_Manny_Simple bounds too
manny = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
if manny:
    print("  Manny bounds:", manny.get_bounds())
quinn = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
if quinn:
    print("  Quinn bounds:", quinn.get_bounds())
face = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Face/m_002_nrw_FaceMesh")
if face:
    print("  m_002_nrw_FaceMesh bounds:", face.get_bounds())

print("\n=== 4. Check RTG_Mannequin_to_CrowdBase_GE140 Op settings ===")
rtg = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Rig/RTG_Mannequin_to_CrowdBase_GE140")
if rtg:
    rctrl = unreal.IKRetargeterController.get_controller(rtg)
    for i in range(rctrl.get_num_retarget_ops()):
        nm = rctrl.get_op_name(i)
        oc = rctrl.get_op_controller(nm)
        print(f"  Op[{i}] {nm}: controller={type(oc).__name__}")
        if hasattr(oc, "get_settings"):
            s = oc.get_settings()
            print(f"    settings={s}")

print("\n=== 5. Check M002_BS_Idle_Walk_Run BlendSpace samples ===")
bs = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Anims/M002_BS_Idle_Walk_Run")
if bs:
    for prop in ["blend_parameters", "sample_data"]:
        try:
            v = bs.get_editor_property(prop)
            print(f"  BS.{prop}: {v}")
        except Exception as e:
            print(f"  BS.{prop} err: {e}")

print("\n=== 6. Check all m_002 GroomBindings & Hair assets in CitySampleCrowd ===")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Male", recursive=True), key=lambda x: str(x.package_name)):
    p = str(a.package_name)
    c = str(a.asset_class_path.asset_name)
    if c == "GroomAsset" and "hair" in p.lower() and not any(k in p.lower() for k in ["beard", "mustache", "goatee", "eyebrow", "eyelash"]):
        print(f"  [{c}] {p}")
