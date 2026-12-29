
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
c=comp("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg")
b=c.static_mesh.get_bounds()
print("bounds org", b.origin, "ext", b.box_extent)
for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,True); L=t.translation
    if (L.x+74535)**2+(L.y+33689)**2 < 3000**2:
        r=t.rotation.rotator()
        print(i, round(L.x), round(L.y), round(L.z), round(r.pitch,1), round(r.yaw,1), round(r.roll,1))
# any other actors near
for a in eas.get_all_level_actors():
    L=a.get_actor_location()
    if (L.x+74535)**2+(L.y+33689)**2 < 800**2:
        print("ACTOR", a.get_actor_label(), a.get_class().get_name(), round(L.x), round(L.y), round(L.z), a.get_actor_rotation())

