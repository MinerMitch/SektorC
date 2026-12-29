
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

car = None
for a in eas.get_all_level_actors():
    if "VehicleAdvSportsCar" in a.get_class().get_name():
        car = a

car_loc = car.get_actor_location()
car_fwd = car.get_actor_forward_vector()
car_right = car.get_actor_right_vector()

# Shot 2: Elevated street & sidewalk overview showing deep snow on road, sidewalk, curb snowbanks & meadows
cam2 = car_loc + car_fwd * (-780.0) + car_right * (-420.0) + unreal.Vector(0.0, 0.0, 580.0)
tgt2 = car_loc + car_fwd * 550.0 + car_right * 140.0 + unreal.Vector(0.0, 0.0, 20.0)
rot2 = unreal.MathLibrary.find_look_at_rotation(cam2, tgt2)
ues.set_level_viewport_camera_info(cam2, rot2)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge73\02_strasse_gehweg_uebersicht.png")
print("SHOT2_TRIGGERED")

