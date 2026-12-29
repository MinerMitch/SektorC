
import unreal, json, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
RV=d["GE118_LeipzigerStr_Asphalt_Ribbon"]["V"]
xs=[v[0] for v in RV]; ys=[v[1] for v in RV]
bb=(min(xs)-3000, max(xs)+3000, min(ys)-3000, max(ys)+3000)
out={}
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.static_mesh.get_name() if c.static_mesh else "?"
        n=c.get_instance_count()
        lst=[]
        for i in range(n):
            t=c.get_instance_transform(i, True)
            if isinstance(t, tuple): t=[x for x in t if not isinstance(x,bool)][0]
            L=t.translation
            if bb[0]<=L.x<=bb[1] and bb[2]<=L.y<=bb[3]:
                s=t.scale3d
                lst.append((i, round(L.x,1), round(L.y,1), round(L.z,1), round(s.x,2), round(s.y,2), round(s.z,2)))
        if lst:
            out[lb+"|"+c.get_name()+"|"+m]=lst
            print(lb, c.get_name(), m, len(lst), "of", n)
json.dump(out, open(r"D:\SektorC\Scripts\ge130\ism_near.json","w"))
