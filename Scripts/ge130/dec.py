
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
n=0
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.DecalComponent):
        L=c.get_world_location()
        if -210000<L.x<-50000 and -110000<L.y<-15000:
            m=c.get_decal_material()
            print("DECAL", a.get_actor_label(), c.get_name(), m.get_name() if m else None, round(L.x), round(L.y), round(L.z), c.is_visible())
            n+=1
print("decals", n)
print("cam", ues.get_level_viewport_camera_info())
