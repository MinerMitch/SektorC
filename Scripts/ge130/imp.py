
import unreal
t=unreal.AssetImportTask()
t.filename=r"D:\SektorC\Scripts\ge130\cro_bool.fbx"
t.destination_path="/Game/SektorC/LeipzigerStrFix_GE130"
t.destination_name="SM_GE130_CRO_NWO_Roads_Overlay_Bool"
t.automated=True; t.replace_existing=True; t.save=False
ui=unreal.FbxImportUI()
ui.import_mesh=True; ui.import_materials=False; ui.import_textures=False; ui.import_as_skeletal=False
ui.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
sd=ui.static_mesh_import_data
sd.combine_meshes=True
sd.auto_generate_collision=False
sd.generate_lightmap_u_vs=False
sd.convert_scene=True
try:
    sd.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
except Exception as e: print(e)
t.options=ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
print(t.imported_object_paths)
m=unreal.EditorAssetLibrary.load_asset("/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_NWO_Roads_Overlay_Bool")
print(m)
if m:
    print([(s.material_slot_name, s.material_interface.get_name() if s.material_interface else None) for s in m.static_materials])
    print("tris", m.get_num_triangles(0), "verts", m.get_num_vertices(0))
    b=m.get_bounding_box(); print(b)
src=unreal.EditorAssetLibrary.load_asset("/Game/SektorC/PhotoPass12_GE123/Meshes/SM_GE123_CRO_NWO_Roads_Overlay_Smooth")
print("src", [(s.material_slot_name, s.material_interface.get_name() if s.material_interface else None) for s in src.static_materials], src.get_bounding_box(), src.get_num_triangles(0))
