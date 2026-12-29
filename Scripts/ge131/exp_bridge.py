import unreal
m = unreal.load_asset("/Game/SektorC/Props/GTA_World/Bridges/SM_Chemnitz_Bruecke_Fussgaenger")
t = unreal.AssetExportTask()
t.object = m
t.filename = "D:/SektorC/Scripts/ge131/bridge_fuss.obj"
t.automated = True
t.replace_identical = True
t.prompt = False
ok = unreal.Exporter.run_asset_export_task(t)
print("export", ok)
