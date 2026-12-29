
import unreal

eas = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()

print("=== Check /Game/Characters/Mannequins (all assets) ===")
for a in sorted(ar.get_assets_by_path("/Game/Characters", recursive=True), key=lambda x: str(x.package_name)):
    c = str(a.asset_class_path.asset_name)
    p = str(a.package_name)
    if c not in ("Texture2D", "MaterialInstanceConstant", "Material"):
        print(f"  [{c}] {p}")

print("\n=== Check CitySampleCrowd Shared/Rig & Blueprints ===")
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Shared/Rig", recursive=True), key=lambda x: str(x.package_name)):
    print(f"  [{a.asset_class_path.asset_name}] {a.package_name}")

print("\n=== Check BP_CrowdCharacter components ===")
bp = eas.load_asset("/Game/CitySampleCrowd/Blueprints/BP_CrowdCharacter")
if bp:
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
        name = unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d)
        print(f"  {name} -> {type(obj).__name__ if obj else None}")

print("\n=== Check m_002 Hair folder completely ===")
for a in sorted(ar.get_assets_by_path("/Game/CitySampleCrowd/Character/Male/m_002", recursive=True), key=lambda x: str(x.package_name)):
    c = str(a.asset_class_path.asset_name)
    if c in ("GroomAsset", "SkeletalMesh", "MaterialInstanceConstant"):
        print(f"  [{c}] {a.package_name}")

print("\n=== Check Compatible Skeletons on metahuman_base_skel & SK_Base & SK_Mannequin ===")
for sk_path in [
    "/Game/Characters/Mannequins/Meshes/SK_Mannequin",
    "/Game/CitySampleCrowd/Character/Shared/Rig/metahuman_base_skel",
    "/Game/CitySampleCrowd/Character/Shared/Rig/SK_Base",
    "/Game/CitySampleCrowd/Character/Shared/Rig/Face_Archetype_Skeleton",
    "/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel",
]:
    sk = eas.load_asset(sk_path)
    if sk:
        try:
            comp = sk.get_editor_property("compatible_skeletons")
        except Exception as e:
            comp = f"err:{e}"
        print(f"  {sk_path} -> compatible={comp}")

print("\n=== Check m_tal_nrw_base ===")
m_base = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
if m_base:
    print("  m_tal_nrw_base skel:", m_base.get_editor_property("skeleton").get_path_name())

print("\n=== Check existing IK Rigs / Retargeters in Engine / Plugins ===")
for base in ["/Engine", "/IKRig", "/MetaHuman"]:
    try:
        for a in ar.get_assets_by_path(base, recursive=True):
            c = str(a.asset_class_path.asset_name)
            if c in ("IKRigDefinition", "IKRetargeter"):
                print(f"  [{c}] {a.package_name}")
    except Exception:
        pass
