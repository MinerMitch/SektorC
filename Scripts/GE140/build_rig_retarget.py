
import unreal

eas = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()

RIG_DIR = "/Game/SektorC/PlayerCharacter_GE140/Rig"
ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/Anims"

src_mesh = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
tgt_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
assert src_mesh and tgt_mesh, f"Missing meshes: src={src_mesh}, tgt={tgt_mesh}"

def create_or_load_ik_rig(name, mesh):
    path = f"{RIG_DIR}/{name}"
    if eas.does_asset_exist(path):
        eas.delete_asset(path)
    factory = unreal.IKRigDefinitionFactory()
    rig = at.create_asset(name, RIG_DIR, unreal.IKRigDefinition, factory)
    ctrl = unreal.IKRigController.get_controller(rig)
    ctrl.set_skeletal_mesh(mesh)
    ok_ret = ctrl.apply_auto_generated_retarget_definition()
    ok_fbik = ctrl.apply_auto_fbik()
    chains = [str(c.chain_name) for c in ctrl.get_retarget_chains()]
    root = ctrl.get_retarget_root()
    print(f"Created {name}: auto_retarget={ok_ret}, auto_fbik={ok_fbik}, root={root}, chains={len(chains)} -> {chains}")
    eas.save_loaded_asset(rig)
    return rig

src_rig = create_or_load_ik_rig("IK_Mannequin_GE140", src_mesh)
tgt_rig = create_or_load_ik_rig("IK_CrowdBase_GE140", tgt_mesh)

rtg_name = "RTG_Mannequin_to_CrowdBase_GE140"
rtg_path = f"{RIG_DIR}/{rtg_name}"
if eas.does_asset_exist(rtg_path):
    eas.delete_asset(rtg_path)
rtg_factory = unreal.IKRetargetFactory()
rtg = at.create_asset(rtg_name, RIG_DIR, unreal.IKRetargeter, rtg_factory)
rctrl = unreal.IKRetargeterController.get_controller(rtg)
rctrl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, src_rig)
rctrl.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, tgt_rig)
rctrl.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, src_mesh)
rctrl.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, tgt_mesh)
rctrl.add_default_ops()
rctrl.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
rctrl.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
print("RTG ops count:", rctrl.get_num_retarget_ops())
for i in range(rctrl.get_num_retarget_ops()):
    print(f"  Op[{i}]: {rctrl.get_op_name(i)} ({rctrl.get_op_type_by_name(rctrl.get_op_name(i))})")
eas.save_loaded_asset(rtg)

# Now batch-retarget ABP_Unarmed + all referenced assets into ANIM_DIR
abp_data = ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed")
print("ABP AssetData:", abp_data.package_name, abp_data.asset_class_path.asset_name)

result = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
    [abp_data],
    src_mesh,
    tgt_mesh,
    rtg,
    search="",
    replace="",
    prefix="M002_",
    suffix="",
    target_path=ANIM_DIR,
    use_source_path=False,
    include_referenced_assets=True,
    overwrite_existing_files=True
)
print(f"Batch retarget produced {len(result)} assets:")
for a in result:
    print(f"  [{a.asset_class_path.asset_name}] {a.package_name}")

# Save all produced assets and check AnimBP compile
for a in result:
    obj = eas.load_asset(str(a.package_name))
    if obj:
        if isinstance(obj, unreal.AnimBlueprint):
            try:
                unreal.BlueprintEditorLibrary.compile_blueprint(obj)
                print("Compiled AnimBP:", a.package_name)
            except Exception as e:
                print("Compile AnimBP err:", e)
        eas.save_loaded_asset(obj)
