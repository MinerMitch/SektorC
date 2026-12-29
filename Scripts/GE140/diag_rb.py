
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = unreal.get_default_object(bp.generated_class())
mc = cdo.get_editor_property("character_movement")
print("=== BP_ThirdPersonCharacter CDO ===")
print("  use_controller_rotation_yaw:", cdo.get_editor_property("use_controller_rotation_yaw"))
print("  orient_rotation_to_movement:", mc.get_editor_property("orient_rotation_to_movement"))
print("  use_controller_desired_rotation:", mc.get_editor_property("use_controller_desired_rotation"))
print("  rotation_rate:", mc.get_editor_property("rotation_rate"))
print("  max_walk_speed:", mc.get_editor_property("max_walk_speed"))
print("  max_acceleration:", mc.get_editor_property("max_acceleration"))
print("  braking_deceleration_walking:", mc.get_editor_property("braking_deceleration_walking"))

# Check SCS CharMoveComp template too!
print("\n=== SCS Components ===")
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.CharacterMovementComponent):
        print(f"  SCS {nm}: orient={obj.get_editor_property('orient_rotation_to_movement')}, rot_rate={obj.get_editor_property('rotation_rate')}, max_spd={obj.get_editor_property('max_walk_speed')}")
    elif isinstance(obj, unreal.SkeletalMeshComponent):
        sm = obj.get_editor_property("skeletal_mesh_asset")
        ac = obj.get_editor_property("anim_class")
        print(f"  SCS {nm}: mesh={sm.get_name() if sm else None}, anim={ac.get_path_name() if ac else None}")
    elif isinstance(obj, unreal.GroomComponent):
        ga = obj.get_editor_property("groom_asset")
        ba = obj.get_editor_property("binding_asset")
        print(f"  SCS {nm}: groom={ga.get_name() if ga else None}, binding={ba.get_name() if ba else None}")

# Check BlendSpace grid_samples (triangulation!)
print("\n=== BlendSpace grid_samples check ===")
for bsp in [
    "/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run",
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_BS_Idle_Walk_Run",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_BS_Idle_Walk_Run",
]:
    bs = eas.load_asset(bsp)
    if bs:
        sd = bs.get_editor_property("sample_data")
        bpars = bs.get_editor_property("blend_parameters")
        print(f"  {bsp}: samples={len(sd)}, speed_axis=({bpars[1].get_editor_property('min')}..{bpars[1].get_editor_property('max')}, grid={bpars[1].get_editor_property('grid_num')})")
