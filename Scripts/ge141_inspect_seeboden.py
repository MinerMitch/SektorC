import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    if 'landscape' in cls.lower() or 'schlossberg' in lbl.lower() and 'landscape' in lbl.lower():
        mat = a.get_editor_property('landscape_material') if hasattr(a, 'get_editor_property') else None
        ori, ext = a.get_actor_bounds(False)
        print(f"LANDSCAPE: {lbl} ({cls}) mat={mat.get_path_name() if mat else None} bounds_ori=({ori.x:.0f},{ori.y:.0f},{ori.z:.0f}) ext=({ext.x:.0f},{ext.y:.0f},{ext.z:.0f})")
        if mat:
            base = mat.get_base_material() if hasattr(mat, 'get_base_material') else mat
            mel = unreal.MaterialEditingLibrary
            print("  BASE:", base.get_path_name(), "class:", mat.get_class().get_name())
            sc = [(str(n), round(mel.get_material_default_scalar_parameter_value(base, n), 4)) for n in mel.get_scalar_parameter_names(base)]
            vc = [(str(n), [round(v.r,3), round(v.g,3), round(v.b,3)]) for n in mel.get_vector_parameter_names(base) for v in [mel.get_material_default_vector_parameter_value(base, n)]]
            tx = [(str(n), mel.get_material_default_texture_parameter_value(base, n).get_name() if mel.get_material_default_texture_parameter_value(base, n) else None) for n in mel.get_texture_parameter_names(base)]
            print("  SCALARS:", sc)
            print("  VECTORS:", vc)
            print("  TEXTURES:", tx)

# Also check if there are any other terrain/ground meshes near Schlossteich (13230, 13162)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
for name, x, y in [("Center", 13230, 13162), ("Shore_E", 19500, 17000), ("Shallow_E", 18500, 16500), ("North", 13000, 22000), ("South", 14000, 6000)]:
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 3000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    res = [(h.to_tuple()[9].get_actor_label(), round(h.to_tuple()[5].z, 1)) for h in (hits or []) if h.to_tuple()[9]]
    print(f"TRACE {name} ({x},{y}): {res[:4]}")

# Check Landscape LayerInfos in Content
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for ad in ar.get_assets_by_path('/Game/SektorC/Landscape', recursive=True):
    print("  LS_ASSET:", ad.asset_class_path.asset_name, ad.package_name)
