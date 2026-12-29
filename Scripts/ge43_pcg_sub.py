import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
vol = [a for a in EAS.get_all_level_actors() if a.get_actor_label() == "SC_PCG_Schlossberg_Gras"][0]
pcg_comp = vol.get_editor_property("pcg_component")

print("PCG helpers:", [n for n in dir(unreal) if "PCG" in n and any(k in n for k in ["Sub", "Lib", "Util", "Edit", "Func", "Help"])])

# Try PCGComponent.generate via call_method or blueprint function
for m in ["Generate", "GenerateLocal", "Refresh"]:
    try:
        res = pcg_comp.call_method(m, (True,))
        print(f"call_method({m}, (True,)) -> {res}")
    except Exception as e:
        print(f"call_method({m}) err: {e}")

# Also check generation_trigger enum
print("generation_trigger:", pcg_comp.get_editor_property("generation_trigger"))
# Set to GenerateOnLoad or GenerateOnDemand and notify
pcg_comp.notify_properties_changed_from_blueprint()
