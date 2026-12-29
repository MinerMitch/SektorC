
import unreal
path="/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_NWO_Roads_Overlay_Bool"
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)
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
sd.import_uniform_scale=0.01
t.options=ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
m=unreal.EditorAssetLibrary.load_asset(path)
src=unreal.EditorAssetLibrary.load_asset("/Game/SektorC/PhotoPass12_GE123/Meshes/SM_GE123_CRO_NWO_Roads_Overlay_Smooth")
print(m.get_bounding_box(), src.get_bounding_box())
mats=[s.material_interface for s in src.static_materials]
for i,s in enumerate(src.static_materials):
    m.set_material(i, s.material_interface)
print([(s.material_slot_name, s.material_interface.get_name() if s.material_interface else None) for s in m.static_materials])
bs=m.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
print("nanite", m.get_editor_property("nanite_settings").get_editor_property("enabled"))
print("uv", m.get_num_uv_channels(0))
