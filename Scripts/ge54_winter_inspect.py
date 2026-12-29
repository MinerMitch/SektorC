
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world()

# 1. Inspect master materials & Landscape MI
def dump_mat(path):
    m = unreal.load_asset(path)
    if not m:
        print(f"MAT NOT FOUND: {path}")
        return
    cls = m.get_class().get_name()
    if isinstance(m, unreal.MaterialInstance):
        par = m.parent.get_path_name() if m.parent else None
        sp = [(p.parameter_info.name, p.parameter_value) for p in m.scalar_parameter_values]
        vp = [(p.parameter_info.name, (round(p.parameter_value.r,2), round(p.parameter_value.g,2), round(p.parameter_value.b,2))) for p in m.vector_parameter_values]
        tp = [(p.parameter_info.name, p.parameter_value.get_name() if p.parameter_value else None) for p in m.texture_parameter_values]
        print(f"MI {path} (parent={par}):\n  scalar={sp}\n  vector={vp}\n  tex={tp}")
    else:
        sp = mel.get_scalar_parameter_names(m)
        vp = mel.get_vector_parameter_names(m)
        tp = mel.get_texture_parameter_names(m)
        print(f"M {path}:\n  scalar={list(sp)}\n  vector={list(vp)}\n  tex={list(tp)}")

for p in [
    "/Game/SektorC/Materials/MI_Landscape_SektorC",
    "/Game/SektorC/Materials/M_Landscape_SektorC",
    "/Game/SektorC/Materials/Gebaeude_v6/M_Gebaeude_v6_PBR",
    "/Game/SektorC/Materials/Landmarks/M_Landmark_PBR",
    "/Game/SektorC/Materials/Strassen_v6/M_Strassen_v6_PBR",
]:
    dump_mat(p)

# Find actual paths of M_Gebaeude_v6_PBR, M_Landmark_PBR, M_Strassen_v6_PBR if not in above
for a in eal.list_assets("/Game/SektorC/Materials", recursive=True):
    if any(k in a for k in ["M_Gebaeude_v6_PBR", "M_Landmark_PBR", "M_Strassen_v6_PBR", "M_Landscape", "Snow", "Schnee", "Winter"]):
        print("  FOUND_MAT:", a)

# 2. Check all Winter foliage StaticMeshes & compare with Sommer HISM meshes
print("WINTER_FOLIAGE_SM:")
for a in sorted(eal.list_assets("/Game/SektorC/Foliage/Winter", recursive=True)):
    if "/SM_" in a:
        sm = unreal.load_asset(a)
        bs = sm.get_editor_property("body_setup") if sm else None
        agg = bs.get_editor_property("agg_geom") if bs else None
        n_prim = (len(agg.sphere_elems)+len(agg.box_elems)+len(agg.sphyl_elems)+len(agg.convex_elems)) if agg else 0
        print(f"  {a} | prims={n_prim}")

print("SOMMER_FOLIAGE_SM_COLL:")
for name in ["SM_Baum_Birke_Sommer", "SM_Baum_Jung_Klein_Sommer", "SM_Baum_Laub_Gross_Sommer", "SM_Baum_Laub_Schlank_Sommer", "SM_Baum_Nadel_Fichte_Sommer", "SM_Gebuesch_Niedrig_Sommer"]:
    sm = unreal.load_asset(f"/Game/SektorC/Foliage/Sommer/{name}")
    if sm:
        mats = [sm.get_material(i).get_path_name() for i in range(8) if sm.get_material(i)]
        bs = sm.get_editor_property("body_setup")
        agg = bs.get_editor_property("agg_geom") if bs else None
        n_prim = (len(agg.sphere_elems)+len(agg.box_elems)+len(agg.sphyl_elems)+len(agg.convex_elems)) if agg else 0
        print(f"  {name}: prims={n_prim}, mats={mats}")

# 3. Check current lighting actors
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lbl = a.get_actor_label()
    if lbl in ["SC_Sonne", "SC_SkyAtmosphere", "SC_SkyLight", "SC_Wolken", "SC_Stadtdunst", "PPV_Noir_SektorC", "SC_PCG_Schlossberg_Gras"]:
        print(f"ENV {lbl} ({a.get_class().get_name()}): rot={a.get_actor_rotation()}")

