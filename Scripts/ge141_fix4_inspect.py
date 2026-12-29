import unreal

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

# 1) Check ALL scalar params on Lake & River MIs
for path in [
    '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich',
    '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz',
]:
    mi = unreal.load_asset(path)
    print(f"=== {mi.get_name()} ===")
    for p in mi.scalar_parameter_values:
        print(f"  {p.parameter_info.name} = {p.parameter_value}")

# 2) Check original M_TranslucentWater normal textures so we use the best wave normal map!
orig = unreal.load_asset('/Game/WaterPlane/Translucent/Materials/M_TranslucentWater')
print("=== ORIG M_TranslucentWater Textures ===")
for tex in mel.get_used_textures(orig):
    print(" ", tex.get_path_name())

# 3) Check what Z values SM_Karte_v5_Wasser_GE143 backup (from GE141_fix3) had at the bridge (X=27800..28300)
#    vs current SM_Karte_v5_Wasser_GE143
sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
md = sm.get_static_mesh_description(0)
zs = []
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for v in md.get_polygon_vertices(p):
        q = md.get_vertex_position(v)
        if 27800 <= q.x <= 28300 and -3800 <= q.y <= -2800:
            zs.append(q.z)
print(f"CURRENT_BRIDGE_Z: count={len(zs)}, min={min(zs):.1f}, max={max(zs):.1f}")
