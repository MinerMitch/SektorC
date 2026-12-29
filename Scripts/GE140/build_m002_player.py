
import unreal

eas = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

RIG_DIR = "/Game/SektorC/PlayerCharacter_GE140/Rig"
BODY_ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/AnimsBody"

# 1. Also build retargeted AnimBP for m_tal_nrw_body (metahuman_base_skel) so hands/neck animate natively!
src_mesh = eas.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
body_mesh = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body")
src_rig = eas.load_asset(f"{RIG_DIR}/IK_Mannequin_GE140")

body_rig_path = f"{RIG_DIR}/IK_CrowdBody_GE140"
if eas.does_asset_exist(body_rig_path):
    eas.delete_asset(body_rig_path)
body_rig = at.create_asset("IK_CrowdBody_GE140", RIG_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
bctrl = unreal.IKRigController.get_controller(body_rig)
bctrl.set_skeletal_mesh(body_mesh)
bctrl.apply_auto_generated_retarget_definition()
bctrl.apply_auto_fbik()
eas.save_loaded_asset(body_rig)

body_rtg_path = f"{RIG_DIR}/RTG_Mannequin_to_CrowdBody_GE140"
if eas.does_asset_exist(body_rtg_path):
    eas.delete_asset(body_rtg_path)
body_rtg = at.create_asset("RTG_Mannequin_to_CrowdBody_GE140", RIG_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
brctrl = unreal.IKRetargeterController.get_controller(body_rtg)
brctrl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, src_rig)
brctrl.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, body_rig)
brctrl.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, src_mesh)
brctrl.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, body_mesh)
brctrl.add_default_ops()
brctrl.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
brctrl.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
eas.save_loaded_asset(body_rtg)

abp_data = ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed")
body_res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
    [abp_data],
    src_mesh,
    body_mesh,
    body_rtg,
    search="",
    replace="",
    prefix="M002Body_",
    suffix="",
    target_path=BODY_ANIM_DIR,
    use_source_path=False,
    include_referenced_assets=True,
    overwrite_existing_files=True
)
print(f"Body batch retarget produced {len(body_res)} assets")

body_abp = eas.load_asset(f"{BODY_ANIM_DIR}/M002Body_ABP_Unarmed")
assert body_abp, "M002Body_ABP_Unarmed missing!"
unreal.BlueprintEditorLibrary.compile_blueprint(body_abp)
eas.save_loaded_asset(body_abp)
for a in body_res:
    o = eas.load_asset(str(a.package_name))
    if o:
        eas.save_loaded_asset(o)

# 2. Load all m_002 assets
m_base = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
m_body = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body")
m_top = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_turtleneck")
m_bot = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_jeans")
m_shoes = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_oxfords")
m_face = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Face/m_002_nrw_FaceMesh")

mat_body_m002 = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Materials/M_BodySynthesized")

abp_base = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed")
abp_face = eas.load_asset("/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head")

g_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_Messy")
gb_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_Messy")
g_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full")
gb_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full")
g_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy")
gb_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy")

# 3. Update BP_ThirdPersonCharacter
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
assert bp, "BP_ThirdPersonCharacter not loaded"

# Clean up any prior M002_* components if re-running
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
root_handle = handles[0]
mesh_handle = None
to_remove = []
for h in handles:
    d = sds.k2_find_subobject_data_from_handle(h)
    name = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if name == "CharacterMesh0":
        mesh_handle = h
    elif name.startswith("M002_"):
        to_remove.append(h)

if to_remove:
    sds.delete_subobjects(root_handle, to_remove, bp)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        d = sds.k2_find_subobject_data_from_handle(h)
        if str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d)) == "CharacterMesh0":
            mesh_handle = h

assert mesh_handle is not None, "CharacterMesh0 handle not found"

# Configure CharacterMesh0 (invisible master driver on SK_Base)
mesh_data = sds.k2_find_subobject_data_from_handle(mesh_handle)
mesh_comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(mesh_data)
mesh_comp.set_editor_property("skeletal_mesh_asset", m_base)
mesh_comp.set_editor_property("anim_class", abp_base.generated_class())
mesh_comp.set_editor_property("hidden_in_game", True)
mesh_comp.set_editor_property("cast_shadow", False)
mesh_comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)

def add_comp(parent_handle, comp_class, name):
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", parent_handle)
    params.set_editor_property("new_class", comp_class)
    params.set_editor_property("blueprint_context", bp)
    new_h, fail_reason = sds.add_new_subobject(params)
    assert new_h, f"Failed to add {name}: {fail_reason}"
    sds.rename_subobject(new_h, unreal.Text(name))
    d = sds.k2_find_subobject_data_from_handle(new_h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    return new_h, obj

def setup_skel(parent_handle, name, skel_mesh, anim_bp, mat0=None):
    h, comp = add_comp(parent_handle, unreal.SkeletalMeshComponent, name)
    comp.set_editor_property("skeletal_mesh_asset", skel_mesh)
    if anim_bp:
        comp.set_editor_property("anim_class", anim_bp.generated_class())
    comp.set_editor_property("hidden_in_game", False)
    comp.set_editor_property("visible", True)
    comp.set_editor_property("cast_shadow", True)
    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    if mat0:
        comp.set_material(0, mat0)
    return h, comp

setup_skel(mesh_handle, "M002_Body", m_body, body_abp, mat0=mat_body_m002)
setup_skel(mesh_handle, "M002_Top", m_top, abp_base)
setup_skel(mesh_handle, "M002_Bottom", m_bot, abp_base)
setup_skel(mesh_handle, "M002_Shoes", m_shoes, abp_base)
face_h, face_comp = setup_skel(mesh_handle, "M002_Face", m_face, abp_face)

def setup_groom(parent_handle, name, groom, binding):
    h, comp = add_comp(parent_handle, unreal.GroomComponent, name)
    comp.set_editor_property("groom_asset", groom)
    comp.set_editor_property("binding_asset", binding)
    comp.set_editor_property("hidden_in_game", False)
    comp.set_editor_property("visible", True)
    comp.set_editor_property("cast_shadow", True)
    return h, comp

setup_groom(face_h, "M002_Hair", g_hair, gb_hair)
setup_groom(face_h, "M002_Beard", g_beard, gb_beard)
setup_groom(face_h, "M002_Mustache", g_mustache, gb_mustache)

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp)
print("SUCCESS: BP_ThirdPersonCharacter updated with m_002, compiled and saved!")

# Verify final subobjects
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    name = unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d)
    print(f"  Comp: {name} ({type(obj).__name__ if obj else None})")
