
import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="GE118_LeipzigerStr_Asphalt_Ribbon":
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        print("ribbon", c.static_mesh.get_path_name())
        for i in range(c.get_num_materials()):
            mm=c.get_material(i); print(i, mm.get_path_name() if mm else None)
        for i,s in enumerate(c.static_mesh.static_materials): print("slot", i, s.material_slot_name, s.material_interface.get_name() if s.material_interface else None)
import os
print(os.listdir(r"D:\SektorC\Screenshots\ge131"))

