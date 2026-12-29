
import unreal, json

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
world = unreal.EditorLevelLibrary.get_editor_world()
print("WORLD:", world.get_path_name() if world else "NONE")

# 1. List all assets in /Game/SektorC/Materials
mats = eal.list_assets("/Game/SektorC/Materials", recursive=True, include_folder=False)
print("MATERIALS_COUNT:", len(mats))
for m in sorted(mats):
    if any(k in m.lower() for k in ["strassen", "landscape", "snow", "mpc", "daynight", "winter"]):
        print("  MAT:", m)

# 2. Inspect M_Strassen_v6_PBR
def inspect_material(path):
    mat = unreal.load_asset(path)
    if not mat:
        print("MISSING:", path)
        return
    print(f"\n=== MATERIAL {path} ({type(mat).__name__}) ===")
    if isinstance(mat, unreal.Material):
        for prop_name in ["MP_BASE_COLOR", "MP_METALLIC", "MP_SPECULAR", "MP_ROUGHNESS", "MP_EMISSIVE_COLOR", "MP_NORMAL", "MP_WORLD_POSITION_OFFSET", "MP_AMBIENT_OCCLUSION"]:
            mp = getattr(unreal.MaterialProperty, prop_name, None)
            if mp is not None:
                node = mel.get_material_property_input_node(mat, mp)
                out_name = mel.get_material_property_input_node_output_name(mat, mp)
                print(f"  {prop_name}: {node.get_name() if node else 'None'} ({type(node).__name__ if node else ''}) -> {out_name}")
        # List parameters
        for fn_name in ["get_scalar_parameter_names", "get_vector_parameter_names", "get_texture_parameter_names"]:
            fn = getattr(mel, fn_name, None)
            if fn:
                print(f"  {fn_name}: {list(fn(mat))}")
        # Check expressions count
        try:
            num_expr = mel.get_num_material_expressions(mat)
            print(f"  num_expressions: {num_expr}")
        except Exception as e:
            print("  num_expr err:", e)
    elif isinstance(mat, unreal.MaterialInstanceConstant):
        print("  Parent:", mat.parent.get_path_name() if mat.parent else None)
        for sp in mat.scalar_parameter_values:
            print(f"  Scalar {sp.parameter_info.name} = {sp.parameter_value}")
        for vp in mat.vector_parameter_values:
            v = vp.parameter_value
            print(f"  Vector {vp.parameter_info.name} = ({v.r:.3f}, {v.g:.3f}, {v.b:.3f}, {v.a:.3f})")

inspect_material("/Game/SektorC/Materials/M_Strassen_v6_PBR")
for m in sorted(mats):
    if "mi_strassen_v6" in m.lower():
        inspect_material(m.split(".")[0])

inspect_material("/Game/SektorC/Materials/M_Landscape_SektorC")
inspect_material("/Game/SektorC/Materials/MI_Landscape_SektorC")

# 3. Inspect actors in level: Vehicle, Street meshes, Informants, Snowfall folder
actors = unreal.EditorLevelLibrary.get_all_level_actors()
print(f"\n=== LEVEL ACTORS ({len(actors)}) ===")
for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    if any(k in lbl.lower() or k in cls.lower() for k in ["auto", "vehicle", "strassen", "informant", "daynight", "schnee", "snow"]):
        loc = a.get_actor_location()
        folder = a.get_folder_path()
        print(f"  Actor: {lbl} | Class: {cls} | Folder: {folder} | Loc: ({loc.x:.0f},{loc.y:.0f},{loc.z:.0f})")
        if "strassen" in lbl.lower():
            smc = a.get_component_by_class(unreal.StaticMeshComponent)
            if smc and smc.static_mesh:
                sm = smc.static_mesh
                print(f"    SM: {sm.get_path_name()} | NumTris(LOD0): {unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0) if hasattr(unreal, 'EditorStaticMeshLibrary') else 'n/a'} | Mats: {smc.get_num_materials()}")
        if "auto" in lbl.lower() or "vehicle" in cls.lower():
            skc = a.get_component_by_class(unreal.SkeletalMeshComponent)
            if skc:
                bones = [str(skc.get_bone_name(i)) for i in range(skc.get_num_bones())]
                print(f"    SkeletalMesh bones ({len(bones)}): {bones[:20]}")
            comps = [c.get_class().get_name() for c in a.get_components_by_class(unreal.ActorComponent)]
            print(f"    Components: {comps}")
