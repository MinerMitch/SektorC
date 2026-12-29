
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
# probe grid around junction and along view
pts = []
for x in range(-150000, -140000, 1000):
    for y in range(-86000, -76000, 1000):
        pts.append((x,y))
import math
loc, rot = ues.get_level_viewport_camera_info()
yaw=math.radians(rot.yaw)
for s in range(0, 20000, 1500):
    for off in (-1500, 0, 1500):
        pts.append((loc.x + math.cos(yaw)*s - math.sin(yaw)*off, loc.y + math.sin(yaw)*s + math.cos(yaw)*off))
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; mat=""
        try:
            c=t[10]
            if c:
                m=c.get_material(0); mat=m.get_name() if m else "None"
        except Exception: pass
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?"), mat))
        z0=t[4].z-1.5
    return out
from collections import Counter
cnt=Counter()
for x,y in pts:
    st=stack(x,y)
    for s in st: cnt[(s[1], s[2])]+=1
for k,v in cnt.most_common(): print(v, k)
print("---- samples")
for x,y in pts[::7]:
    print(round(x), round(y), stack(x,y)[:5])
