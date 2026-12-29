
import unreal

bp = unreal.load_asset('/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar')
cdo = unreal.get_default_object(bp.generated_class())
vmc = cdo.get_editor_property('vehicle_movement_component')

print("=== VMC EXPORT TEXT (selected structs) ===")
for sub_name in [
    'engine_setup', 'transmission_setup', 'steering_setup', 'differential_setup',
    'torque_control', 'target_rotation_control', 'stabilize_control',
    'throttle_input_rate', 'brake_input_rate', 'steering_input_rate', 'handbrake_input_rate'
]:
    try:
        sub = vmc.get_editor_property(sub_name)
        print(f"\n[{sub_name}]")
        print(sub.export_text())
    except Exception as e:
        print(f"[{sub_name}] ERR: {e}")

print("\n=== VMC BOOL/EXTRA PROPS ===")
for p in [
    'enable_center_of_mass_override', 'reverse_as_brake', 'throttle_as_brake',
    'mechanical_sim_enabled', 'suspension_enabled', 'wheel_friction_enabled',
    'legacy_wheel_friction_position', 'drag_area', 'angular_damping', 'linear_damping',
    'chassis_width', 'chassis_height', 'mass', 'drag_coefficient', 'downforce_coefficient',
    'center_of_mass_override', 'inertia_tensor_scale'
]:
    try:
        print(f"  {p}: {vmc.get_editor_property(p)}")
    except Exception as e:
        print(f"  {p}: ERR {e}")

print("\n=== WHEEL BOOLS ===")
for wp_path in [
    '/Game/VehicleTemplate/Blueprints/SportsCar/SportsCar_WheelsFront',
    '/Game/VehicleTemplate/Blueprints/SportsCar/SportsCar_WheelsRear'
]:
    wbp = unreal.load_asset(wp_path)
    wcdo = unreal.get_default_object(wbp.generated_class())
    print(f"\n[{wp_path}]")
    for p in [
        'affected_by_steering', 'affected_by_brake', 'affected_by_handbrake',
        'affected_by_engine', 'abs_enabled', 'traction_control_enabled',
        'legacy_wheel_friction_position'
    ]:
        try:
            print(f"  {p}: {wcdo.get_editor_property(p)}")
        except Exception as e:
            print(f"  {p}: ERR {e}")

# Also check if BP_Auto_Salzstrasse37 instance overrides any VMC properties vs CDO
actors = unreal.EditorLevelLibrary.get_all_level_actors()
for a in actors:
    if a.get_actor_label() == 'BP_Auto_Salzstrasse37':
        ivmc = a.get_editor_property('vehicle_movement_component')
        print("\n=== INSTANCE vs CDO CHECK ===")
        for sub_name in ['engine_setup', 'transmission_setup', 'steering_setup', 'differential_setup', 'torque_control', 'target_rotation_control', 'stabilize_control']:
            s_i = ivmc.get_editor_property(sub_name).export_text()
            s_c = vmc.get_editor_property(sub_name).export_text()
            print(f"  {sub_name} same as CDO? {s_i == s_c}")
