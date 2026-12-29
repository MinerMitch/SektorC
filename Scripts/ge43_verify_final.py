import unreal
EAL = unreal.EditorAssetLibrary
print("EXISTS PCG_Schlossberg_Gras:", EAL.does_asset_exist("/Game/SektorC/PCG/PCG_Schlossberg_Gras"))
print("EXISTS M_PCG_Grass_Realistic:", EAL.does_asset_exist("/Game/SektorC/PCG/Materials/M_PCG_Grass_Realistic"))
print("EXISTS MI_PCG_Gras_Sommer:", EAL.does_asset_exist("/Game/SektorC/PCG/Materials/MI_PCG_Gras_Sommer"))
print("EXISTS MI_PCG_Wildkraut:", EAL.does_asset_exist("/Game/SektorC/PCG/Materials/MI_PCG_Wildkraut"))
for m in ["SM_PCG_Gras_Lang", "SM_PCG_Gras_Kurz", "SM_PCG_Wildkraut", "SM_PCG_Kiesel_Gruppe"]:
    sm = EAL.load_asset(f"/Game/SektorC/PCG/Meshes/{m}")
    print(f"  PCG_MESH {m}: nanite={sm.get_editor_property('nanite_settings').enabled}, tris={sm.get_num_triangles(0)}")
