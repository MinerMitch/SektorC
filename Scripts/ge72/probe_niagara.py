
import unreal

print("=== NIAGARA CLASSES ===")
niagara_attrs = [a for a in dir(unreal) if "Niagara" in a]
print(f"Total Niagara attrs in unreal: {len(niagara_attrs)}")
print("Sample:", [a for a in niagara_attrs if any(k in a for k in ["System", "Emitter", "Actor", "Component", "Python", "Script", "Factory", "FunctionLibrary", "Editor", "Graph", "Renderer"])][:60])

ar = unreal.AssetRegistryHelpers.get_asset_registry()
print("\n=== NIAGARA TEMPLATES ===")
niagara_assets = ar.get_assets_by_path("/Niagara", recursive=True)
print(f"Total /Niagara assets: {len(niagara_assets)}")
for ad in niagara_assets:
    cls = str(ad.asset_class_path.asset_name)
    path = str(ad.package_name)
    if cls in ("NiagaraSystem", "NiagaraEmitter") and ("Template" in path or "Default" in path or "Snow" in path or "Hanging" in path or "Fountain" in path or "Sprite" in path):
        print(f"  [{cls}] {path}")

print("\n=== EXISTING SNOW / VFX / MPC ASSETS IN /Game ===")
game_assets = ar.get_assets_by_path("/Game", recursive=True)
for ad in game_assets:
    path = str(ad.package_name)
    if any(k in path.lower() for k in ["mpc_daynight", "schnee", "snow", "vfx"]):
        print(f"  [{ad.asset_class_path.asset_name}] {path}")

print("\n=== SNOW ACTORS IN CURRENT MAP ===")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = sub.get_all_level_actors()
print(f"Total level actors: {len(actors)}")
for a in actors:
    lbl = a.get_actor_label()
    tags = [str(t) for t in a.tags]
    if any(k in lbl.lower() for k in ["schnee", "snow", "niagara", "daynight"]) or "SC_PlayerSnowfall" in tags:
        loc = a.get_actor_location()
        print(f"  {lbl} | class={a.get_class().get_name()} | loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) | tags={tags} | hidden_game={a.is_hidden_ed()} | hidden_ig={a.get_editor_property('hidden')}")

