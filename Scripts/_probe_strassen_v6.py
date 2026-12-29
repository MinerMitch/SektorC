import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
actors = eas.get_all_level_actors()
print("TOTAL_ACTORS:", len(actors))
for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    if any(k in lbl.lower() for k in ["strass", "karte", "landscape", "ampel", "laterne", "auto", "gleis", "weg"]):
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        scl = a.get_actor_scale3d()
        orig, ext = a.get_actor_bounds(False)
        extra = ""
        if cls == "StaticMeshActor":
            smc = a.static_mesh_component
            sm = smc.static_mesh if smc else None
            extra = f" mesh={sm.get_path_name() if sm else None}"
            if smc:
                mats = [m.get_name() if m else None for m in smc.get_materials()]
                extra += f" mats={mats}"
        print(f"ACTOR: {lbl} ({cls}) loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) rot=({rot.roll:.1f},{rot.pitch:.1f},{rot.yaw:.1f}) scl=({scl.x:.2f},{scl.y:.2f},{scl.z:.2f}) bounds_z=({orig.z-ext.z:.1f}..{orig.z+ext.z:.1f}){extra}")

print("--- MATERIALS IN /Game/SektorC/Materials ---")
assets = eal.list_assets("/Game/SektorC/Materials", recursive=True)
for p in sorted(assets):
    if any(k in p.lower() for k in ["asphalt", "road", "strass", "pave", "cobble", "pflaster", "concrete", "beton", "granit", "stone", "stein", "gravel", "kies", "weg", "sidewalk", "gehweg", "mark", "pbr_real"]):
        print("  ASSET:", p)
