
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE121_B95_Roehrsdorf_Guardrails"]
for c in a.get_components_by_class(unreal.ActorComponent):
    extra=""
    if isinstance(c, unreal.StaticMeshComponent):
        extra = (c.static_mesh.get_path_name() if c.static_mesh else None, str(c.get_world_transform()), c.is_visible())
    print(c.get_name(), c.get_class().get_name(), extra)
print(a.get_actor_scale3d(), a.static_mesh_component.get_editor_property("override_materials"))
