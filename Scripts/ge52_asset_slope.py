
import unreal

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world() or les.get_game_world()

targets = {
    "SM_Gebaeude_v6_Daecher": 54.0,
    "SM_Gebaeude_v6_Fassaden_Sockel": 52.0,
    "SM_Landmark_Schlossschule": 54.0,
    "SM_Strassen_Buergersteige_v6": 52.0,
}

done = set()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    smc = a.static_mesh_component
    if not smc or not smc.static_mesh: continue
    sm = smc.static_mesh
    name = sm.get_name()
    if name in targets and name not in done:
        deg = targets[name]
        sm.modify()
        bs = sm.get_editor_property("body_setup")
        if bs:
            bs.modify()
            wso = unreal.WalkableSlopeOverride()
            wso.walkable_slope_behavior = unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE
            wso.walkable_slope_angle = deg
            try:
                bs.set_editor_property("walkable_slope_override", wso)
                print(f"ASSET BodySetup WalkableSlopeOverride set on {name} -> {deg} deg")
            except Exception as e:
                print(f"WARN {name} bs.walkable_slope_override: {e}")
        # Verify final asset state
        ns = sm.get_editor_property("nanite_settings")
        ctf = bs.get_editor_property("collision_trace_flag") if bs else None
        print(f"  VERIFY {name}: Nanite={ns.enabled}, CTF={ctf}, NumMats={smc.get_num_materials()}")
        done.add(name)
