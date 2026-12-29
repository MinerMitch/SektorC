
import json, math
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
cum=[0]
for i in range(1,len(pts)): cum.append(cum[-1]+math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
def dist_seg(p,a,b):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay
    L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L2))
    return math.hypot(p[0]-ax-t*dx, p[1]-ay-t*dy), t
for name,p in [("jct",(-145817,-81743)),("jct2",(-143202,-80725)),("cam",(-159766.3,-88672.6))]:
    best=min(range(len(pts)-1), key=lambda i: dist_seg(p, pts[i], pts[i+1])[0])
    d,t=dist_seg(p, pts[best], pts[best+1])
    print(name, "dist", round(d/100,1), "s", round((cum[best]+t*(cum[best+1]-cum[best]))/100))
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
# what is under / near camera view: trace from camera forward
loc, rot = ues.get_level_viewport_camera_info()
import math as m
yaw=m.radians(rot.yaw); pit=m.radians(rot.pitch)
d=unreal.Vector(m.cos(pit)*m.cos(yaw), m.cos(pit)*m.sin(yaw), m.sin(pit))
end = unreal.Vector(loc.x+d.x*60000, loc.y+d.y*60000, loc.z+d.z*60000)
h = unreal.SystemLibrary.line_trace_single(w, loc, end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
if h:
    t=h.to_tuple(); print("view hit", t[4], t[9].get_actor_label() if t[9] else None)
# list road actors whose bounds contain junction
J=unreal.Vector(-145817,-81743,0)
for a in eas.get_all_level_actors():
    o,e = a.get_actor_bounds(False)
    if abs(J.x-o.x) <= e.x and abs(J.y-o.y) <= e.y and (e.x>500 or e.y>500):
        ms=[]
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh:
                mats=[ (c.get_material(i).get_name() if c.get_material(i) else "None") for i in range(c.get_num_materials())]
                ms.append(c.static_mesh.get_name()+"{"+",".join(mats[:4])+"}")
        print(a.get_actor_label(), "|", a.get_class().get_name(), "| z", round(o.z), round(e.z), "| ext", round(e.x), round(e.y), "| hid", a.is_hidden_ed(), "|", ms[:3], "|", a.get_folder_path())
