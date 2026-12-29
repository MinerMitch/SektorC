
import unreal
for f in [unreal.GeometryScript_UVs.get_mesh_triangle_uv_element_i_ds, unreal.GeometryScript_UVs.get_mesh_uv_element_position, unreal.GeometryScript_MeshQueries.get_interpolated_triangle_uv]:
    print(f.__doc__)
src = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/PhotoPass12_GE123/Meshes/SM_GE123_CRO_NWO_Roads_Overlay_Smooth")
print("uv channels", src.get_num_uv_channels(0) if hasattr(src,'get_num_uv_channels') else "?")
print("nanite", src.get_editor_property("nanite_settings").get_editor_property("enabled"))
bs=src.get_editor_property("body_setup")
print("collision trace", bs.get_editor_property("collision_trace_flag") if bs else None)
