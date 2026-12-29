
import unreal

eas = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

RIG_DIR = "/Game/SektorC/PlayerCharacter_GE140/Rig"
ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/Anims"
BODY_ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/AnimsBody"

# 1. Use male SKM_Manny_Simple as source mesh for natural male posture & shoulder width
src_mesh = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
base_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
body_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body")
assert src_mesh and base_mesh and body_mesh, "Missing meshes"

def rebuild_rig(name, mesh):
    path = f"{RIG_DIR}/{name}"
    if eas.does_asset_exist(path):
        eas.delete_asset(path)
    rig = at.create_asset(name, RIG_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ctrl = unreal.IKRigController.get_controller(rig)
    ctrl.set_skeletal_mesh(mesh)
    ctrl.apply_auto_generated_retarget_definition()
    ctrl.apply_auto_fbik()
    eas.save_loaded_asset(rig, only_if_is_dirty=False)
    return rig

src_rig = rebuild_rig("IK_Mannequin_GE140", src_mesh)
base_rig = rebuild_rig("IK_CrowdBase_GE140", base_mesh)
body_rig = rebuild_rig("IK_CrowdBody_GE140", body_mesh)

def rebuild_retargeter(name, tgt_rig, tgt_mesh):
    path = f"{RIG_DIR}/{name}"
    if eas.does_asset_exist(path):
        eas.delete_asset(path)
    rtg = at.create_asset(name, RIG_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, src_rig)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, tgt_rig)
    rc.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, src_mesh)
    rc.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, tgt_mesh)
    rc.add_default_ops()
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    rc.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
    # Tune Pelvis Motion op for solid floor contact & upright male stance
    for i in range(rc.get_num_retarget_ops()):
        oc = rc.get_op_controller(i)
        if isinstance(oc, unreal.IKRetargetPelvisMotionController):
            s = oc.get_settings()
            s.set_editor_property("floor_constraint_weight", 1.0)
            s.set_editor_property("scale_vertical", 1.0)
            s.set_editor_property("scale_horizontal", 1.0)
            oc.set_settings(s)
            print(f"Tuned PelvisMotion on {name}: floor_constraint_weight=1.0")
    eas.save_loaded_asset(rtg, only_if_is_dirty=False)
    return rtg

base_rtg = rebuild_retargeter("RTG_Mannequin_to_CrowdBase_GE140", base_rig, base_mesh)
body_rtg = rebuild_retargeter("RTG_Mannequin_to_CrowdBody_GE140", body_rig, body_mesh)

abp_data = ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed")

# 2. Re-run batch retarget for both Base (SK_Base) and Body (metahuman_base_skel)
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
    print(f"{label} retargeted {len(res)} assets")

# 3. Upgrade both BlendSpaces (Speed 0..850 with dedicated Walk=230, Jog=500, Sprint=850 @ rate 1.45)
def tune_blendspace(bs_path, anim_dir, prefix):
    bs = eas.load_asset(bs_path)
    assert bs, f"BlendSpace not found: {bs_path}"
    bs.modify()
    params = list(bs.get_editor_property("blend_parameters"))
    # Axis 1 is Speed
    p1 = params[1]
    p1.set_editor_property("min", 0.0)
    p1.set_editor_property("max", 850.0)
    p1.set_editor_property("grid_num", 8)
    params[1] = p1
    bs.set_editor_property("blend_parameters", params)

    # Rebuild sample_data: keep Idle (y=0), move Walk to y=230, Jog to y=500, add Sprint (Jog @ rate 1.45) at y=850
    old_samples = list(bs.get_editor_property("sample_data"))
    new_samples = []
    jog_samples_to_clone = []
    for s in old_samples:
        anim = s.get_editor_property("animation")
        val = s.get_editor_property("sample_value")
        aname = anim.get_name() if anim else ""
        if "Idle" in aname:
            val.y = 0.0
            s.set_editor_property("sample_value", val)
            s.set_editor_property("rate_scale", 1.0)
            new_samples.append(s)
        elif "Walk" in aname:
            val.y = 230.0
            s.set_editor_property("sample_value", val)
            s.set_editor_property("rate_scale", 1.0)
            new_samples.append(s)
        elif "Jog" in aname:
            val.y = 500.0
            s.set_editor_property("sample_value", val)
            s.set_editor_property("rate_scale", 1.0)
            new_samples.append(s)
            jog_samples_to_clone.append((anim, val.x))
        else:
            new_samples.append(s)

    for anim, dir_x in jog_samples_to_clone:
        sp = unreal.BlendSample()
        sp.set_editor_property("animation", anim)
        sp.set_editor_property("sample_value", unreal.Vector(dir_x, 850.0, 0.0))
        sp.set_editor_property("rate_scale", 1.45)
        new_samples.append(sp)

    bs.set_editor_property("sample_data", new_samples)
    eas.save_loaded_asset(bs, only_if_is_dirty=False)
    print(f"Tuned BlendSpace {bs_path}: speed 0..850, samples={len(new_samples)}")

tune_blendspace(f"{ANIM_DIR}/M002_BS_Idle_Walk_Run", ANIM_DIR, "M002_")
tune_blendspace(f"{BODY_ANIM_DIR}/M002Body_BS_Idle_Walk_Run", BODY_ANIM_DIR, "M002Body_")

# Compile and save both AnimBlueprints + all sequences
for folder in [ANIM_DIR, BODY_ANIM_DIR]:
    for a in ar.get_assets_by_path(folder, recursive=True):
        o = eas.load_asset(str(a.package_name))
        if o:
            if isinstance(o, unreal.AnimBlueprint):
                unreal.BlueprintEditorLibrary.compile_blueprint(o)
            eas.save_loaded_asset(o, only_if_is_dirty=False)

# 4. Fix BP_ThirdPersonCharacter: Groom Hair_S_CurlyFade + ALL 3 Bindings + Movement tuning + FORCE SAVE TO DISK!
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
assert bp, "BP_ThirdPersonCharacter missing"
bp.modify()

g_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_CurlyFade")
gb_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade")
g_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full")
gb_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full")
g_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy")
gb_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy")

abp_base = eas.load_asset(f"{ANIM_DIR}/M002_ABP_Unarmed")
abp_body = eas.load_asset(f"{BODY_ANIM_DIR}/M002Body_ABP_Unarmed")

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
                obj.set_groom_asset(g)
                obj.set_binding_asset(gb)
                obj.set_editor_property("groom_asset", g)
                obj.set_editor_property("binding_asset", gb)
                obj.set_editor_property("use_attach_parent_bound", True)
                obj.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, 0.0))
                obj.set_editor_property("relative_rotation", unreal.Rotator(0.0, 0.0, 0.0))
                print(f"Configured {nm}: groom={obj.get_editor_property('groom_asset').get_name()}, binding={obj.get_editor_property('binding_asset').get_name()}")
    elif nm == "CharacterMesh0":
        obj.modify()
        obj.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, -90.0))
        obj.set_editor_property("anim_class", abp_base.generated_class())
    elif nm.startswith("M002_Body"):
        obj.modify()
        obj.set_editor_property("anim_class", abp_body.generated_class())
    elif any(nm.startswith(k) for k in ["M002_Top", "M002_Bottom", "M002_Shoes"]):
        obj.modify()
        obj.set_editor_property("anim_class", abp_base.generated_class())

# Tune CharacterMovementComponent on CDO
cdo = unreal.get_default_object(bp.generated_class())
mc = cdo.get_editor_property("character_movement")
mc.modify()
mc.set_editor_property("max_walk_speed", 500.0)
mc.set_editor_property("max_acceleration", 2048.0)
mc.set_editor_property("braking_deceleration_walking", 2048.0)
mc.set_editor_property("rotation_rate", unreal.Rotator(0.0, 540.0, 0.0))
mc.set_editor_property("orient_rotation_to_movement", True)

# Mark structurally modified via compile + force save
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
saved = eas.save_loaded_asset(bp, only_if_is_dirty=False)
print("FORCE SAVED BP_ThirdPersonCharacter:", saved)

# 5. RAW BYTE VERIFICATION ON DISK!
raw = open(r"D:\SektorC\UnrealProject\SektorC\Content\ThirdPerson\Blueprints\BP_ThirdPersonCharacter.uasset", "rb").read()
print("=== Disk .uasset verification ===")
for s in [b"Hair_S_Messy", b"Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Beard_S_Full", b"GB_m_002_nrw_FaceMesh_Mustache_L_Messy"]:
    print(f"  in .uasset: {s.decode()} -> {s in raw}")
