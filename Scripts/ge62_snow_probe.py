
import unreal, json
EAL = unreal.EditorAssetLibrary
all_mats = sorted([a for a in EAL.list_assets("/Game/SektorC/Materials", recursive=True) if "Snow" in a or "Schnee" in a or "Winter" in a])
print("SNOW_MATS_START")
print(json.dumps(all_mats, indent=2))
print("SNOW_MATS_END")

