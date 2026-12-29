import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
vol = [a for a in EAS.get_all_level_actors() if a.get_actor_label() == "SC_PCG_Schlossberg_Gras"][0]
pcg_comp = vol.get_editor_property("pcg_component")
methods = [m for m in dir(pcg_comp) if not m.startswith("_") and callable(getattr(pcg_comp, m, None))]
print("PCGComponent CALLABLE methods:", [m for m in methods if any(k in m.lower() for k in ["gen", "clean", "dirty", "refresh", "graph", "build", "exec", "trig", "run", "notify"])])
print("PCGComponent generated?", pcg_comp.get_editor_property("generated"))
# Call generate_local or generate or refresh_pcg_runtime_component
if hasattr(pcg_comp, "cleanup_local"):
    pcg_comp.cleanup_local(True)
pcg_comp.dirty_generated()
if hasattr(pcg_comp, "refresh_pcg_runtime_component"):
    pcg_comp.refresh_pcg_runtime_component()
print("PCGSubsystems:", [n for n in dir(unreal) if "PCG" in n and ("Sub" in n or "Lib" in n or "Util" in n or "Editor" in n)])
