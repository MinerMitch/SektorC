
import unreal, inspect

ar = unreal.AssetRegistryHelpers.get_asset_registry()
eas = unreal.EditorAssetLibrary

print("=== IKRetargetBatchOperation.duplicate_and_retarget doc ===")
print(unreal.IKRetargetBatchOperation.duplicate_and_retarget.__doc__)

print("\n=== CitySampleCrowd Anims (first 40) ===")
anims = sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Anims", recursive=True), key=lambda x: str(x.package_name))
print("Total Crowd Anims:", len(anims))
for a in anims[:30]:
    print(f"  [{a.asset_class_path.asset_name}] {a.package_name}")

print("\n=== Check PlayerStart & Vehicles on Sachsenring in L_Schlossberg ===")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
for ps in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart):
    print(f"  PlayerStart: {ps.get_actor_label()} loc={ps.get_actor_location()} rot={ps.get_actor_rotation()}")
veh_cls = unreal.load_class(None, "/Script/ChaosVehicles.WheeledVehiclePawn")
if veh_cls:
    for v in unreal.GameplayStatics.get_all_actors_of_class(world, veh_cls):
        print(f"  Vehicle: {v.get_actor_label()} class={v.get_class().get_name()} loc={v.get_actor_location()}")

print("\n=== Check m_002 Groom Hair/Beard/Mustache materials & bindings ===")
for p in [
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_Messy",
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_CurlyFade",
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full",
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy",
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_Messy",
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full",
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy",
]:
    obj = eas.load_asset(p)
    print(f"  {p} -> {type(obj).__name__ if obj else None}")
