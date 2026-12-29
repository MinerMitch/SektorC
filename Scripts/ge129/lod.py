
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE121_B95_Roehrsdorf_Guardrails"]
sm=a.static_mesh_component.static_mesh
print("lods", sm.get_num_lods())
for i in range(sm.get_num_lods()):
    print(i, sm.get_num_triangles(i), sm.get_num_vertices(i))
try:
    print("nanite", sm.get_editor_property("nanite_settings"))
except Exception as e: print(e)
print(a.static_mesh_component.get_editor_property("forced_lod_model"))
bs = sm.get_editor_property("body_setup")
print(bs)
