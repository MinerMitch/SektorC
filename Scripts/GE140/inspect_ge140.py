
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.EditorAssetLibrary

world = ues.get_editor_world()
print("WORLD:", world.get_path_name() if world else None)
print("IN_PIE:", les.is_in_play_in_editor())

if world:
    ws = world.get_world_settings()
    gm = ws.get_editor_property("default_game_mode")
    print("WORLD_GAMEMODE:", gm.get_path_name() if gm else None)
    if gm:
        cdo = unreal.get_default_object(gm)
        dpc = cdo.get_editor_property("default_pawn_class")
        pcc = cdo.get_editor_property("player_controller_class")
        print("DEFAULT_PAWN_CLASS:", dpc.get_path_name() if dpc else None)
        print("PLAYER_CONTROLLER_CLASS:", pcc.get_path_name() if pcc else None)

# Check GameMapsSettings
gms = unreal.get_default_object(unreal.GameMapsSettings)
try:
    print("GLOBAL_DEFAULT_GM:", gms.get_editor_property("global_default_game_mode"))
except Exception as e:
    print("GLOBAL_DEFAULT_GM err:", e)

# Search assets
ar = unreal.AssetRegistryHelpers.get_asset_registry()

def list_assets(path, filter_str=None):
    assets = ar.get_assets_by_path(path, recursive=True)
    out = []
    for a in assets:
        p = str(a.package_name)
        c = str(a.asset_class_path.asset_name)
        if filter_str is None or filter_str.lower() in p.lower() or filter_str.lower() in c.lower():
            out.append((c, p))
    return sorted(out)

print("\n=== CitySampleCrowd m_002 / Outfit / Shared ===")
crowd_assets = list_assets("/Game/CitySampleCrowd")
print("Total CitySampleCrowd assets:", len(crowd_assets))
for c, p in crowd_assets:
    if any(k in p.lower() for k in ["m_002", "m_med", "turtleneck", "ik_", "rtg_", "abp_", "metahuman_base_skel", "blueprint", "bp_"]):
        print(f"  [{c}] {p}")

print("\n=== Project IK Rigs & Retargeters ===")
all_game = ar.get_assets_by_path("/Game", recursive=True)
for a in all_game:
    c = str(a.asset_class_path.asset_name)
    p = str(a.package_name)
    if c in ("IKRigDefinition", "IKRetargeter", "AnimBlueprint") or "retarget" in p.lower() or "bp_thirdperson" in p.lower() or "gamemode" in p.lower():
        if not p.startswith("/Game/Megascans") and not p.startswith("/Game/Fab"):
            print(f"  [{c}] {p}")

print("\n=== Inspect BP_ThirdPersonCharacter ===")
bp_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
if eas.does_asset_exist(bp_path):
    bp = eas.load_asset(bp_path)
    gen_cls = bp.generated_class()
    cdo = unreal.get_default_object(gen_cls)
    print("BP_ThirdPersonCharacter CDO:", cdo)
    # Check movement component
    mc = cdo.get_editor_property("character_movement")
    if mc:
        print("  MaxWalkSpeed:", mc.get_editor_property("max_walk_speed"))
        print("  MaxWalkSpeedCrouched:", mc.get_editor_property("max_walk_speed_crouched"))
        print("  JumpZVelocity:", mc.get_editor_property("jump_z_velocity"))
        nav = mc.get_editor_property("nav_agent_props")
        print("  CanCrouch:", nav.get_editor_property("can_crouch"))
    mesh = cdo.get_editor_property("mesh")
    if mesh:
        sm = mesh.get_editor_property("skeletal_mesh_asset")
        ac = mesh.get_editor_property("anim_class")
        print("  Mesh:", sm.get_path_name() if sm else None)
        print("  AnimClass:", ac.get_path_name() if ac else None)
        print("  RelLoc:", mesh.get_editor_property("relative_location"))
        print("  RelRot:", mesh.get_editor_property("relative_rotation"))
    # SubobjectDataSubsystem to list components
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    print("  Subobjects:")
    for h in handles:
        d = sds.k2_find_subobject_data_from_handle(h)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
        name = unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d)
        print(f"    {name} -> {type(obj).__name__ if obj else None}")
else:
    print("BP_ThirdPersonCharacter not found at", bp_path)

print("\n=== Check Input Actions ===")
for c, p in list_assets("/Game/ThirdPerson/Input"):
    print(f"  [{c}] {p}")
