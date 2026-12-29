
import unreal

print("=== NIAGARA FUNCTIONS / LIBRARIES / EXT / PYTHON ===")
for name in sorted(dir(unreal)):
    if "Niagara" in name and any(k in name for k in ["Ext", "Library", "Python", "Util", "Script", "Subsystem", "Factory", "Editor", "System", "Emitter"]):
        cls = getattr(unreal, name)
        methods = [m for m in dir(cls) if not m.startswith("_") and callable(getattr(cls, m, None))]
        # filter out standard UObject methods
        std = {"cast","get_class","get_default_object","get_editor_property","get_editor_property_names","get_fname","get_full_name","get_name","get_outer","get_outermost","get_package","get_path_name","get_typed_outer","get_world","is_package_external","modify","rename","set_editor_properties","set_editor_property","static_class","call_method"}
        own = [m for m in methods if m not in std]
        if own and len(own) <= 60:
            print(f"  {name}: {own}")
        elif own:
            print(f"  {name} ({len(own)} methods): {own[:35]} ...")

print("\n=== MPC_DayNight PARAMS ===")
mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
if mpc:
    for sp in mpc.get_editor_property("scalar_parameters"):
        print("  Scalar:", sp.get_editor_property("parameter_name"), "=", sp.get_editor_property("default_value"))
    for vp in mpc.get_editor_property("vector_parameters"):
        print("  Vector:", vp.get_editor_property("parameter_name"), "=", vp.get_editor_property("default_value"))

print("\n=== DayNightManager ATTRS ===")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if "DayNight" in a.get_actor_label():
        print("  Actor:", a.get_actor_label(), a.get_class().get_name())
        for p in ["time_of_day_hours", "b_pause_cycle", "current_night_factor"]:
            try:
                print(f"    {p} =", a.get_editor_property(p))
            except Exception as e:
                print(f"    {p} err:", e)
        dn_methods = [m for m in dir(a) if any(k in m.lower() for k in ["time", "update", "night", "sun", "mpc", "apply"])]
        print("    methods:", dn_methods)

