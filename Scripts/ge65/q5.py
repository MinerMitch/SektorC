import unreal
sm=unreal.load_asset('/Game/SektorC/VFX/SM_VFX_Schneefall_Volumen')
md=sm.get_static_mesh_description(0)
print('tris',md.get_triangle_count(),'vi',md.get_vertex_instance_count())
for t in range(0,min(md.get_triangle_count(),6)):
    vis=md.get_triangle_vertex_instances(unreal.TriangleID(t))
    row=[]
    for vi in vis:
        v=md.get_vertex_instance_vertex(vi)
        p=md.get_vertex_position(v); uv=md.get_vertex_instance_uv(vi,0)
        row.append((round(p.x),round(p.y),round(p.z),round(uv.x,3),round(uv.y,3)))
    print(t,row)
