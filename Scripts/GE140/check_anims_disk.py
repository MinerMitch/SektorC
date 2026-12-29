
import unreal

eas = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()

print("=== CitySampleCrowd MTN_Set animations ===")
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Anims/Loco/MTN_Set", recursive=True), key=lambda x: str(x.package_name)):
    print(f"  [{a.asset_class_path.asset_name}] {a.package_name}")

print("\n=== Check M002 retargeted anims ===")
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

print("\n=== Check raw bytes of BP_ThirdPersonCharacter.uasset for Hair/Binding strings ===")
raw = open(r"D:\SektorC\UnrealProject\SektorC\Content\ThirdPerson\Blueprints\BP_ThirdPersonCharacter.uasset", "rb").read()
for s in [b"Hair_S_Messy", b"Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Beard_S_Full", b"GB_m_002_nrw_FaceMesh_Mustache_L_Messy"]:
    print(f"  in .uasset: {s.decode()} -> {s in raw}")
