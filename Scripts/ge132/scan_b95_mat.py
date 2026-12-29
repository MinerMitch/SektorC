import unreal, json

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()

keys = ("b95", "ge116", "ge117", "ge118", "ge126", "ge129", "ge130", "ge131", "autobahn", "kreuz", "a4", "a72", "leipzig")
print("=== ALL B95/GE116-131/AUTOBAHN STATIC MESH ACTORS ===")
for a in sorted(actors, key=lambda x: x.get_actor_label()):
    if not isinstance(a, unreal.StaticMeshActor): continue
    lbl = a.get_actor_label()
    smc = a.static_mesh_component
    sm_path = smc.static_mesh.get_path_name() if (smc and smc.static_mesh) else ""
    low = (lbl + " " + sm_path).lower()
    if any(k in low for k in ("schild", "sign", "lamp", "laterne", "busstop", "crosswalk", "tree", "bush", "house", "haus", "bldg", "gebaeude", "parked", "car", "guardrail", "overpass", "gantry", "bruecke_ueberfuehrung")):
        continue
    if any(k in low for k in keys):
        org, ext = a.get_actor_bounds(False)
        mats = []
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            mats.append(m.get_name() if m else "None")
        print(f"  {lbl:50s} | H={int(a.is_hidden_ed())} | x=[{org.x-ext.x:8.0f}..{org.x+ext.x:8.0f}] y=[{org.y-ext.y:8.0f}..{org.y+ext.y:8.0f}] z=[{org.z-ext.z:5.0f}..{org.z+ext.z:5.0f}] | {sm_path.split('/')[-1].split('.')[0]} | {mats}")

print("=== INSPECT A72 MATERIAL ===")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for ad in ar.get_assets_by_path("/Game", recursive=True):
    name = str(ad.asset_name)
    if name in ("M_Asphalt_A72_Autobahn_GE113", "M_A72_Markierung_Weiss", "M_Asphalt_Chemnitz_Medium_GE113", "M_B95_Asphalt_4Lane_GE116", "M_Chemnitz_Asphalt_Haupt", "M_Bridge_Concrete_PBR", "M_A72_Guardrail_PBR", "M_A72_Median_PBR"):
        m = ad.get_asset()
        ts = None
        try:
            ts = m.get_editor_property("two_sided")
        except Exception:
            pass
        print(f"  {name:35s} | {m.get_class().get_name():24s} | TwoSided={ts} | {ad.package_name}")
