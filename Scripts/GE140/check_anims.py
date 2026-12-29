
import unreal

eas = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()

print("=== Assets in /Game/SektorC/PlayerCharacter_GE140 ===")
for a in sorted(ar.get_assets_by_path("/Game/SektorC/PlayerCharacter_GE140", recursive=True), key=lambda x: str(x.package_name)):
    print(f"  [{a.asset_class_path.asset_name}] {a.package_name}")

# Check if we can duplicate ABP_Unarmed and retarget its skeleton, OR inspect RunBatchRetarget inputs
print("\n=== IKRetargetBatchOperationInputs properties ===")
inp = unreal.IKRetargetBatchOperationInputs()
for attr in dir(inp):
    if not attr.startswith("_"):
        print(" ", attr)
