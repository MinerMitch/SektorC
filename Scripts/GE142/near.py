import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pl = pc.get_controlled_pawn().get_actor_location()
rows=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    l = a.get_actor_location()
    d = math.hypot(l.x-pl.x, l.y-pl.y)
    if d < 4500:
        cn = a.get_class().get_name()
        if cn in ("StaticMeshActor",) or "Vehicle" in cn or "Car" in cn or "Wall" in cn or isinstance(a, unreal.Pawn):
            rows.append((d, a.get_actor_label(), cn, l.x, l.y, l.z, math.degrees(math.atan2(l.y-pl.y, l.x-pl.x))))
for r in sorted(rows):
    print("%.1fm | %s | %s | (%.0f, %.0f, %.0f) | bearing %.0f" % (r[0]/100, r[1], r[2], r[3], r[4], r[5], r[6]))
cm = pc.player_camera_manager
cl = cm.get_camera_location()
print("CAM (%.0f, %.0f, %.0f) rot %s" % (cl.x, cl.y, cl.z, cm.get_camera_rotation()))
