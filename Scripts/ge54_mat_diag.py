
import unreal

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
w = les.get_editor_world()

targets = [
    "SM_Gebaeude_v6_Daecher", "SM_Gebaeude_v6_Fassaden_Sockel",
    "SM_Gebaeude_v6_Details_Rinnen", "SM_Gebaeude_v6_Glas",
    "SM_Landmark_Schlossschule", "SM_Landmark_Netto",
    "SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6", "SM_Strassen_Markierungen_v6"
]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    lbl = a.get_actor_label()
    smc = a.static_mesh_component
    if not smc or not smc.static_mesh: continue
    sm_name = smc.static_mesh.get_name()
    if sm_name in targets or lbl in targets:
        mats = []
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            par = m.get_base_material().get_path_name() if m else None
            mats.append(f"{i}:{m.get_name() if m else None}->{par.split('/')[-1] if par else None}")
        print(f"ACTOR {lbl} ({sm_name}): {len(mats)} mats | " + ", ".join(mats[:8]) + (" ..." if len(mats)>8 else ""))

# Landscape material
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Landscape):
    lm = a.get_editor_property("landscape_material")
    print("LANDSCAPE:", a.get_actor_label(), "MAT:", lm.get_path_name() if lm else None)

# Check 03_Vegetation actors / HISMs / ISMCs
veg_meshes = {}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    fp = str(a.get_folder_path())
    if "Vegetation" in fp or "Foliage" in fp or "Baum" in a.get_actor_label() or "PCG" in a.get_actor_label():
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if comps:
            for c in comps:
                sm = c.static_mesh.get_path_name() if c.static_mesh else None
                cnt = c.get_instance_count()
                veg_meshes[f"{a.get_actor_label()}|{sm}"] = veg_meshes.get(f"{a.get_actor_label()}|{sm}", 0) + cnt
        else:
            print("VEG_ACTOR_NO_ISMC:", a.get_actor_label(), a.get_class().get_name(), "folder:", fp)
print("VEG_ISMC_SUMMARY:")
for k, v in sorted(veg_meshes.items()):
    print(f"  {v:6d}x  {k}")

# Check Winter foliage assets
for d in ["/Game/SektorC/Foliage/Winter", "/Game/SektorC/Foliage/Sommer", "/Game/SektorC/Materials/Textures"]:
    if eal.does_directory_exist(d):
        lst = eal.list_assets(d, recursive=True, include_folder=False)
        print(f"DIR {d}: {len(lst)} assets")
        for x in sorted(lst)[:20]:
            print("  ", x)

