
import unreal, json

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

# 1. Inspect slots on key map meshes & landmarks
actors = ea.get_all_level_actors()
for a in actors:
    lbl = a.get_actor_label()
    if any(k in lbl for k in ["Strassen", "Gebaeude", "Schlosskirche", "Salzstrasse", "Schule", "Netto", "Park", "Teich"]):
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        for c in comps:
            sm = c.static_mesh
            if not sm: continue
            slots = []
            slot_names = [str(s) for s in c.get_material_slot_names()]
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                slots.append((i, slot_names[i] if i < len(slot_names) else "", m.get_path_name() if m else "None"))
            print(f"ACTOR {lbl} ({sm.get_name()}): {len(slots)} slots")
            for s in slots:
                print("   ", s)

# 2. Check master material properties & defaults
for mp in [
    "/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/M_Gebaeude_v6_PBR",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/M_Landmark_PBR",
    "/Game/SektorC/Materials/M_Landscape_SektorC",
]:
    m = unreal.load_asset(mp)
    if not m:
        print("MISSING:", mp)
        continue
    print(f"MASTER {mp}: exprs={mel.get_num_material_expressions(m)}")
    for prop_name in ["MP_BASE_COLOR", "MP_ROUGHNESS", "MP_NORMAL", "MP_WORLD_POSITION_OFFSET", "MP_AMBIENT_OCCLUSION"]:
        prop = getattr(unreal.MaterialProperty, prop_name)
        node = mel.get_material_property_input_node(m, prop)
        print(f"   {prop_name} <- {node.get_class().get_name() if node else 'None'}")
    for sn in mel.get_scalar_parameter_names(m):
        print(f"   scalar {sn} = {mel.get_material_default_scalar_parameter_value(m, sn)}")
    for vn in mel.get_vector_parameter_names(m):
        v = mel.get_material_default_vector_parameter_value(m, vn)
        print(f"   vector {vn} = ({v.r:.2f}, {v.g:.2f}, {v.b:.2f}, {v.a:.2f})")
