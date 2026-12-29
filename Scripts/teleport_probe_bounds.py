import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

labels = [
    "SC_SM_KreuzChemnitz_OSM_GE132",
    "SM_Strassen_Fahrbahn_v6",
    "CRO_NWO_Roads_Overlay",
    "CRO_ChemnitzWest_Roads",
    "SM_Chemnitz_Sued_Roads_Actor",
    "CRO_LeipzigSued_Roads",
    "SM_A72_Ext_Road_00",
    "SM_A72_Ext_Road_01",
    "SM_A72_Ext_Road_02",
    "SM_A72_Ext_Road_03",
    "SM_A72_Ext_Road_04",
    "SC_SM_LeipzigerStr_OSM_GE132",
    "GE118_LeipzigerStr_Asphalt_Ribbon",
    "LM_Voelkerschlachtdenkmal",
    "SC_PlayerStart_Salzstrasse37",
    "BP_Auto_Salzstrasse37",
    "BP_SektorC_Offroad_Salzstrasse37",
]

acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
for lab in labels:
    a = acts.get(lab)
    if not a:
        print("MISSING", lab)
        continue
    origin, extent = a.get_actor_bounds(False)
    loc = a.get_actor_location()
    mesh = ""
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        sm = smc.static_mesh if smc else None
        mesh = sm.get_path_name() if sm else "NONE"
        col = smc.get_collision_enabled() if smc else None
        print("BOUNDS", lab, "mesh", mesh, "col", col)
    print("  loc", round(loc.x,1), round(loc.y,1), round(loc.z,1),
          "origin", round(origin.x,1), round(origin.y,1), round(origin.z,1),
          "ext", round(extent.x,1), round(extent.y,1), round(extent.z,1),
          "min", round(origin.x-extent.x,1), round(origin.y-extent.y,1), round(origin.z-extent.z,1),
          "max", round(origin.x+extent.x,1), round(origin.y+extent.y,1), round(origin.z+extent.z,1))

print("---IMC KEYS---")
for path in [
    "/Game/Input/IMC_Default",
    "/Game/Input/IMC_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_Default",
    "/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook",
    "/Game/VehicleTemplate/Input/IMC_SteeringWheel",
]:
    imc = unreal.EditorAssetLibrary.load_asset(path)
    if not imc:
        print("MISSING", path)
        continue
    keys = []
    try:
        dkm = imc.get_editor_property("default_key_mappings")
        mappings = dkm.get_editor_property("mappings") if dkm else []
    except Exception as e:
        print(path, "default_key_mappings fail", e)
        mappings = []
        try:
            mappings = imc.get_editor_property("mappings")
        except Exception:
            pass
    for m in mappings or []:
        try:
            k = m.get_editor_property("key")
            keys.append(str(k))
        except Exception as e:
            keys.append("ERR:"+str(e))
    print(path, keys)
    m_hit = [k for k in keys if k.endswith("M") or k == "M" or "Keys.M" in k or k.endswith(".M")]
    print("  M_MATCH", m_hit)
