import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
d=json.load(open(r"D:\SektorC\Scripts\ge130\scan2.json"))
S=[s for s in d["samples"] if s[3]==0]
# order asphalt centroids along road: greedy nearest neighbor starting from max x (east, Schlossberg side)
S=sorted(S, key=lambda s:-s[0])
pts=[S.pop(0)]
while S:
    p=pts[-1]
    j=min(range(len(S)), key=lambda i:(S[i][0]-p[0])**2+(S[i][1]-p[1])**2)
    if (S[j][0]-p[0])**2+(S[j][1]-p[1])**2 > 6000**2: break
    pts.append(S.pop(j))
print("ordered", len(pts), "left", len(S))
# smooth by binning every ~12 samples
line=[]
step=12
for i in range(0,len(pts),step):
    ch=pts[i:i+step]
    line.append((sum(c[0] for c in ch)/len(ch), sum(c[1] for c in ch)/len(ch), sum(c[2] for c in ch)/len(ch)))
json.dump(line, open(r"D:\SektorC\Scripts\ge130\ribbon_line.json","w"))
rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 60.0
for i,(x,y,z) in enumerate(line):
    cap.set_actor_location_and_rotation(unreal.Vector(x,y,z+7000), unreal.Rotator(0.0,-90.0,0.0), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/route", "r_%02d.png"%i)
    print(i, round(x), round(y), round(z))
eas.destroy_actor(cap)
print("ok")
