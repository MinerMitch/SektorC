import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
cam=unreal.Vector(-140011,-82438,5557)
yaw0=-151.7
# image 1280x720, fov 90 horizontal
for px,py in [(975,300),(985,285),(1000,320),(1100,300),(1060,360),(1180,290)]:
    ax=(px-640)/640*45.0
    ay=-(py-360)/640*45.0
    yaw=yaw0+ax; pitch=ay
    d=unreal.Vector(math.cos(math.radians(pitch))*math.cos(math.radians(yaw)), math.cos(math.radians(pitch))*math.sin(math.radians(yaw)), math.sin(math.radians(pitch)))
    end=unreal.Vector(cam.x+d.x*30000, cam.y+d.y*30000, cam.z+d.z*30000)
    hits=unreal.SystemLibrary.line_trace_multi(w, cam, end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); comp=t[9]
        out.append((comp.get_owner().get_actor_label() if comp and comp.get_owner() else '?', comp.static_mesh.get_name() if comp and hasattr(comp,'static_mesh') and comp.static_mesh else '', [round(t[4].x),round(t[4].y),round(t[4].z)], t[7] if len(t)>7 else ''))
    print(px,py,out[:3])

