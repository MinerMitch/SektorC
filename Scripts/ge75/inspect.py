
import unreal

editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = editor_sub.get_editor_world()
print("CURRENT_WORLD:", world.get_path_name() if world else None)

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()
print("TOTAL_ACTORS:", len(actors))

for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    if any(k in lbl.lower() or k in cls.lower() for k in ["landscape", "wiese", "park", "grass", "ppv", "snow"]):
        loc = a.get_actor_location()
        mat = None
        if hasattr(a, "landscape_material"):
            mat = a.get_editor_property("landscape_material")
        elif isinstance(a, unreal.StaticMeshActor):
            smc = a.static_mesh_component
            if smc and smc.get_num_materials() > 0:
                mat = smc.get_material(0)
        print(f"ACTOR: {lbl} ({cls}) @ ({loc.x:.0f},{loc.y:.0f},{loc.z:.0f}) mat={mat.get_path_name() if mat else None}")

# Check Winter_v2 folders
for folder in ["/Game/SektorC/Materials/Winter_v2", "/Game/SektorC/Textures/Winter_v2"]:
    assets = unreal.EditorAssetLibrary.list_assets(folder, recursive=True)
    print(f"FOLDER {folder}: {len(assets)} assets")
    for p in assets[:40]:
        print("  ", p)

# Inspect SC_Landscape_Schlossberg material in detail
ls_actor = None
for a in actors:
    if a.get_actor_label() == "SC_Landscape_Schlossberg":
        ls_actor = a
        break

if ls_actor:
    origin, extent = ls_actor.get_actor_bounds(False)
    print(f"LANDSCAPE_BOUNDS: origin=({origin.x:.0f},{origin.y:.0f},{origin.z:.0f}) extent=({extent.x:.0f},{extent.y:.0f},{extent.z:.0f})")
    mat = ls_actor.get_editor_property("landscape_material")
    print("LANDSCAPE_MAT:", mat.get_path_name() if mat else None, type(mat))
    parent = mat
    if isinstance(mat, unreal.MaterialInstance):
        print("MI ScalarParams:", [(p.parameter_info.name, p.parameter_value) for p in mat.scalar_parameter_values])
        print("MI VectorParams:", [(p.parameter_info.name, (p.parameter_value.r, p.parameter_value.g, p.parameter_value.b, p.parameter_value.a)) for p in mat.vector_parameter_values])
        print("MI TextureParams:", [(p.parameter_info.name, p.parameter_value.get_path_name() if p.parameter_value else None) for p in mat.texture_parameter_values])
        while isinstance(parent, unreal.MaterialInstance):
            parent = parent.get_editor_property("parent")
            print("  PARENT:", parent.get_path_name() if parent else None)
    if isinstance(parent, unreal.Material):
        mel = unreal.MaterialEditingLibrary
        print("BASE_MAT:", parent.get_path_name())
        print("  num_expressions:", mel.get_num_material_expressions(parent))
        # Inspect expressions via Python
        # Also check scalar/vector/texture parameter names
        print("  scalar_params:", mel.get_scalar_parameter_names(parent))
        print("  vector_params:", mel.get_vector_parameter_names(parent))
        print("  texture_params:", mel.get_texture_parameter_names(parent))
        print("  used_textures:", [t.get_path_name() for t in mel.get_used_textures(parent)])
        # Check expressions if accessible
        try:
            exprs = parent.get_editor_property("expressions")
            print("  expressions_prop_len:", len(exprs))
        except Exception as e:
            print("  expressions_prop_err:", e)

# Also check if there are any scripts in D:\SektorC\Scripts that built M_Landscape_SektorC or SnowTracks
