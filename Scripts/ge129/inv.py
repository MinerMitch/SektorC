import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()
print("actors", len(actors))
keys = ["vehicle","car","auto","offroad","tesla","sport","traffic","lane","pawn","player","start","route","leipzig"]
for a in actors:
    cn = a.get_class().get_name(); lb = a.get_actor_label()
    s = (cn + " " + lb).lower()
    if any(k in s for k in keys):
        l = a.get_actor_location(); r = a.get_actor_rotation()
        print(cn, "|", lb, "|", a.get_name(), "|", round(l.x), round(l.y), round(l.z), "| yaw", round(r.yaw,1), "| hidden", a.get_editor_property("hidden"), "| folder", a.get_folder_path())
