
import sys, os, argparse

# If invoked from external Python (outside UE), forward via run_ue_py.py
try:
    import unreal
    IN_UE = True
except ImportError:
    IN_UE = False

if not IN_UE:
    import subprocess
    parser = argparse.ArgumentParser(description="Switch L_Schlossberg between winter, fruehling, and sommer")
    parser.add_argument("--season", required=True, choices=["winter", "fruehling", "sommer"])
    parser.add_argument("--save", action="store_true", help="Save dirty packages after switching")
    args = parser.parse_args()
    ue_py = r"D:\Epic Games\UE_5.9\Engine\Binaries\ThirdParty\Python3\3.13\Win64\python.exe"
    runner = r"D:\SektorC\Scripts\run_ue_py.py"
    code = f"import sys; sys.path.insert(0, r'D:\\SektorC\\Scripts'); import importlib, switch_season; importlib.reload(switch_season); switch_season.apply_season('{args.season}', save={args.save})"
    sys.exit(subprocess.call([ue_py, runner, "-c", code]))

# ---------------- INSIDE UNREAL ENGINE ----------------
eal = unreal.EditorAssetLibrary

TREE_BASES = [
    "SM_Baum_Birke",
    "SM_Baum_Jung_Klein",
    "SM_Baum_Kastanie",
    "SM_Baum_Kiefer",
    "SM_Baum_Laub_Gross",
    "SM_Baum_Laub_Schlank",
    "SM_Baum_Linde",
    "SM_Baum_Nadel_Fichte",
    "SM_Baum_Obstbaum",
    "SM_Baum_Pappel",
    "SM_Baum_Weide",
    "SM_Gebuesch_Niedrig",
]

EXTRA_TREE_BASES = [
    "SM_Baum_Eiche",
    "SM_Baum_Ahorn",
    "SM_Baum_Ulme",
    "SM_Strauch_Hecke_Dicht",
]

SNOW_ACTOR_LABELS = {
    "SC_Niagara_Schneefall_Realistisch",
    "SC_Schneefall_Winter_Salzstrasse37",
    "SC_Schneefall_Winter_Schlossschule",
    "SC_Schneefall_Winter_Schlossberg",
    "SC_Schneefall_Winter_Promenade",
    "HISM_Schneewall_Bordstein",
    "HISM_NWO_SM_Schneewall_Bordstein_A",
    "HISM_NWO_SM_Schneewall_Bordstein_B",
    "SektorC_SnowTrackManager",
}

# Material mapping tables keyed by canonical winter asset name (without package prefix)
# Each entry -> (winter_path, fruehling_path, sommer_path)
MAT_MAP = {
    # Landscape & Water
    "MI_Landscape_Winter_v2": (
        "/Game/SektorC/Materials/Winter_v2/MI_Landscape_Winter_v2",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Landscape_Fruehling_v1",
        "/Game/SektorC/Materials/Sommer_v1/MI_Landscape_Sommer_v1",
    ),
    "M_Exp_Wasser_Winter": (
        "/Game/SektorC/Map/Erweiterung_NWO/Materials/M_Exp_Wasser_Winter",
        "/Game/SektorC/Materials/Sommer_v1/M_Wasser_Sommer_v1",
        "/Game/SektorC/Materials/Sommer_v1/M_Wasser_Sommer_v1",
    ),
    "MI_Water_SektorC": (
        "/Game/SektorC/Materials/Environment/MI_Water_SektorC",
        "/Game/SektorC/Materials/Sommer_v1/M_Wasser_Sommer_v1",
        "/Game/SektorC/Materials/Sommer_v1/M_Wasser_Sommer_v1",
    ),
    # Roads, Sidewalks, Curbs
    "MI_Fahrbahn_Haupt_Mafia2": (
        "/Game/SektorC/Materials/Winter_v2/MI_Fahrbahn_Haupt_Mafia2",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Fahrbahn_Haupt_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Fahrbahn_Haupt_Sommer",
    ),
    "MI_Fahrbahn_Neben_Mafia2": (
        "/Game/SektorC/Materials/Winter_v2/MI_Fahrbahn_Neben_Mafia2",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Fahrbahn_Neben_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Fahrbahn_Neben_Sommer",
    ),
    "MI_Fahrbahn_Kopfstein_Mafia2": (
        "/Game/SektorC/Materials/Winter_v2/MI_Fahrbahn_Kopfstein_Mafia2",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Fahrbahn_Kopfstein_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Fahrbahn_Kopfstein_Sommer",
    ),
    "MI_Buergersteig_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Buergersteig_Winter",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Buergersteig_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Buergersteig_Sommer",
    ),
    "M_Buergersteig_Winter": (
        "/Game/SektorC/Materials/Winter_v2/M_Buergersteig_Winter",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Buergersteig_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Buergersteig_Sommer",
    ),
    "MI_Bordstein_Granit_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Bordstein_Granit_Winter",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Bordstein_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Bordstein_Sommer",
    ),
    # Buildings (16 Kern + NWO master)
    "M_Gebaeude_Winter_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/M_Gebaeude_Winter_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/M_Gebaeude_Sommer_v1",
        "/Game/SektorC/Materials/Sommer_v1/M_Gebaeude_Sommer_v1",
    ),
    "MI_Geb6_Klinker_Rot_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Klinker_Rot_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Klinker_Rot_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Klinker_Rot_Sommer",
    ),
    "MI_Geb6_Putz_Altrosa_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Altrosa_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Altrosa_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Altrosa_Sommer",
    ),
    "MI_Geb6_Putz_Creme_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Creme_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Creme_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Creme_Sommer",
    ),
    "MI_Geb6_Putz_Ocker_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Ocker_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Ocker_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Ocker_Sommer",
    ),
    "MI_Geb6_Putz_Salbei_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Salbei_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Salbei_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Salbei_Sommer",
    ),
    "MI_Geb6_Putz_Steingrau_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Steingrau_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Steingrau_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Steingrau_Sommer",
    ),
    "MI_Geb6_Putz_Terrakotta_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Terrakotta_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Terrakotta_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Terrakotta_Sommer",
    ),
    "MI_Geb6_Putz_Weiss_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Putz_Weiss_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Weiss_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Putz_Weiss_Sommer",
    ),
    "MI_Geb6_Sandstein_Kirche_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Sandstein_Kirche_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sandstein_Kirche_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sandstein_Kirche_Sommer",
    ),
    "MI_Geb6_Sockel_Porphyr_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Sockel_Porphyr_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sockel_Porphyr_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sockel_Porphyr_Sommer",
    ),
    "MI_Geb6_Sockel_Sandstein_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Geb6_Sockel_Sandstein_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sockel_Sandstein_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sockel_Sandstein_Sommer",
    ),
    "MI_Netto_Putz_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Netto_Putz_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Netto_Putz_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Netto_Putz_Sommer",
    ),
    "MI_Netto_Sockel_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Netto_Sockel_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Netto_Sockel_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Netto_Sockel_Sommer",
    ),
    "MI_Schule_Putz_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Schule_Putz_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Putz_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Putz_Sommer",
    ),
    "MI_Schule_Rustika_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Schule_Rustika_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Rustika_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Rustika_Sommer",
    ),
    "MI_Schule_Sandstein_WetBase": (
        "/Game/SektorC/Materials/Winter_v2/MI_Schule_Sandstein_WetBase",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Sandstein_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Sandstein_Sommer",
    ),
    # Roofs
    "M_Dach_Winter_ThickSnow": (
        "/Game/SektorC/Materials/Winter_v2/M_Dach_Winter_ThickSnow",
        "/Game/SektorC/Materials/Sommer_v1/M_Dach_Sommer_v1",
        "/Game/SektorC/Materials/Sommer_v1/M_Dach_Sommer_v1",
    ),
    "MI_Dach_Ziegel_Rot_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Dach_Ziegel_Rot_Winter",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Ziegel_Rot_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Ziegel_Rot_Sommer",
    ),
    "MI_Dach_Ziegel_Braun_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Dach_Ziegel_Braun_Winter",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Ziegel_Braun_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Ziegel_Braun_Sommer",
    ),
    "MI_Dach_Schiefer_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Dach_Schiefer_Winter",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Schiefer_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Schiefer_Sommer",
    ),
    "MI_Dach_Flach_Bitumen_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Dach_Flach_Bitumen_Winter",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Flach_Bitumen_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Dach_Flach_Bitumen_Sommer",
    ),
    "MI_Netto_Flachdach_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Netto_Flachdach_Winter",
        "/Game/SektorC/Materials/Sommer_v1/MI_Netto_Flachdach_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Netto_Flachdach_Sommer",
    ),
    "MI_Schule_Dach_Schiefer_Winter": (
        "/Game/SektorC/Materials/Winter_v2/MI_Schule_Dach_Schiefer_Winter",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Dach_Schiefer_Sommer",
        "/Game/SektorC/Materials/Sommer_v1/MI_Schule_Dach_Schiefer_Sommer",
    ),
    # Windows (keep winter parallax for winter, clear summer glass for fruehling/sommer)
    "M_Fenster_InteriorParallax": (
        "/Game/SektorC/Materials/Winter_v2/M_Fenster_InteriorParallax",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
    ),
    "MI_Fenster_Wohnung_Parallax": (
        "/Game/SektorC/Materials/Winter_v2/MI_Fenster_Wohnung_Parallax",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
    ),
    "MI_Fenster_Schule_Parallax": (
        "/Game/SektorC/Materials/Winter_v2/MI_Fenster_Schule_Parallax",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
    ),
    "MI_Fenster_Netto_Schaufenster": (
        "/Game/SektorC/Materials/Winter_v2/MI_Fenster_Netto_Schaufenster",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
        "/Game/SektorC/Materials/Photoreal_v1/M_Fenster_Photoreal_v1",
    ),
    # Old PCG Grass
    "MI_PCG_Gras_Winter": (
        "/Game/SektorC/PCG/Materials/MI_PCG_Gras_Winter",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Gras_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Gras_Sommer",
    ),
    "MI_PCG_Wildkraut_Winter": (
        "/Game/SektorC/PCG/Materials/MI_PCG_Wildkraut_Winter",
        "/Game/SektorC/Materials/Fruehling_v1/MI_Gras_Wildblumen_Fruehling",
        "/Game/SektorC/Materials/Sommer_v1/MI_Gras_Wildblumen",
    ),
}

# Build reverse lookup: ANY asset short name (winter, fruehling, or sommer) -> canonical key
# Note: where Fruehling and Sommer share an asset (e.g. M_Wasser_Sommer_v1), we also handle actor-specific slots below!
REV_LOOKUP = {}
for k, triple in MAT_MAP.items():
    for path in triple:
        short = path.split("/")[-1]
        if short not in REV_LOOKUP:
            REV_LOOKUP[short] = k

LIGHTING = {
    "winter":    {"pitch": -15.6, "yaw": -84.5,  "sun_i": 3.4, "col": (211, 224, 249), "sky_i": 0.65, "fog": 0.0022, "bias": -0.25},
    "fruehling": {"pitch": -30.0, "yaw": -118.0, "sun_i": 3.6, "col": (255, 238, 214), "sky_i": 0.58, "fog": 0.00075, "bias": -0.30},
    "sommer":    {"pitch": -26.0, "yaw": -128.0, "sun_i": 4.0, "col": (255, 235, 206), "sky_i": 0.62, "fog": 0.00055, "bias": -0.35},
}

SEASON_IDX = {"winter": 0, "fruehling": 1, "sommer": 2}
SEASON_DIR = {"winter": "Winter", "fruehling": "Fruehling", "sommer": "Sommer"}

def _set_actor_visible(actor, visible):
    actor.set_actor_hidden_in_game(not visible)
    actor.set_is_temporarily_hidden_in_editor(not visible)
    for comp in actor.get_components_by_class(unreal.SceneComponent):
        try:
            comp.set_visibility(visible, True)
        except Exception:
            pass
        if isinstance(comp, unreal.NiagaraComponent):
            if visible:
                comp.activate(True)
            else:
                comp.deactivate()

def apply_season(season, save=False):
    season = season.lower().strip()
    if season not in SEASON_IDX:
        raise ValueError(f"Unknown season: {season}")
    sidx = SEASON_IDX[season]
    sdir = SEASON_DIR[season]

    mat_cache = {}
    def load_mat(path):
        if path not in mat_cache:
            mat_cache[path] = eal.load_asset(path)
        return mat_cache[path]

    act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = act_sub.get_all_level_actors()

    stats = {"landscape": 0, "trees": 0, "grass_actors": 0, "mat_slots": 0, "snow_actors": 0, "lights": 0}

    mi_gras_main = load_mat("/Game/SektorC/Materials/Fruehling_v1/MI_Gras_Fruehling" if season == "fruehling" else "/Game/SektorC/Materials/Sommer_v1/MI_Gras_Sommer")
    mi_gras_wild = load_mat("/Game/SektorC/Materials/Fruehling_v1/MI_Gras_Wildblumen_Fruehling" if season == "fruehling" else "/Game/SektorC/Materials/Sommer_v1/MI_Gras_Wildblumen")

    for a in actors:
        lbl = a.get_actor_label()
        cls = a.get_class().get_name()
        tags = [str(t) for t in a.tags]

        # 1. Landscape
        if lbl == "SC_Landscape_Schlossberg" or "Landscape" in cls:
            lmat = load_mat(MAT_MAP["MI_Landscape_Winter_v2"][sidx])
            if lmat:
                a.set_editor_property("landscape_material", lmat)
                stats["landscape"] += 1

        # 2. Snowfall & Snowbanks
        if lbl in SNOW_ACTOR_LABELS:
            _set_actor_visible(a, season == "winter")
            stats["snow_actors"] += 1
            continue

        # 3. 3D Meadow Grass
        if lbl.startswith("HISM_Gras_") or "Season_3D_Grass" in tags:
            _set_actor_visible(a, season != "winter")
            if season != "winter":
                for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
                    sm = hc.static_mesh
                    if sm and "wildblumen" in sm.get_name().lower():
                        hc.set_material(0, mi_gras_wild)
                    else:
                        hc.set_material(0, mi_gras_main)
            stats["grass_actors"] += 1
            continue

        # 4. Tree HISMs (Kern + NWO)
        for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            sm = hc.static_mesh
            if not sm:
                continue
            sm_name = sm.get_name()
            for base in TREE_BASES:
                if sm_name.startswith(base + "_"):
                    target_path = f"/Game/SektorC/Foliage/{sdir}/{base}_{sdir}"
                    new_sm = eal.load_asset(target_path)
                    if new_sm and new_sm != sm:
                        hc.set_static_mesh(new_sm)
                    stats["trees"] += 1
                    break
            else:
                for base in EXTRA_TREE_BASES:
                    if sm_name.startswith(base + "_"):
                        target_path = f"/Game/SektorC/Foliage/Season_Extra/{sdir}/{base}_{sdir}"
                        new_sm = eal.load_asset(target_path)
                        if new_sm and new_sm != sm:
                            hc.set_static_mesh(new_sm)
                        stats["trees"] += 1
                        break

        # 5. Lighting
        if lbl == "SC_Sonne" and cls == "DirectionalLight":
            cfg = LIGHTING[season]
            a.set_actor_rotation(unreal.Rotator(0.0, cfg["pitch"], cfg["yaw"]), False)
            lc = a.light_component
            lc.set_intensity(cfg["sun_i"])
            lc.set_light_color(unreal.LinearColor(cfg["col"][0]/255.0, cfg["col"][1]/255.0, cfg["col"][2]/255.0, 1.0))
            stats["lights"] += 1
        elif lbl == "SC_SkyLight" and cls == "SkyLight":
            a.light_component.set_intensity(LIGHTING[season]["sky_i"])
            stats["lights"] += 1
        elif lbl == "SC_Stadtdunst" and cls == "ExponentialHeightFog":
            a.component.set_fog_density(LIGHTING[season]["fog"])
            stats["lights"] += 1
        elif lbl == "PPV_Noir_SektorC" and cls == "PostProcessVolume":
            s = a.settings
            s.set_editor_property("override_auto_exposure_method", True)
            s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", -0.5)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 14.0)
            s.set_editor_property("override_auto_exposure_bias", True)
            s.set_editor_property("auto_exposure_bias", LIGHTING[season]["bias"])
            a.set_editor_property("settings", s)
        elif "DayNight" in lbl:
            a.set_editor_property("sun_max_intensity_lux", LIGHTING[season]["sun_i"])
            a.set_editor_property("sky_light_day_intensity", LIGHTING[season]["sky_i"])

        # 6. StaticMesh material swaps (Roads, Sidewalks, Curbs, Buildings, Roofs, Windows, Water, NWO Gelaende)
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if isinstance(c, unreal.HierarchicalInstancedStaticMeshComponent):
                continue
            n_mats = c.get_num_materials()
            for i in range(n_mats):
                # Explicit disambiguation for shared Wasser/Fenster/Buergersteig slots when returning to Winter
                if lbl == "SM_Karte_v5_Wasser" and i in (0, 1):
                    c.set_material(i, load_mat(MAT_MAP["MI_Water_SektorC"][sidx]))
                    stats["mat_slots"] += 1
                    continue
                if lbl.startswith("SM_Gelaende_") and i == 1:
                    c.set_material(i, load_mat(MAT_MAP["M_Exp_Wasser_Winter"][sidx]))
                    stats["mat_slots"] += 1
                    continue
                if lbl.startswith("SM_Strassen_") and lbl != "SM_Strassen_Fahrbahn_v6" and lbl != "SM_Strassen_Buergersteige_v6" and i == 0:
                    c.set_material(i, load_mat(MAT_MAP["M_Buergersteig_Winter"][sidx]))
                    stats["mat_slots"] += 1
                    continue
                if lbl == "SM_Strassen_Markierungen_v6":
                    continue
                if lbl == "SM_Gebaeude_v6_Glas" and i == 0:
                    c.set_material(i, load_mat(MAT_MAP["MI_Fenster_Wohnung_Parallax"][sidx]))
                    stats["mat_slots"] += 1
                    continue
                if lbl == "SM_Landmark_Schlossschule" and i == 4:
                    c.set_material(i, load_mat(MAT_MAP["MI_Fenster_Schule_Parallax"][sidx]))
                    stats["mat_slots"] += 1
                    continue
                if lbl == "SM_Landmark_Netto" and i == 9:
                    c.set_material(i, load_mat(MAT_MAP["MI_Fenster_Netto_Schaufenster"][sidx]))
                    stats["mat_slots"] += 1
                    continue
                if lbl.startswith("SM_Gebaeude_") and not lbl.startswith("SM_Gebaeude_v6") and i == 4:
                    c.set_material(i, load_mat(MAT_MAP["M_Fenster_InteriorParallax"][sidx]))
                    stats["mat_slots"] += 1
                    continue

                m = c.get_material(i)
                if not m:
                    continue
                mname = m.get_name()
                key = REV_LOOKUP.get(mname)
                if key:
                    target_m = load_mat(MAT_MAP[key][sidx])
                    if target_m and target_m != m:
                        c.set_material(i, target_m)
                    stats["mat_slots"] += 1

    print(f"SEASON_SWITCHED -> {season.upper()} | {stats}")
    if save:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
        dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        print(f"SAVED: dirty_content={len(dc)}, dirty_maps={len(dm)}")
    return stats



