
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

# remove misplaced stone bridge parapets
c=comp("HISM_GTA_Bruecken_Stein")
for i in (58,57):
    t=c.get_instance_transform(i, True); print("REMOVE stein", i, round(t.translation.x), round(t.translation.y), c.get_instance_count())
    if APPLY: c.remove_instance(i)
print("stein count now", c.get_instance_count())
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_invalidate_viewports()

