
import unreal, time

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()

if les.is_in_play_in_editor():
    print("Ending PIE...")
    les.editor_request_end_play()
    for _ in range(30):
        time.sleep(0.2)
        if not les.is_in_play_in_editor():
            break
print("IN_PIE:", les.is_in_play_in_editor())

world = ues.get_editor_world()
print("WORLD:", world.get_path_name() if world else None)
if world:
    ws = world.get_world_settings()
    gm = ws.get_editor_property("default_game_mode")
    print("WORLD_GAMEMODE:", gm.get_path_name() if gm else None)
    if gm:
        cdo = unreal.get_default_object(gm)
        dpc = cdo.get_editor_property("default_pawn_class")
        print("DEFAULT_PAWN_CLASS:", dpc.get_path_name() if dpc else None)

print("\n=== BP_ThirdPersonCharacter ===")
bp_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
bp = eas.load_asset(bp_path)
print("Loaded BP:", bp)
if bp:
    gen_cls = bp.generated_class()
    cdo = unreal.get_default_object(gen_cls)
    mesh = cdo.get_editor_property("mesh")
    sm = mesh.get_editor_property("skeletal_mesh_asset")
    ac = mesh.get_editor_property("anim_class")
    print("  Mesh:", sm.get_path_name() if sm else None)
    print("  Skeleton:", sm.get_editor_property("skeleton").get_path_name() if sm else None)
    print("  AnimClass:", ac.get_path_name() if ac else None)
    print("  RelLoc:", mesh.get_editor_property("relative_location"))
    print("  RelRot:", mesh.get_editor_property("relative_rotation"))
    mc = cdo.get_editor_property("character_movement")
    print("  MaxWalkSpeed:", mc.get_editor_property("max_walk_speed"))
    print("  JumpZVelocity:", mc.get_editor_property("jump_z_velocity"))
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
        name = unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d)
        print(f"  Comp: {name} ({type(obj).__name__ if obj else None})")

print("\n=== Mannequins Assets ===")
for a in sorted(ar.get_assets_by_path("/Game/Characters", recursive=True), key=lambda x: str(x.package_name)):
    c = str(a.asset_class_path.asset_name)
    p = str(a.package_name)
    if c in ("AnimBlueprint", "SkeletalMesh", "Skeleton", "IKRigDefinition", "IKRetargeter"):
        print(f"  [{c}] {p}")

print("\n=== CitySampleCrowd Male NormalWeight Meshes & Materials ===")
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Male/NormalWeight", recursive=True), key=lambda x: str(x.package_name)):
    c = str(a.asset_class_path.asset_name)
    p = str(a.package_name)
    if c in ("SkeletalMesh", "MaterialInstanceConstant"):
        print(f"  [{c}] {p}")

print("\n=== CitySampleCrowd Male Body / Shared Meshes ===")
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Male", recursive=True), key=lambda x: str(x.package_name)):
    c = str(a.asset_class_path.asset_name)
    p = str(a.package_name)
    if c == "SkeletalMesh" and ("body" in p.lower() or "m_002" in p.lower() or "shoes" in p.lower() or "pants" in p.lower() or "jeans" in p.lower()):
        print(f"  [{c}] {p}")

print("\n=== Inspect IK Retargeters & RTG_metahuman_base_skel_AnimBP ===")
for p in [
    "/Game/MetaHumans/Common/Common/RTG_metahuman",
    "/Game/MetaHumans/Common/Common/Rigs/RTG_UEFN_to_Metahuman_nrw",
    "/Game/MetaHumans/Common/Common/IK_metahuman",
    "/Game/MetaHumans/Common/Common/Rigs/IK_Metahuman_Retarget",
    "/Game/MetaHumans/Common/Common/RTG_metahuman_base_skel_AnimBP",
]:
    obj = eas.load_asset(p)
    print(f"  {p} -> {type(obj).__name__ if obj else None}")
    if isinstance(obj, unreal.IKRetargeter):
        try:
            src = obj.get_editor_property("source_ik_rig_asset")
            tgt = obj.get_editor_property("target_ik_rig_asset")
            print(f"    src={src.get_path_name() if src else None}, tgt={tgt.get_path_name() if tgt else None}")
        except Exception as e:
            print("    props err:", e)
    elif isinstance(obj, unreal.IKRigDefinition):
        try:
            pm = obj.get_editor_property("preview_skeletal_mesh")
            print(f"    preview_mesh={pm.get_path_name() if pm else None}")
        except Exception as e:
            print("    props err:", e)
    elif isinstance(obj, unreal.AnimBlueprint):
        try:
            ts = obj.get_editor_property("target_skeleton")
            print(f"    target_skeleton={ts.get_path_name() if ts else None}")
        except Exception as e:
            print("    props err:", e)
