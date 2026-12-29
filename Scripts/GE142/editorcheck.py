import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if not a: continue
    lab = a.get_actor_label()
    if lab in ("SC_PlayerStart_Salzstrasse37","BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","BP_Offroad_Salzstrasse37_Vorlage","GE127_AAA_TrafficManager") or isinstance(a, unreal.PlayerStart):
        l = a.get_actor_location(); r = a.get_actor_rotation()
        extra = ""
        if "TrafficManager" in a.get_class().get_name():
            extra = " bEnableTraffic=%s" % a.get_editor_property("bEnableTraffic")
        print("%s|%s|(%.4f, %.4f, %.4f)|y=%.3f%s" % (lab, a.get_class().get_name(), l.x, l.y, l.z, r.yaw, extra))
print("PS", [a.get_actor_label() for a in eas.get_all_level_actors() if a and isinstance(a, unreal.PlayerStart)])
print("VORLAGE", any(a and a.get_actor_label()=="BP_Offroad_Salzstrasse37_Vorlage" for a in eas.get_all_level_actors()))
