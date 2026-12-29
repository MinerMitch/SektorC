
import unreal, math

sm = unreal.load_asset("/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Fassaden_Sockel")
md = sm.get_static_mesh_description(0)
ratios = []
step = max(1, md.get_triangle_count() // 1000)
for ti in range(0, md.get_triangle_count(), step):
    vis = md.get_triangle_vertex_instances(unreal.TriangleID(ti))
    p0 = md.get_vertex_position(md.get_vertex_instance_vertex(vis[0]))
    p1 = md.get_vertex_position(md.get_vertex_instance_vertex(vis[1]))
    uv0 = md.get_vertex_instance_uv(vis[0], 0)
    uv1 = md.get_vertex_instance_uv(vis[1], 0)
    dpos = (p1 - p0).length()
    duv = math.hypot(uv1.x - uv0.x, uv1.y - uv0.y)
    if dpos > 20.0 and duv > 1e-4:
        ratios.append(duv / dpos)
ratios.sort()
med = ratios[len(ratios)//2] if ratios else 0
print(f"Fassaden_Sockel median UV/cm = {med:.6f} (i.e. 1 UV unit = {1.0/med:.1f} cm)")

# Also check UVScale values across all MIs of M_Gebaeude_Winter_WetBase
eal = unreal.EditorAssetLibrary
for ap in sorted(eal.list_assets("/Game/SektorC/Materials/Winter_v2", recursive=True)):
    a = unreal.load_asset(ap)
    if isinstance(a, unreal.MaterialInstanceConstant):
        par = a.get_editor_property("parent")
        if par and par.get_name() == "M_Gebaeude_Winter_WetBase":
            sp = {str(p.parameter_info.name): round(p.parameter_value, 3) for p in a.scalar_parameter_values}
            print(f"  {a.get_name()}: {sp}")
