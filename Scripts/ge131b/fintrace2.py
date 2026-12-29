import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
cam=unreal.Vector(-140011,-82438,5557)
yaw0=-151.7
def cast(px,py):
    ax=(px-640)/640*45.0
    ay=-(py-360)/640*45.0
    yaw=yaw0+ax; pitch=ay
    d=unreal.Vector(math.cos(math.radians(pitch))*math.cos(math.radians(yaw)), math.cos(math.radians(pitch))*math.sin(math.radians(yaw)), math.sin(math.radians(pitch)))
    end=unreal.Vector(cam.x+d.x*30000, cam.y+d.y*30000, cam.z+d.z*30000)
    hits=unreal.SystemLibrary.line_trace_multi(w, cam, end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); comp=t[9]
        own=None
        try: own=comp.get_owner().get_actor_label()
        except Exception: pass
        out.append((own, comp.get_name() if comp else None, [round(t[4].x),round(t[4].y),round(t[4].z)]))
    return out
for px in range(960,1000,6):
    for py in (262,272,282,292):
        print(px,py,cast(px,py)[:2])
print('house', cast(1040,330)[:2])

