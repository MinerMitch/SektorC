import unreal, math, os
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
os.makedirs("D:/SektorC/Screenshots/ge130/h7", exist_ok=True)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst_):
    dx, dy, dz = dst_.x-src.x, dst_.y-src.y, dst_.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False; cc.fov_angle=75.0
import json
line=json.load(open(r"D:\SektorC\Scripts\ge130\ribbon_line.json"))
views={}
for i in [0,1,14]:
    a=line[i]; b=line[i+1]
    src=unreal.Vector(a[0],a[1],a[2]+2500); dst=unreal.Vector(b[0],b[1],b[2])
    views["r%02d"%i]=(src, look(src,dst))
allA=eas.get_all_level_actors()
# candidates: actors whose bounds overlap the east/west ends
def near(a, pts, R):
    o,e=a.get_actor_bounds(False)
    for p in pts:
        if abs(p[0]-o.x)<=e.x+R and abs(p[1]-o.y)<=e.y+R: return True
    return False
pts=[line[0],line[1],line[2],line[14],line[15],line[16],line[17]]
cands=[]
for a in allA:
    if near(a, pts, 3000):
        cands.append(a)
print("cands", len(cands))
for a in cands:
    o,e=a.get_actor_bounds(False)
    comps=a.get_components_by_class(unreal.PrimitiveComponent)
    print("C", a.get_actor_label(), a.get_class().get_name(), [round(o.x),round(o.y)], [round(e.x),round(e.y)], [(c.get_class().get_name(), c.is_visible()) for c in comps][:3])
def shot(name):
    for vn,(l,r) in views.items():
        cap.set_actor_location_and_rotation(l,r,False,True)
        cc.capture_scene(); cc.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/h7", vn+"_"+name+".png")
shot("none")
for idx,a in enumerate(cands):
    was=not a.is_hidden_ed()
    a.set_is_temporarily_hidden_in_editor(True)
    shot("h%03d"%idx)
    a.set_is_temporarily_hidden_in_editor(not was)
eas.destroy_actor(cap)
json.dump([a.get_actor_label() for a in cands], open("D:/SektorC/Scripts/ge130/h7_cands.json","w"))
print("ok")
