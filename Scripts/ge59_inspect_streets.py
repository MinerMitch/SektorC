
import unreal

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

# Find all materials/instances matching strassen in /Game/SektorC
all_assets = eal.list_assets("/Game/SektorC", recursive=True, include_folder=False)
strassen_mats = [a for a in sorted(all_assets) if "strassen" in a.lower() and ("/m_" in a.lower() or "/mi_" in a.lower() or "material" in a.lower())]
print("STRASSEN_MATS:", len(strassen_mats))
for a in strassen_mats:
    print(" ", a)

# Check actors in level with strassen in name or SM_Strassen
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()
used_mats = {}
for a in actors:
    lbl = a.get_actor_label()
    if "strassen" in lbl.lower() and "laterne" not in lbl.lower():
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc and smc.static_mesh:
            sm = smc.static_mesh
            nv = sm.get_num_vertices(0) if hasattr(sm, "get_num_vertices") else -1
            print(f"ACTOR: {lbl} | SM: {sm.get_path_name()} | Slots: {smc.get_num_materials()}")
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                if m:
                    p = m.get_path_name()
                    used_mats[p] = used_mats.get(p, 0) + 1

print("\nUSED STREET MATERIALS:")
for p, cnt in sorted(used_mats.items()):
    print(f"  [{cnt}x] {p}")
    m = unreal.load_asset(p.split(".")[0])
    if isinstance(m, unreal.MaterialInstanceConstant):
        par = m.parent.get_path_name() if m.parent else "None"
        scalars = {str(sp.parameter_info.name): round(sp.parameter_value, 3) for sp in m.scalar_parameter_values}
        print(f"      Parent: {par}")
        print(f"      Scalars: {scalars}")
