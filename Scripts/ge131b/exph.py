import unreal
m=unreal.load_asset('/Game/SektorC/Meshes/NWO_Upgrade/Buildings_v2/SM_Chemnitz_Haus_05_v2')
t=unreal.AssetExportTask()
t.object=m
t.filename='D:/SektorC/Scripts/ge131b/haus05.fbx'
t.automated=True; t.replace_identical=True; t.prompt=False
ok=unreal.Exporter.run_asset_export_task(t)
print('exp', ok, m.get_num_lods(), [m.get_material(i).get_name() if m.get_material(i) else None for i in range(m.get_num_sections(0))])

