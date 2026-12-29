# -*- coding: utf-8 -*-
r"""
Sektor C - UE 5.9 Setup-Skript (idempotent)
Im Editor: Tools -> Execute Python Script... -> D:\SektorC\Scripts\setup_sektor_c.py
Trockentest ohne Unreal:  python setup_sektor_c.py --dry-run

Schritte: Level L_Schlossberg, Licht/Atmosphaere, Karte v5 (3 FBX), Requisiten v4 (HISM),
12 Baumtypen (alle Jahreszeiten) + Vegetation (HISM), Texturen, Landscape-Masken, Speichern.
"""
import os, sys, csv, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # D:\SektorC
ASSETS = os.path.join(ROOT, "Assets")
SEASON = "Sommer"   # Sommer | Fruehling | Winter  (Jahreszeit der platzierten Baeume)

KARTE_DIR = os.path.join(ASSETS, "02_Karte_v5_ohne_Boden", "export", "kategorien")
KARTE_FBX = [("01_gebaeude_v5.fbx", "SM_Karte_v5_Gebaeude"),
             ("02_wasser_v5.fbx", "SM_Karte_v5_Wasser"),
             ("03_strassen_wege_gleise_v5.fbx", "SM_Karte_v5_Strassen_Wege_Gleise")]
PROPS_DIR = os.path.join(ASSETS, "04_Requisiten_v4", "meshes")
PROPS_CSV = os.path.join(ASSETS, "04_Requisiten_v4", "platzierung_ue5_koordinaten.csv")
TREES_DIR = os.path.join(ASSETS, "03_Baeume_12_Typen", "meshes")
SEASONS = ["Sommer", "Fruehling", "Winter"]
VEG_CSV = os.path.join(ASSETS, "01_Landscape_und_Setup", "02_Vegetation_Instanzen", "baeume_instanzen_ue5.csv")
TEX_DIRS = [(os.path.join(ASSETS, "05_Materialien_Masken_Winter", "01_Materialien", "texturen"), "/Game/SektorC/Materials/Textures/Standard"),
            (os.path.join(ASSETS, "05_Materialien_Masken_Winter", "01_Materialien", "texturen_winter"), "/Game/SektorC/Materials/Textures/Winter")]
MASK_DIR = os.path.join(ASSETS, "05_Materialien_Masken_Winter", "02_Landscape_Masken")
HEIGHTMAP = os.path.join(ASSETS, "01_Landscape_und_Setup", "01_Landscape", "schlossberg_heightmap_1009.png")

LEVEL = "/Game/SektorC/Maps/L_Schlossberg"
GP_ENV, GP_PROPS, GP_FOL = "/Game/SektorC/Environment", "/Game/SektorC/Props", "/Game/SektorC/Foliage"
GP_MASKS = "/Game/SektorC/Landscape/Masks"
# PlayerStart: Schlossteichinsel (OSM way 164866191), Gelaende 3,735 m -> 373,5 cm + 150 cm Sicherheitsabstand
PLAYER_START = (-3104.0, 26860.0, 523.5)
P = "[Sektor C]"


def fnum(s):
    s = (s or "").strip().replace(",", ".")
    return float(s) if s else None


def veg_mesh_name(typ):
    base = typ[:-7] if typ.endswith("_Winter") else typ
    return "%s_%s" % (base, SEASON)


def read_props():
    with open(PROPS_CSV, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    out = {}
    for r in rows:
        sx = fnum(r.get("skalierung_laenge")) or 1.0
        t = (fnum(r["ue_x_cm"]), fnum(r["ue_y_cm"]), fnum(r["ue_z_cm"]), fnum(r["ue_yaw_deg"]) or 0.0, sx)
        out.setdefault(r["mesh"].strip(), []).append(t)
    return out


def read_veg():
    out = {}
    if not os.path.exists(VEG_CSV):
        return out
    with open(VEG_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            t = (float(r["ue_x_cm"]), float(r["ue_y_cm"]), float(r["ue_z_cm"]),
                 float(r["roll_deg"]), float(r["pitch_deg"]), float(r["yaw_deg"]),
                 float(r["scale_xy"]), float(r["scale_z"]))
            out.setdefault(veg_mesh_name(r["typ"].strip()), []).append(t)
    return out


def plan():
    p = {"missing": []}
    p["karte"] = [(os.path.join(KARTE_DIR, f), n) for f, n in KARTE_FBX]
    p["props_fbx"] = sorted(glob.glob(os.path.join(PROPS_DIR, "*.fbx")))
    p["props"] = read_props()
    p["trees_fbx"] = {s: sorted(glob.glob(os.path.join(TREES_DIR, s, "*.fbx"))) for s in SEASONS}
    p["veg"] = read_veg()
    p["tex"] = [(sorted(glob.glob(os.path.join(d, "*.png"))), gp) for d, gp in TEX_DIRS]
    p["masks"] = sorted(glob.glob(os.path.join(MASK_DIR, "LM_*_1009.png")))
    for f, _ in p["karte"]:
        if not os.path.isfile(f): p["missing"].append(f)
    prop_names = {os.path.splitext(os.path.basename(f))[0] for f in p["props_fbx"]}
    for m in p["props"]:
        if m not in prop_names: p["missing"].append("Requisiten-Mesh fehlt: " + m)
    tree_names = {os.path.splitext(os.path.basename(f))[0] for f in p["trees_fbx"][SEASON]}
    for m in p["veg"]:
        if m not in tree_names: p["missing"].append("Baum-Mesh fehlt: " + m)
    for f in [PROPS_CSV, VEG_CSV, HEIGHTMAP]:
        if not os.path.isfile(f): p["missing"].append(f)
    return p


def summary(p):
    n_tex = sum(len(t) for t, _ in p["tex"])
    lines = [
        "Karten-FBX: %d" % sum(os.path.isfile(f) for f, _ in p["karte"]),
        "Requisiten-FBX: %d, Typen in CSV: %d, Instanzen: %d" % (len(p["props_fbx"]), len(p["props"]), sum(len(v) for v in p["props"].values())),
        "Baum-FBX: %s (gesamt %d)" % (", ".join("%s=%d" % (s, len(v)) for s, v in p["trees_fbx"].items()), sum(len(v) for v in p["trees_fbx"].values())),
        "Baum-Typen platziert (%s): %d, Instanzen: %d" % (SEASON, len(p["veg"]), sum(len(v) for v in p["veg"].values())),
        "Texturen: %d (%s)" % (n_tex, ", ".join("%s=%d" % (gp.split("/")[-1], len(t)) for t, gp in p["tex"])),
        "Landscape-Masken: %d" % len(p["masks"]),
        "Fehlend: %d" % len(p["missing"]),
    ]
    return lines + ["  FEHLT: " + m for m in p["missing"]]


LANDSCAPE_HINT = """Landscape manuell (Landscape Mode -> Manage -> New -> Import from File):
  Datei: %s
  Section Size 63x63 Quads, Sections/Component 1x1, Components 16x16, Overall 1009x1009
  Location X=-68040  Y=-68040  Z=2000   Rotation 0/0/0   Scale X=135  Y=135  Z=12.5
  Layer-Masken danach aus /Game/SektorC/Landscape/Masks bzw. %s""" % (HEIGHTMAP, MASK_DIR)


# ---------------------------------------------------------------- Unreal-Teil
def run_unreal():
    import unreal
    log = lambda m: unreal.log("%s %s" % (P, m))
    p = plan()
    for l in summary(p): log(l)
    if p["missing"]:
        unreal.log_error(P + " Abbruch: fehlende Dateien, siehe oben.")
        return
    eal = unreal.EditorAssetLibrary
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    stats = {}

    def fbx_options():
        o = unreal.FbxImportUI()
        o.set_editor_property("import_mesh", True)
        o.set_editor_property("import_as_skeletal", False)
        o.set_editor_property("import_animations", False)
        o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
        o.set_editor_property("import_materials", True)
        o.set_editor_property("import_textures", True)
        sm = o.static_mesh_import_data
        sm.set_editor_property("combine_meshes", True)
        sm.set_editor_property("auto_generate_collision", True)
        sm.set_editor_property("generate_lightmap_u_vs", True)
        return o

    def task(file, dest, name=None, options=None):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", file)
        t.set_editor_property("destination_path", dest)
        if name: t.set_editor_property("destination_name", name)
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", True)
        if options: t.set_editor_property("options", options)
        return t

    def import_tasks(tasks, label):
        if not tasks: return 0
        tools.import_asset_tasks(tasks)
        n = sum(1 for t in tasks if t.get_editor_property("imported_object_paths"))
        log("%s: %d/%d importiert" % (label, n, len(tasks)))
        return n

    def load_mesh(path):
        a = eal.load_asset(path)
        return a if isinstance(a, unreal.StaticMesh) else None

    def clear_folder(folder):
        for a in eas.get_all_level_actors():
            if str(a.get_folder_path()) == folder:
                eas.destroy_actor(a)

    def find_label(label):
        for a in eas.get_all_level_actors():
            if a.get_actor_label() == label: return a
        return None

    def hism_actor(label, folder, mesh, transforms):
        actor = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        actor.set_actor_label(label)
        actor.set_folder_path(folder)
        comp = None
        try:
            sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
            root = sds.k2_gather_subobject_data_for_instance(actor)[0]
            params = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.HierarchicalInstancedStaticMeshComponent, blueprint_context=None)
            h, fail = sds.add_new_subobject(params)
            lib = unreal.SubobjectDataBlueprintFunctionLibrary
            comp = lib.get_object(lib.get_data(h))
        except Exception as e:
            unreal.log_warning("%s Subobject-API fehlgeschlagen (%s), nutze add_component_by_class" % (P, e))
        if comp is None:
            comp = actor.add_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent, False, unreal.Transform(), False)
            actor.set_editor_property("root_component", comp)
        comp.set_static_mesh(mesh)
        comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        comp.add_instances(transforms, False, True)
        return len(transforms)

    with unreal.ScopedSlowTask(8, "Sektor C Setup") as st:
        st.make_dialog(True)

        st.enter_progress_frame(1, "Level L_Schlossberg")
        if eal.does_asset_exist(LEVEL):
            les.load_level(LEVEL)
        else:
            try:
                ok = les.new_level(LEVEL, False)
            except TypeError:
                ok = les.new_level(LEVEL)
            if not ok: unreal.log_error(P + " new_level fehlgeschlagen")
        log("Level aktiv: " + LEVEL)

        st.enter_progress_frame(1, "Licht & Atmosphaere")
        def ensure(cls, label, loc=(0, 0, 0), rot=(0, 0, 0)):
            a = find_label(label)
            if a: return a, False
            a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
            a.set_actor_label(label); a.set_folder_path("00_Licht_Atmosphaere")
            return a, True
        sun, new = ensure(unreal.DirectionalLight, "SC_Sonne", (0, 0, 5000), (0, -35, -40))
        if new:
            c = sun.light_component
            c.set_editor_property("atmosphere_sun_light", True)
            c.set_editor_property("intensity", 6.0)
            c.set_light_color(unreal.LinearColor(0.86, 0.90, 1.0, 1.0))
        sky, new = ensure(unreal.SkyLight, "SC_SkyLight", (0, 0, 5000))
        if new:
            c = sky.light_component
            c.set_editor_property("real_time_capture", True)
            c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            c.set_editor_property("intensity", 0.8)
        ensure(unreal.SkyAtmosphere, "SC_SkyAtmosphere")
        fog, new = ensure(unreal.ExponentialHeightFog, "SC_Stadtdunst", (0, 0, 0))
        if new:
            c = fog.component
            c.set_editor_property("fog_density", 0.025)
            c.set_editor_property("fog_height_falloff", 0.3)
            c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.42, 0.45, 0.5, 1.0))
            try: c.set_editor_property("volumetric_fog", True)
            except Exception: pass
        ensure(unreal.VolumetricCloud, "SC_Wolken")
        ensure(unreal.PlayerStart, "SC_PlayerStart_Schlossteichinsel", PLAYER_START)

        st.enter_progress_frame(1, "Karte v5")
        stats["karte"] = import_tasks([task(f, GP_ENV, n, fbx_options()) for f, n in p["karte"]], "Karte v5")
        clear_folder("01_Karte_v5")
        for _, n in p["karte"]:
            m = load_mesh("%s/%s" % (GP_ENV, n))
            if not m: unreal.log_warning(P + " Mesh fehlt nach Import: " + n); continue
            a = eas.spawn_actor_from_object(m, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
            a.set_actor_label(n); a.set_folder_path("01_Karte_v5")
            a.set_actor_scale3d(unreal.Vector(1, 1, 1))

        st.enter_progress_frame(1, "Requisiten v4")
        stats["props_fbx"] = import_tasks([task(f, GP_PROPS, None, fbx_options()) for f in p["props_fbx"]], "Requisiten")
        clear_folder("02_Requisiten_v4")
        n = 0
        for name, rows in sorted(p["props"].items()):
            m = load_mesh("%s/%s" % (GP_PROPS, name))
            if not m: unreal.log_warning(P + " Requisit fehlt: " + name); continue
            tr = [unreal.Transform(location=unreal.Vector(x, y, z), rotation=unreal.Rotator(roll=0, pitch=0, yaw=yaw), scale=unreal.Vector(sx, 1, 1))
                  for x, y, z, yaw, sx in rows]
            n += hism_actor("HISM_" + name, "02_Requisiten_v4", m, tr)
        stats["props_inst"] = n

        st.enter_progress_frame(1, "Baeume")
        tt = []
        for s, files in p["trees_fbx"].items():
            tt += [task(f, "%s/%s" % (GP_FOL, s), None, fbx_options()) for f in files]
        stats["trees_fbx"] = import_tasks(tt, "Baeume")
        clear_folder("03_Vegetation")
        n = 0
        for name, rows in sorted(p["veg"].items()):
            m = load_mesh("%s/%s/%s" % (GP_FOL, SEASON, name))
            if not m: unreal.log_warning(P + " Baum fehlt: " + name); continue
            tr = [unreal.Transform(location=unreal.Vector(x, y, z), rotation=unreal.Rotator(roll=ro, pitch=pi, yaw=ya), scale=unreal.Vector(sxy, sxy, sz))
                  for x, y, z, ro, pi, ya, sxy, sz in rows]
            n += hism_actor("HISM_" + name, "03_Vegetation", m, tr)
        stats["veg_inst"] = n

        st.enter_progress_frame(1, "Texturen")
        tt = []
        for files, gp in p["tex"]:
            tt += [task(f, gp) for f in files]
        stats["tex"] = import_tasks(tt, "Texturen")

        st.enter_progress_frame(1, "Landscape-Masken")
        mt = [task(f, GP_MASKS) for f in p["masks"]]
        stats["masks"] = import_tasks(mt, "Masken")
        for t in mt:
            for op in t.get_editor_property("imported_object_paths"):
                tex = eal.load_asset(op)
                if isinstance(tex, unreal.Texture2D):
                    tex.set_editor_property("srgb", False)
                    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
                    eal.save_loaded_asset(tex)

        st.enter_progress_frame(1, "Speichern")
        eal.save_directory("/Game/SektorC", only_if_is_dirty=False, recursive=True)
        les.save_current_level()

    log("================ FERTIG ================")
    for k, v in stats.items(): log("%s: %s" % (k, v))
    for l in LANDSCAPE_HINT.splitlines(): log(l)


if __name__ == "__main__":
    if "--dry-run" in sys.argv:
        pl = plan()
        print("DRY-RUN gegen " + ASSETS)
        for l in summary(pl): print(l)
        print(LANDSCAPE_HINT)
        sys.exit(1 if pl["missing"] else 0)
    run_unreal()
