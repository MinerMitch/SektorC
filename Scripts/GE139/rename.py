import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a and a.get_actor_label()=="BP_VehicleAdvOffroadCar_Sachsenring":
        a.set_actor_label("BP_Offroad_Salzstrasse37_Vorlage")
        print("renamed", a.get_actor_label(), a.get_class().get_name())
    if a and (isinstance(a, unreal.WheeledVehiclePawn) or isinstance(a, unreal.PlayerStart)):
        loc = a.get_actor_location()
        print("%s|%s|(%.1f, %.1f, %.1f)|yaw %.1f" % (a.get_actor_label(), a.get_class().get_name(), loc.x, loc.y, loc.z, a.get_actor_rotation().yaw))
        if isinstance(a, unreal.WheeledVehiclePawn):
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if c.get_name()=="Chassis":
                    print("  chassis", c.get_collision_enabled())
            mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
            mats = []
            if mesh:
                for i in range(mesh.get_num_materials()):
                    mi = mesh.get_material(i)
                    mats.append(mi.get_name() if mi else "NONE")
            print("  mats", mats)
print("SAVE", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
