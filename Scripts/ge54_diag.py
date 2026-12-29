
import unreal, json

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
in_pie = bool(les.get_game_world())
w = les.get_editor_world()
print("IN_PIE:", in_pie, "WORLD:", w.get_name() if w else None)

# 1. List key environment/lighting/landscape/pcg/foliage actors
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
print("TOTAL_ACTORS:", len(actors))
env_hits = []
for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if any(k in cls for k in ["Light", "Sky", "Fog", "Cloud", "PostProcess", "Landscape", "PCG", "Foliage", "Niagara", "Particle", "Exponential"]):
        env_hits.append(f"{lbl} ({cls})")
    elif any(k in lbl for k in ["SC_", "PPV_", "Gebaeude", "Strassen", "Landmark", "Wasser", "Vegetation", "PCG", "Gras"]):
        env_hits.append(f"{lbl} ({cls})")
print("ENV_ACTORS:", len(env_hits))
for h in sorted(env_hits)[:80]:
    print("  ", h)

# 2. Check assets in /Game/SektorC/Materials, Foliage, VFX
for path in ["/Game/SektorC/Materials", "/Game/SektorC/Foliage", "/Game/SektorC/VFX"]:
    if eal.does_directory_exist(path):
        assets = eal.list_assets(path, recursive=True, include_folder=False)
        print(f"DIR {path}: {len(assets)} assets")
        for a in sorted(assets)[:45]:
            print("  ", a)
    else:
        print(f"DIR {path}: DOES NOT EXIST")

# 3. Check Niagara system templates in /Niagara or /Engine
ar = unreal.AssetRegistryHelpers.get_asset_registry()
niag = ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Niagara", "NiagaraSystem"))
print(f"NIAGARA_SYSTEMS_FOUND: {len(niag)}")
for x in niag[:25]:
    print("  ", x.package_name)

