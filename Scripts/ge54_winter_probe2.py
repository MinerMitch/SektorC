
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
w = les.get_editor_world()

# Find exact paths of M_Gebaeude_v6_PBR, M_Landmark_PBR, M_Strassen_v6_PBR from actors
seen = set()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    smc = a.static_mesh_component
    if not smc or not smc.static_mesh: continue
    nm = smc.static_mesh.get_name()
    if nm in ["SM_Gebaeude_v6_Daecher", "SM_Landmark_Schlossschule", "SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6"]:
        m0 = smc.get_material(0)
        if m0:
            bm = m0.get_base_material()
            p = bm.get_path_name()
            if p not in seen:
                seen.add(p)
                print(f"MASTER {p}:")
                print("  scalar:", list(mel.get_scalar_parameter_names(bm)))
                print("  vector:", list(mel.get_vector_parameter_names(bm)))
                print("  tex   :", list(mel.get_texture_parameter_names(bm)))

# Check Winter vs Sommer foliage SMs (materials & simple collision count)
print("WINTER_SM:")
for a in sorted(eal.list_assets("/Game/SektorC/Foliage/Winter", recursive=True)):
    if "/SM_" in a:
        sm = unreal.load_asset(a)
        n_col = sm_sub.get_simple_collision_count(sm)
        mats = [sm.get_material(i).get_name() for i in range(8) if sm.get_material(i)]
        print(f"  {sm.get_name():34s} | simple_col={n_col} | mats={mats}")

print("SOMMER_SM_USED:")
for name in ["SM_Baum_Birke_Sommer", "SM_Baum_Jung_Klein_Sommer", "SM_Baum_Laub_Gross_Sommer", "SM_Baum_Laub_Schlank_Sommer", "SM_Baum_Nadel_Fichte_Sommer", "SM_Gebuesch_Niedrig_Sommer"]:
    sm = unreal.load_asset(f"/Game/SektorC/Foliage/Sommer/{name}")
    if sm:
        n_col = sm_sub.get_simple_collision_count(sm)
        mats = [sm.get_material(i).get_name() for i in range(8) if sm.get_material(i)]
        print(f"  {name:34s} | simple_col={n_col} | mats={mats}")

# Check GE-51 trunk collision script to see how collisions were set on Sommer trees!
print("SC_PCG_Schlossberg_Gras:")
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "SC_PCG_Schlossberg_Gras":
        print("  class:", a.get_class().get_name(), "hidden:", a.is_hidden_ed())
        for c in a.get_components_by_class(unreal.ActorComponent):
            print("   comp:", c.get_name(), c.get_class().get_name())

