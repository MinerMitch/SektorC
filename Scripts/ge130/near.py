import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
cam = unreal.Vector(-159766.3, -88672.6, 6686.36)
out=[]
for a in eas.get_all_level_actors():
    o, e = a.get_actor_bounds(False)
    # distance from cam to bounds box
    dx=max(abs(cam.x-o.x)-e.x,0); dy=max(abs(cam.y-o.y)-e.y,0)
    d=math.hypot(dx,dy)
    if d < 9000:
        comps=[]
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            mats=[]
            if isinstance(c, unreal.MeshComponent) or hasattr(c,'get_num_materials'):
                try: mats=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(min(c.get_num_materials(),4))]
                except Exception: pass
            comps.append((c.get_class().get_name(), c.is_visible(), mats))
        out.append((round(d), a.get_actor_label(), a.get_class().get_name(), [round(o.x),round(o.y),round(o.z)], [round(e.x),round(e.y),round(e.z)], a.is_hidden_ed(), comps[:4]))
out.sort(key=lambda t:t[0])
for t in out: print(t)

