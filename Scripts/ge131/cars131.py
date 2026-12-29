
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
for lb in acts:
    if "Auto" in lb or "Kombi" in lb:
        c=acts[lb].get_component_by_class(unreal.InstancedStaticMeshComponent)
        if not c: continue
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True); L=t.translation
            if -206000<L.x<-55000 and -106000<L.y<-18000:
                mm=sorted(set(q[1] for q in rib(L.x,L.y)))
                print(lb, i, round(L.x), round(L.y), round(L.z), "yaw", round(t.rotation.rotator().yaw), "pivmat", mm)

