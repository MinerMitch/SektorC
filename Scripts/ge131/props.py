import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
targets=[("Verteiler",87),("Pflanz",103),("Pflanz",118),("Pflanz",154),("Ampel_Ausleger",36),("Ampel_Standard",9),("Schaltkasten",63),("Laterne",327),("Infotafel",5),("Schneewall",209),("Schneewall",210),("Poller",290),("Poller",291),("Laternen",39),("Schild_306",55)]
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for name,i in targets:
            if name in lb and i < c.get_instance_count():
                t=c.get_instance_transform(i, True); L=t.translation
                o,e=c.static_mesh.get_bounds().origin, c.static_mesh.get_bounds().box_extent
                print("T", lb, i, c.static_mesh.get_name(), round(L.x), round(L.y), round(L.z), "yaw", round(t.rotation.rotator().yaw), "ext", round(e.x), round(e.y), round(e.z), "rib", [(round(q[0]),q[1]) for q in rib(L.x,L.y)])
# vehicles / parked
line=json.load(open("D:/SektorC/Scripts/ge130/ribbon_line.json"))
def dist_line(x,y):
    best=1e9
    for k in range(len(line)-1):
        ax,ay=line[k][:2]; bx,by=line[k+1][:2]
        dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
        t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/L2)) if L2 else 0
        best=min(best, math.hypot(x-ax-t*dx, y-ay-t*dy))
    return best
for a in eas.get_all_level_actors():
    cn=a.get_class().get_name()
    L=a.get_actor_location()
    d=dist_line(L.x,L.y)
    if d<2500 and ('veh' in cn.lower() or 'auto' in cn.lower() or 'car' in cn.lower() or 'Vehicle' in cn or 'Park' in a.get_actor_label()):
        rr=rib(L.x,L.y)
        print("VEH", a.get_actor_label(), cn, round(L.x), round(L.y), round(L.z), "yaw", round(a.get_actor_rotation().yaw), "dist", round(d), "rib", [q[1] for q in rr])
