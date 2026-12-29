
import unreal

eas = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

RIG_DIR = "/Game/SektorC/PlayerCharacter_GE140/Rig"
ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/Anims"
BODY_ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/AnimsBody"

# 1. Restore exact working standard Retargeter (SKM_Quinn_Simple, default ops, untouched BlendSpace triangulation!)
src_mesh = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
base_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
body_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body")
assert src_mesh and base_mesh and body_mesh, "Missing meshes"

def update_rig(name, mesh):
    path = f"{RIG_DIR}/{name}"
    rig = eas.load_asset(path) if eas.does_asset_exist(path) else at.create_asset(name, RIG_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ctrl = unreal.IKRigController.get_controller(rig)
    ctrl.set_skeletal_mesh(mesh)
    ctrl.apply_auto_generated_retarget_definition()
    ctrl.apply_auto_fbik()
    eas.save_loaded_asset(rig, only_if_is_dirty=False)
    return rig

src_rig = update_rig("IK_Mannequin_GE140", src_mesh)
base_rig = update_rig("IK_CrowdBase_GE140", base_mesh)
body_rig = update_rig("IK_CrowdBody_GE140", body_mesh)

def update_rtg(name, tgt_rig, tgt_mesh):
    path = f"{RIG_DIR}/{name}"
    rtg = eas.load_asset(path) if eas.does_asset_exist(path) else at.create_asset(name, RIG_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, src_rig)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, tgt_rig)
    rc.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, src_mesh)
    rc.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, tgt_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    rc.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
    # Restore default PelvisMotion settings (floor_constraint_weight = 0.0)
    for i in range(rc.get_num_retarget_ops()):
        oc = rc.get_op_controller(i)
        if isinstance(oc, unreal.IKRetargetPelvisMotionController):
            s = oc.get_settings()
            s.set_editor_property("floor_constraint_weight", 0.0)
            oc.set_settings(s)
    eas.save_loaded_asset(rtg, only_if_is_dirty=False)
    return rtg

base_rtg = update_rtg("RTG_Mannequin_to_CrowdBase_GE140", base_rig, base_mesh)
body_rtg = update_rtg("RTG_Mannequin_to_CrowdBody_GE140", body_rig, body_mesh)

# 2. Cleanly regenerate untouched standard AnimBP + BlendSpace (27 samples, intact triangulation!) + AnimSequences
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
    print(f"{label} standard retarget produced {len(res)} assets")

for folder in [ANIM_DIR, BODY_ANIM_DIR]:
    for a in ar.get_assets_by_path(folder, recursive=True):
        o = eas.load_asset(str(a.package_name))
        if o:
            if isinstance(o, unreal.AnimBlueprint):
                unreal.BlueprintEditorLibrary.compile_blueprint(o)
            eas.save_loaded_asset(o, only_if_is_dirty=False)

# Verify BlendSpace is back to standard 27 samples (0..600)
bs_base = eas.load_asset(f"{ANIM_DIR}/M002_BS_Idle_Walk_Run")
print("M002_BS_Idle_Walk_Run samples:", len(bs_base.get_editor_property("sample_data")))

# 3. Restore BP_ThirdPersonCharacter standard movement + KEEP Hair fix (Hair_S_CurlyFade + all 3 Bindings)!
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bp.modify()

abp_base = eas.load_asset(f"{ANIM_DIR}/M002_ABP_Unarmed")
abp_body = eas.load_asset(f"{BODY_ANIM_DIR}/M002Body_ABP_Unarmed")

g_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_CurlyFade")
gb_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade")
g_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full")
gb_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full")
g_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy")
gb_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy")

groom_targets = {
    "M002_Hair": (g_hair, gb_hair),
    "M002_Beard": (g_beard, gb_beard),
    "M002_Mustache": (g_mustache, gb_mustache),
}

for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent):
        for key, (g, gb) in groom_targets.items():
            if nm.startswith(key):
                obj.modify()
                obj.set_groom_asset(None)
                obj.set_groom_asset(g)
                obj.set_binding_asset(gb)
                obj.set_editor_property("use_attach_parent_bound", True)
    elif nm == "CharacterMesh0":
        obj.modify()
        obj.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, -89.0))
        obj.set_editor_property("anim_class", abp_base.generated_class())
    elif nm.startswith("M002_Body"):
        obj.modify()
        obj.set_editor_property("anim_class", abp_body.generated_class())
    elif any(nm.startswith(k) for k in ["M002_Top", "M002_Bottom", "M002_Shoes"]):
        obj.modify()
        obj.set_editor_property("anim_class", abp_base.generated_class())

# Restore exact standard movement on CDO with NAMED Rotator args (yaw=500.0, NOT pitch=540.0!)
cdo = unreal.get_default_object(bp.generated_class())
cdo.modify()
cdo.set_editor_property("use_controller_rotation_yaw", False)

mc = cdo.get_editor_property("character_movement")
mc.modify()
mc.set_editor_property("orient_rotation_to_movement", True)
mc.set_editor_property("use_controller_desired_rotation", False)
mc.set_editor_property("rotation_rate", unreal.Rotator(pitch=0.0, yaw=500.0, roll=0.0))
mc.set_editor_property("max_walk_speed", 600.0)
mc.set_editor_property("max_acceleration", 1500.0)
mc.set_editor_property("braking_deceleration_walking", 2000.0)
mc.set_editor_property("jump_z_velocity", 500.0)

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp, only_if_is_dirty=False)

# Verify CDO values after compile
cdo2 = unreal.get_default_object(bp.generated_class())
mc2 = cdo2.get_editor_property("character_movement")
print("VERIFIED CDO rotation_rate:", mc2.get_editor_property("rotation_rate"))
print("VERIFIED CDO orient_rotation_to_movement:", mc2.get_editor_property("orient_rotation_to_movement"))
print("VERIFIED CDO use_controller_rotation_yaw:", cdo2.get_editor_property("use_controller_rotation_yaw"))
print("VERIFIED CDO max_walk_speed:", mc2.get_editor_property("max_walk_speed"))

# Raw-byte disk verification for Hair fix!
raw = open(r"D:\SektorC\UnrealProject\SektorC\Content\ThirdPerson\Blueprints\BP_ThirdPersonCharacter.uasset", "rb").read()
print("=== Disk .uasset verification ===")
for s in [b"Hair_S_Messy", b"Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Beard_S_Full", b"GB_m_002_nrw_FaceMesh_Mustache_L_Messy"]:
    print(f"  in .uasset: {s.decode()} -> {s in raw}")
