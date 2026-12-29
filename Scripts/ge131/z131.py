
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131.py").read().split("log=[]")[0])
for lb,i,mode,par in props:
    c=comp(lb); t=c.get_instance_transform(i, True); L=t.translation
    gz,gl=ground(L.x,L.y,L.z+1500)
    print(lb, i, "pivz", round(L.z), "ground", gz and round(gz), gl, "delta", gz and round(L.z-gz))
for lb,i in cars+[("HISM_NWO_Auto_Kombi_Gruen",7)]:
    c=comp(lb); t=c.get_instance_transform(i, True); L=t.translation
    gz,gl=ground(L.x,L.y,L.z+1500)
    print(lb, i, "pivz", round(L.z), "ground", gz and round(gz), gl, "delta", gz and round(L.z-gz))

