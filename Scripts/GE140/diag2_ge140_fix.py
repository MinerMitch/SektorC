
import unreal

eas = unreal.EditorAssetLibrary

print("=== 4. Check RTG_Mannequin_to_CrowdBase_GE140 Op settings ===")
rtg = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Rig/RTG_Mannequin_to_CrowdBase_GE140")
if rtg:
    rctrl = unreal.IKRetargeterController.get_controller(rtg)
    for i in range(rctrl.get_num_retarget_ops()):
        nm = rctrl.get_op_name(i)
        oc = rctrl.get_op_controller(i)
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

print("\n=== 6. Check M002_ABP_Unarmed vs ABP_Unarmed AnimGraph / Variables ===")
for p in ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed"]:
    abp = eas.load_asset(p)
    if abp:
        cdo = unreal.get_default_object(abp.generated_class())
        print(f"  ABP {p}: parent={abp.get_editor_property('parent_class')}")
        for attr in dir(cdo):
            if any(k in attr.lower() for k in ["speed", "walk", "run", "fall", "jump", "move", "dir", "vel", "accel", "ground"]):
                if not attr.startswith("_"):
                    try:
                        val = cdo.get_editor_property(attr)
                        print(f"    {attr} = {val}")
                    except Exception:
                        pass

print("\n=== 7. Check CitySampleCrowd Male MTN_Set animations (native SK_Base anims!) ===")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Anims/Loco/MTN_Set", recursive=True), key=lambda x: str(x.package_name)):
    print(f"  [{a.asset_class_path.asset_name}] {a.package_name}")

print("\n=== 8. Check M002_MM_Idle & M002_MF_Unarmed_Walk_Fwd & M002_MF_Unarmed_Jog_Fwd durations & root motion ===")
for ap in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_MM_Idle",
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_MF_Unarmed_Walk_Fwd",
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_MF_Unarmed_Jog_Fwd",
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_MM_Jump",
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_MM_Fall_Loop",
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_MM_Land",
]:
    seq = eas.load_asset(ap)
    if seq:
        print(f"  {seq.get_name()}: len={seq.get_play_length():.2f}s, rate_scale={seq.get_editor_property('rate_scale')}, root_motion={seq.get_editor_property('enable_root_motion')}")
