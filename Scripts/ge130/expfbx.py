
import unreal
t=unreal.AssetExportTask()
t.object=unreal.EditorAssetLibrary.load_asset("/Game/SektorC/PhotoPass12_GE123/Meshes/SM_GE123_CRO_NWO_Roads_Overlay_Smooth")
t.filename=r"D:\SektorC\Scripts\ge130\cro_src.fbx"
t.automated=True; t.replace_identical=True; t.prompt=False
try:
    o=unreal.FbxExportOption()
    o.set_editor_property("level_of_detail", False)
    o.set_editor_property("collision", False)
    t.options=o
except Exception as e: print("opt", e)
print(unreal.Exporter.run_asset_export_task(t))
import os; print(os.path.getsize(t.filename))
