
import unreal

mel = unreal.MaterialEditingLibrary

def dump_master(path):
    mat = unreal.load_asset(path)
    print(f"=== MASTER: {path} ===")
    for pn in ["MP_BASE_COLOR", "MP_METALLIC", "MP_SPECULAR", "MP_ROUGHNESS", "MP_NORMAL", "MP_AMBIENT_OCCLUSION", "MP_WORLD_POSITION_OFFSET"]:
        mp = getattr(unreal.MaterialProperty, pn, None)
        if mp is not None:
            n = mel.get_material_property_input_node(mat, mp)
            o = mel.get_material_property_input_node_output_name(mat, mp)
            print(f"  {pn}: {n.get_name() if n else None} ({type(n).__name__ if n else ''}) -> '{o}'")
    print("  Scalars:", [str(x) for x in mel.get_scalar_parameter_names(mat)])
    print("  Vectors:", [str(x) for x in mel.get_vector_parameter_names(mat)])
    print("  Textures:", [str(x) for x in mel.get_texture_parameter_names(mat)])
    print("  NumExpr:", mel.get_num_material_expressions(mat))

dump_master("/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR")
dump_master("/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_Markierung")

print("\n=== MI_Strassen_v6_* ===")
for name in [
    "MI_Strassen_v6_Asphalt_Haupt",
    "MI_Strassen_v6_Asphalt_Neben",
    "MI_Strassen_v6_Bordstein_Granit",
    "MI_Strassen_v6_Buergersteig",
    "MI_Strassen_v6_Gleise",
    "MI_Strassen_v6_Kopfsteinpflaster",
    "MI_Strassen_v6_Parkweg",
]:
    mi = unreal.load_asset(f"/Game/SektorC/Map/Strassen_v6/Materials/{name}")
    if mi:
        sc = {str(p.parameter_info.name): round(p.parameter_value, 3) for p in mi.scalar_parameter_values}
        print(f"  {name}: {sc}")

print("\n=== STREET MESH DENSITY ===")
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for sm_path in [
    "/Game/SektorC/Map/Strassen_v6/SM_Strassen_Fahrbahn_v6",
    "/Game/SektorC/Map/Strassen_v6/SM_Strassen_Buergersteige_v6",
]:
    sm = unreal.load_asset(sm_path)
    if sm:
        nv = sm_sub.get_number_verts(sm, 0)
        b = sm.get_bounds()
        print(f"  {sm.get_name()}: verts={nv}, boxExtent=({b.box_extent.x:.0f},{b.box_extent.y:.0f},{b.box_extent.z:.0f})")
