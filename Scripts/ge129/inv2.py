
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("map", w.get_name(), "pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if any(k in lab for k in ["Gelaende", "Landscape", "LeipzigerStr", "Offroad", "Salzstrasse37", "Lane", "TrafficVeh", "TrafficManager", "Borna_Bridge"]):
        loc = a.get_actor_location(); sc = a.get_actor_scale3d()
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        mesh = ""; mats = []
        for c in comps:
            m = c.static_mesh
            mesh = m.get_path_name() if m else ""
            mats = [ (c.get_material(i).get_name() if c.get_material(i) else "None") for i in range(c.get_num_materials())]
            break
        hid = a.is_hidden_ed()
        print(lab, a.get_class().get_name(), [round(loc.x), round(loc.y), round(loc.z)], [round(sc.x,3), round(sc.y,3), round(sc.z,3)], mesh, mats[:4], "hidden" if hid else "")
print("GeometryScript", hasattr(unreal, "GeometryScript_AssetUtils"), hasattr(unreal, "DynamicMesh"))
