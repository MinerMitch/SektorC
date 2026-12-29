
import unreal, json
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for a in actors:
    cls = a.get_class().get_name()
    if "Landscape" in cls or a.get_actor_label() in ["SM_Strassen_Buergersteige_v6", "SM_Strassen_Fahrbahn_v6", "SM_Gebaeude_v6_Fassaden_Sockel"]:
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        scl = a.get_actor_scale3d()
        b = a.get_actor_bounds(False)
        print(f"ACTOR {a.get_actor_label()} ({cls}): loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) rot=({rot.pitch:.1f},{rot.yaw:.1f},{rot.roll:.1f}) scl=({scl.x:.2f},{scl.y:.2f},{scl.z:.2f}) bounds_orig=({b[0].x:.1f},{b[0].y:.1f},{b[0].z:.1f}) ext=({b[1].x:.1f},{b[1].y:.1f},{b[1].z:.1f})")

# Also check all material slots on SM_Gebaeude_v6_Fassaden_Sockel
for a in actors:
    if a.get_actor_label() == "SM_Gebaeude_v6_Fassaden_Sockel":
        smc = a.static_mesh_component
        sm = smc.static_mesh
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            sn = str(sm.static_materials[i].material_slot_name)
            print(f"  BLDG_SLOT {i}: {sn} -> {m.get_path_name() if m else None}")

