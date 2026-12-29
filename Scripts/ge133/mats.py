import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
labels = ["CRO_ChemnitzWest_Roads","SC_SM_KreuzChemnitz_OSM_GE132","SC_SM_A4_Complete_OSM_GE132","SC_SM_LeipzigerStr_OSM_GE132","SM_A4_West_Road","SM_A72_Ext_Road_00","CRO_NWO_Roads_Overlay","GE118_LeipzigerStr_Asphalt_Ribbon","SM_Strassen_Fahrbahn_v6","CRO_LeipzigSued_Roads"]
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lbl in labels:
    a = acts.get(lbl)
    if not a: print("MISSING", lbl); continue
    smc = a.static_mesh_component
    sm = smc.static_mesh
    mats = []
    for i in range(smc.get_num_materials()):
        m = smc.get_material(i)
        mats.append(m.get_name() if m else None)
    secs = []
    for i in range(len(mats)):
        try:
            secs.append(sm.get_num_triangles(0))
        except Exception as e:
            secs.append(str(e))
    print(lbl, sm.get_path_name(), "tris", sm.get_num_triangles(0), "mats", mats, "loc", a.get_actor_location(), "rot", a.get_actor_rotation(), "scale", a.get_actor_scale3d())
