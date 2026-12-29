import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("PIE", les.is_in_play_in_editor())

def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

# camera similar to shot 09: on bridge looking toward stone bridge
src = (27858.0, -3227.0, 520.0)
dst = (32172.0, -4166.0, 270.0)
rot = look_at_rot(src, dst)
ues.set_level_viewport_camera_info(unreal.Vector(*src), rot)
unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), "ShowFlag.Splines 0")
print("cam", src, rot)

# also dump gravel path vertices near bridge ends
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
path_actor = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_Strassen_Fahrbahn_v6":
        path_actor = a
        break
sm = path_actor.static_mesh_component.static_mesh
print("path mesh", sm.get_path_name(), "loc", path_actor.get_actor_location())
md = sm.get_static_mesh_description(0)
print("path groups", md.get_polygon_group_count(), "verts", md.get_vertex_count())
# material slots
for i, s in enumerate(sm.get_editor_property("static_materials")):
    mi = s.get_editor_property("material_interface")
    print(" slot", i, s.get_editor_property("material_slot_name"), mi.get_name() if mi else None)

# find polygon group for kies
# sample vertices near bridge
near = []
for i in range(md.get_vertex_count()):
    v = unreal.VertexID(i)
    if not md.is_vertex_valid(v):
        continue
    p = md.get_vertex_position(v)
    # actor at origin?
    if math.hypot(p.x-27858, p.y+3227) < 1200:
        near.append((p.x, p.y, p.z))
print("path verts near bridge", len(near))
if near:
    print(" z", round(min(p[2] for p in near),1), round(max(p[2] for p in near),1))
