import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
names = ["SM_Sachsenring_Strecke","SM_Sachsenring_Terrain","GE115_Sachsenring_StartGantry","GE115_Sachsenring_RaceTower","GE115_Sachsenring_PitBuilding","GE115_Sachsenring_MainGrandstand","GE115_Sachsenring_SafetyCar_1","GE115_Sachsenring_SafetyCar_2","GE115_Sachsenring_Curbs_Gravel"]
for a in eas.get_all_level_actors():
    if a is None: continue
    lab = a.get_actor_label()
    if lab in names or "Start" in lab and "Sachsen" in lab or "Grid" in lab or "Ziellinie" in lab or "Finish" in lab:
        o, e = a.get_actor_bounds(False)
        rot = a.get_actor_rotation()
        mesh = ""
        if isinstance(a, unreal.StaticMeshActor):
            smc = a.static_mesh_component
            sm = smc.static_mesh
            mesh = sm.get_path_name() if sm else ""
            mats = []
            for i in range(smc.get_num_materials()):
                mi = smc.get_material(i)
                mats.append(mi.get_name() if mi else "NONE")
        else:
            mats = []
        print("B|%s|%s|origin=(%.0f,%.0f,%.0f)|ext=(%.0f,%.0f,%.0f)|rot=(p%.1f y%.1f r%.1f)|mesh=%s|mats=%s" % (lab, a.get_class().get_name(), o.x,o.y,o.z, e.x,e.y,e.z, rot.pitch, rot.yaw, rot.roll, mesh, mats))

# splines near sachsenring?
for a in eas.get_all_level_actors():
    if a is None: continue
    comps = a.get_components_by_class(unreal.SplineComponent)
    if comps and ("Sachsen" in a.get_actor_label() or "Ring" in a.get_actor_label() or "Track" in a.get_actor_label()):
        print("SPLINE", a.get_actor_label(), len(comps))
