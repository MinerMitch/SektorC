
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
J=(-145817,-81743)
keys=["strasse","stra","road","ribbon","overlay","fahrbahn","markier","buerger","gehweg","weg","asphalt","lane","bord","curb","kreuz","junct","gelaende","wiese","gras","grass"]
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if not any(k in lb.lower() for k in keys): continue
    o,e=a.get_actor_bounds(False)
    near = abs(J[0]-o.x) <= e.x+3000 and abs(J[1]-o.y) <= e.y+3000
    comps=[]
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        m = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else c.get_class().get_name()
        mats=[(c.get_material(i).get_name() if c.get_material(i) else "None") for i in range(c.get_num_materials())]
        n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else ""
        comps.append(f"{c.get_name()}:{m}{n} vis={c.is_visible()} coll={c.get_collision_enabled()} mats={mats[:5]}")
    print(("NEAR " if near else "     ")+lb, "|", a.get_class().get_name(), "| org", round(o.x), round(o.y), round(o.z), "| ext", round(e.x), round(e.y), "| hiddenEd", a.is_hidden_ed(), "|", a.get_folder_path())
    for c in comps[:4]: print("      ", c)
