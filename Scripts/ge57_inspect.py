import unreal

world = unreal.EditorLevelLibrary.get_editor_world()
print("WORLD:", world.get_path_name() if world else "None")

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()
print("TOTAL_ACTORS:", len(actors))

print("\n=== LIGHT / ATMOSPHERE ACTORS ===")
light_types = (
    unreal.DirectionalLight,
    unreal.SkyLight,
    unreal.SkyAtmosphere,
    unreal.ExponentialHeightFog,
    unreal.VolumetricCloud,
    unreal.PostProcessVolume,
    unreal.PointLight,
    unreal.SpotLight,
    unreal.RectLight,
)
for a in actors:
    if isinstance(a, light_types) or any(k in a.get_actor_label().lower() for k in ["light", "sun", "sky", "fog", "daynight", "moon", "cloud", "postprocess"]):
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        extra = ""
        if isinstance(a, unreal.DirectionalLight):
            c = a.light_component
            extra = f" intensity={c.intensity} mobility={c.mobility} atm_sun={c.get_editor_property('atmosphere_sun_light')} idx={c.get_editor_property('atmosphere_sun_light_index')} temp={c.temperature} use_temp={c.use_temperature}"
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            extra = f" intensity={c.intensity} mobility={c.mobility} rt_capture={c.real_time_capture}"
        elif isinstance(a, unreal.ExponentialHeightFog):
            c = a.component
            extra = f" density={c.fog_density} inscatter={c.fog_inscattering_luminance}"
        print(f"  {a.get_class().get_name()} | label={a.get_actor_label()} | folder={a.get_folder_path()} | loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) rot=({rot.pitch:.1f},{rot.yaw:.1f},{rot.roll:.1f}){extra}")

print("\n=== LAMP / REQUISITEN / PROP ACTORS ===")
lamp_keywords = ["laterne", "lamp", "requisit", "licht", "leucht", "street", "mast", "pole", "strassen"]
matched = []
for a in actors:
    lbl = a.get_actor_label()
    sm_path = ""
    mats = []
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        sm = smc.static_mesh if smc else None
        if sm:
            sm_path = sm.get_path_name()
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                mats.append(f"{i}:{m.get_name() if m else 'None'}")
    hay = (lbl + " " + sm_path + " " + " ".join(mats)).lower()
    if any(k in hay for k in lamp_keywords):
        loc = a.get_actor_location()
        matched.append((lbl, a.get_class().get_name(), sm_path, loc, mats))

print(f"MATCHED_COUNT: {len(matched)}")
for item in matched[:60]:
    lbl, cls, sm_path, loc, mats = item
    print(f"  {cls} | {lbl} | mesh={sm_path} | loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) | mats={mats[:8]}")

print("\n=== ASSET REGISTRY: LAMP / REQUISIT / MPC ===")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path("/Game/SektorC", recursive=True)
for ad in assets:
    p = str(ad.package_name)
    pl = p.lower()
    if any(k in pl for k in ["laterne", "lamp", "requisit", "licht", "leucht", "mpc", "daynight"]):
        print(f"  {ad.asset_class_path.asset_name} | {p}")
