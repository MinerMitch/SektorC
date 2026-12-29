
import unreal, json

actors = unreal.EditorLevelLibrary.get_all_level_actors()

print("=== WASSER / TEICH / FLUSS / PCG / DAYNIGHT ===")
for a in actors:
    lbl = a.get_actor_label()
    ll = lbl.lower()
    if any(k in ll for k in ["wasser", "teich", "fluss", "pcg", "daynight", "sm_gebaeude_nord", "sm_gelaende_nord", "sm_strassen_nord", "sm_landmark_hkw"]):
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        mats = []
        for c in comps:
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                mats.append((c.get_name(), i, m.get_path_name() if m else None))
        print(f"  {lbl} ({a.get_class().get_name()}, folder={a.get_folder_path()}) mats={mats[:12]}")

print("=== DAYNIGHT MANAGER PROPS ===")
for a in actors:
    if "daynight" in a.get_actor_label().lower():
        for p in dir(a):
            if any(k in p.lower() for k in ["season", "time", "hour", "sun", "winter", "sommer", "speed", "auto"]):
                try:
                    v = a.get_editor_property(p)
                    print(f"  {p} = {v}")
                except Exception:
                    pass

print("=== WETBASE MI PARAMS ===")
wet_mis = [
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Klinker_Rot_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Altrosa_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Creme_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Ocker_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Salbei_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Steingrau_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Terrakotta_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Weiss_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Sandstein_Kirche_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Sockel_Porphyr_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Sockel_Sandstein_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Netto_Putz_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Netto_Sockel_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Schule_Putz_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Schule_Rustika_WetBase",
    "/Game/SektorC/Materials/Winter_v2/MI_Schule_Sandstein_WetBase",
]
for mp in wet_mis:
    mi = unreal.EditorAssetLibrary.load_asset(mp)
    if not mi:
        continue
    vecs = [(str(v.parameter_info.name), [round(v.parameter_value.r,3), round(v.parameter_value.g,3), round(v.parameter_value.b,3)]) for v in mi.vector_parameter_values]
    scas = [(str(s.parameter_info.name), round(s.parameter_value,3)) for s in mi.scalar_parameter_values]
    texs = [(str(t.parameter_info.name), t.parameter_value.get_path_name() if t.parameter_value else None) for t in mi.texture_parameter_values]
    print(f"  {mp.split('/')[-1]}: vecs={vecs} scas={scas} texs={[(k, v.split('/')[-1] if v else None) for k,v in texs]}")

print("=== DACH WINTER MI PARAMS ===")
dach_mis = [
    "/Game/SektorC/Materials/Winter_v2/MI_Dach_Ziegel_Rot_Winter",
    "/Game/SektorC/Materials/Winter_v2/MI_Dach_Ziegel_Braun_Winter",
    "/Game/SektorC/Materials/Winter_v2/MI_Dach_Schiefer_Winter",
    "/Game/SektorC/Materials/Winter_v2/MI_Dach_Flach_Bitumen_Winter",
    "/Game/SektorC/Materials/Winter_v2/MI_Netto_Flachdach_Winter",
    "/Game/SektorC/Materials/Winter_v2/MI_Schule_Dach_Schiefer_Winter",
]
for mp in dach_mis:
    mi = unreal.EditorAssetLibrary.load_asset(mp)
    if not mi: continue
    vecs = [(str(v.parameter_info.name), [round(v.parameter_value.r,3), round(v.parameter_value.g,3), round(v.parameter_value.b,3)]) for v in mi.vector_parameter_values]
    scas = [(str(s.parameter_info.name), round(s.parameter_value,3)) for s in mi.scalar_parameter_values]
    print(f"  {mp.split('/')[-1]}: vecs={vecs} scas={scas}")
