
import unreal

def set_and_verify_wheels():
    # --- FRONT WHEELS ---
    front_bp = unreal.load_asset('/Game/VehicleTemplate/Blueprints/SportsCar/SportsCar_WheelsFront')
    front_cdo = unreal.get_default_object(front_bp.generated_class())
    front_cdo.modify()

    front_cdo.set_editor_property('max_steer_angle', 45.0)
    front_cdo.set_editor_property('friction_force_multiplier', 3.8)
    front_cdo.set_editor_property('cornering_stiffness', 1500.0)
    front_cdo.set_editor_property('side_slip_modifier', 1.35)
    front_cdo.set_editor_property('slip_threshold', 25.0)
    front_cdo.set_editor_property('skid_threshold', 25.0)
    front_cdo.set_editor_property('affected_by_steering', True)
    front_cdo.set_editor_property('affected_by_brake', True)
    front_cdo.set_editor_property('affected_by_handbrake', False)
    front_cdo.set_editor_property('affected_by_engine', True)
    front_cdo.set_editor_property('abs_enabled', True)
    front_cdo.set_editor_property('traction_control_enabled', True)
    front_cdo.set_editor_property('max_brake_torque', 8500.0)
    front_cdo.set_editor_property('suspension_max_raise', 16.0)
    front_cdo.set_editor_property('suspension_max_drop', 14.0)
    front_cdo.set_editor_property('suspension_damping_ratio', 0.72)
    front_cdo.set_editor_property('spring_rate', 320.0)
    front_cdo.set_editor_property('spring_preload', 60.0)
    front_cdo.set_editor_property('rollbar_scaling', 0.45)
    try:
        front_cdo.set_editor_property('sweep_shape', unreal.SweepShape.SPHERECAST)
    except Exception as e:
        print("Front sweep_shape note:", e)

    unreal.BlueprintEditorLibrary.compile_blueprint(front_bp)

    # --- REAR WHEELS ---
    rear_bp = unreal.load_asset('/Game/VehicleTemplate/Blueprints/SportsCar/SportsCar_WheelsRear')
    rear_cdo = unreal.get_default_object(rear_bp.generated_class())
    rear_cdo.modify()

    rear_cdo.set_editor_property('max_steer_angle', 0.0)
    rear_cdo.set_editor_property('friction_force_multiplier', 3.6)
    rear_cdo.set_editor_property('cornering_stiffness', 1350.0)
    rear_cdo.set_editor_property('side_slip_modifier', 1.25)
    rear_cdo.set_editor_property('slip_threshold', 60.0)
    rear_cdo.set_editor_property('skid_threshold', 60.0)
    rear_cdo.set_editor_property('affected_by_steering', False)
    rear_cdo.set_editor_property('affected_by_brake', True)
    rear_cdo.set_editor_property('affected_by_handbrake', True)
    rear_cdo.set_editor_property('affected_by_engine', True)
    rear_cdo.set_editor_property('abs_enabled', True)
    rear_cdo.set_editor_property('traction_control_enabled', True)
    rear_cdo.set_editor_property('max_brake_torque', 4500.0)
    rear_cdo.set_editor_property('max_hand_brake_torque', 14000.0)
    rear_cdo.set_editor_property('suspension_max_raise', 16.0)
    rear_cdo.set_editor_property('suspension_max_drop', 14.0)
    rear_cdo.set_editor_property('suspension_damping_ratio', 0.72)
    rear_cdo.set_editor_property('spring_rate', 320.0)
    rear_cdo.set_editor_property('spring_preload', 60.0)
    rear_cdo.set_editor_property('rollbar_scaling', 0.45)
    try:
        rear_cdo.set_editor_property('sweep_shape', unreal.SweepShape.SPHERECAST)
    except Exception as e:
        print("Rear sweep_shape note:", e)

    unreal.BlueprintEditorLibrary.compile_blueprint(rear_bp)
    return front_bp, rear_bp

def tune_vmc(vmc):
    vmc.modify()
    # Chassis & Stability
    vmc.set_editor_property('mass', 1350.0)
    vmc.set_editor_property('drag_coefficient', 0.28)
    vmc.set_editor_property('downforce_coefficient', 0.75)
    vmc.set_editor_property('enable_center_of_mass_override', True)
    vmc.set_editor_property('center_of_mass_override', unreal.Vector(15.0, 0.0, -40.0))
    vmc.set_editor_property('inertia_tensor_scale', unreal.Vector(0.9, 0.9, 0.85))
    vmc.set_editor_property('reverse_as_brake', True)

    # Engine Setup (preserve TorqueCurve / ExternalCurve, boost MaxTorque, quick rev-up, crisp engine brake)
    eng = vmc.get_editor_property('engine_setup')
    eng.set_editor_property('max_torque', 1050.0)
    eng.set_editor_property('max_rpm', 7200.0)
    eng.set_editor_property('engine_idle_rpm', 1000.0)
    eng.set_editor_property('engine_brake_effect', 0.45)
    eng.set_editor_property('engine_rev_up_moi', 2.5)
    eng.set_editor_property('engine_rev_down_rate', 900.0)
    vmc.set_editor_property('engine_setup', eng)

    # Transmission Setup (snappy arcade shifts & punchy final drive)
    trans = vmc.get_editor_property('transmission_setup')
    trans.set_editor_property('use_automatic_gears', True)
    trans.set_editor_property('use_auto_reverse', True)
    trans.set_editor_property('final_ratio', 3.25)
    trans.set_editor_property('change_up_rpm', 6300.0)
    trans.set_editor_property('change_down_rpm', 2400.0)
    trans.set_editor_property('gear_change_time', 0.08)
    trans.set_editor_property('transmission_efficiency', 0.95)
    vmc.set_editor_property('transmission_setup', trans)

    # Differential Setup (AWD with 40/60 rear bias for snappy launch + driftability)
    diff = vmc.get_editor_property('differential_setup')
    diff.set_editor_property('differential_type', unreal.VehicleDifferential.ALL_WHEEL_DRIVE)
    diff.set_editor_property('front_rear_split', 0.40)
    vmc.set_editor_property('differential_setup', diff)

    # Steering Setup + clean speed-sensitive steering curve via import_text
    steer = vmc.get_editor_property('steering_setup')
    steer_text = (
        '(SteeringType=AngleRatio,AngleRatio=0.850000,'
        'SteeringCurve=(EditorCurveData=(Keys=('
        '(Time=0.000000,Value=1.000000),'
        '(Time=35.000000,Value=0.950000),'
        '(Time=70.000000,Value=0.650000),'
        '(Time=110.000000,Value=0.450000),'
        '(Time=160.000000,Value=0.350000)'
        '),DefaultValue=340282346638528859811704183484516925440.000000,'
        'PreInfinityExtrap=RCCE_Constant,PostInfinityExtrap=RCCE_Constant),ExternalCurve=None))'
    )
    steer.import_text(steer_text)
    vmc.set_editor_property('steering_setup', steer)

    # Input Rates (fast, direct linear arcade response)
    st_in = vmc.get_editor_property('steering_input_rate')
    st_in.set_editor_property('rise_rate', 8.5)
    st_in.set_editor_property('fall_rate', 12.0)
    st_in.set_editor_property('input_curve_function', unreal.InputFunctionType.LINEAR_FUNCTION)
    vmc.set_editor_property('steering_input_rate', st_in)

    th_in = vmc.get_editor_property('throttle_input_rate')
    th_in.set_editor_property('rise_rate', 12.0)
    th_in.set_editor_property('fall_rate', 14.0)
    th_in.set_editor_property('input_curve_function', unreal.InputFunctionType.LINEAR_FUNCTION)
    vmc.set_editor_property('throttle_input_rate', th_in)

    br_in = vmc.get_editor_property('brake_input_rate')
    br_in.set_editor_property('rise_rate', 14.0)
    br_in.set_editor_property('fall_rate', 16.0)
    br_in.set_editor_property('input_curve_function', unreal.InputFunctionType.LINEAR_FUNCTION)
    vmc.set_editor_property('brake_input_rate', br_in)

    hb_in = vmc.get_editor_property('handbrake_input_rate')
    hb_in.set_editor_property('rise_rate', 20.0)
    hb_in.set_editor_property('fall_rate', 20.0)
    hb_in.set_editor_property('input_curve_function', unreal.InputFunctionType.LINEAR_FUNCTION)
    vmc.set_editor_property('handbrake_input_rate', hb_in)

    # Keep TorqueControl / TargetRotationControl / StabilizeControl safely off for hill compatibility
    # (COM override Z=-40, rollbar 0.45, downforce 0.75, AWD+ABS+TC provide rock-solid anti-flip & arcade stability)

front_bp, rear_bp = set_and_verify_wheels()

car_bp = unreal.load_asset('/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar')
car_cdo = unreal.get_default_object(car_bp.generated_class())
car_vmc = car_cdo.get_editor_property('vehicle_movement_component')
tune_vmc(car_vmc)
unreal.BlueprintEditorLibrary.compile_blueprint(car_bp)

# Save ONLY our 3 modified vehicle Blueprint assets (NOT the level / NOT save_dirty_packages!)
s1 = unreal.EditorAssetLibrary.save_loaded_asset(front_bp, only_if_is_dirty=False)
s2 = unreal.EditorAssetLibrary.save_loaded_asset(rear_bp, only_if_is_dirty=False)
s3 = unreal.EditorAssetLibrary.save_loaded_asset(car_bp, only_if_is_dirty=False)
print(f"SAVED ASSETS: Front={s1}, Rear={s2}, CarBP={s3}")

# Verify live instance in L_Schlossberg matches CDO
actors = unreal.EditorLevelLibrary.get_all_level_actors()
for a in actors:
    if a.get_actor_label() == 'BP_Auto_Salzstrasse37':
        ivmc = a.get_editor_property('vehicle_movement_component')
        # Check if all properties propagated automatically from CDO
        print("\n=== LIVE INSTANCE VERIFICATION (BP_Auto_Salzstrasse37) ===")
        print("  mass:", ivmc.get_editor_property('mass'))
        print("  downforce:", ivmc.get_editor_property('downforce_coefficient'))
        print("  com_override:", ivmc.get_editor_property('enable_center_of_mass_override'), ivmc.get_editor_property('center_of_mass_override'))
        print("  inertia_tensor_scale:", ivmc.get_editor_property('inertia_tensor_scale'))
        print("  engine_setup:", ivmc.get_editor_property('engine_setup').export_text())
        print("  transmission_setup:", ivmc.get_editor_property('transmission_setup').export_text())
        print("  differential_setup:", ivmc.get_editor_property('differential_setup').export_text())
        print("  steering_setup:", ivmc.get_editor_property('steering_setup').export_text())
        print("  steering_input_rate:", ivmc.get_editor_property('steering_input_rate').export_text())
        print("  throttle_input_rate:", ivmc.get_editor_property('throttle_input_rate').export_text())
        print("  brake_input_rate:", ivmc.get_editor_property('brake_input_rate').export_text())
        print("  handbrake_input_rate:", ivmc.get_editor_property('handbrake_input_rate').export_text())

print("\n=== WHEEL VERIFICATION ===")
for name, bp_obj in [('Front', front_bp), ('Rear', rear_bp)]:
    wcdo = unreal.get_default_object(bp_obj.generated_class())
    print(f"[{name}] max_steer={wcdo.get_editor_property('max_steer_angle')}, "
          f"friction={wcdo.get_editor_property('friction_force_multiplier')}, "
          f"cornering={wcdo.get_editor_property('cornering_stiffness')}, "
          f"side_slip={wcdo.get_editor_property('side_slip_modifier')}, "
          f"brake={wcdo.get_editor_property('max_brake_torque')}, "
          f"handbrake={wcdo.get_editor_property('max_hand_brake_torque')}, "
          f"engine={wcdo.get_editor_property('affected_by_engine')}, "
          f"abs={wcdo.get_editor_property('abs_enabled')}, "
          f"tc={wcdo.get_editor_property('traction_control_enabled')}, "
          f"susp_raise={wcdo.get_editor_property('suspension_max_raise')}, "
          f"susp_drop={wcdo.get_editor_property('suspension_max_drop')}, "
          f"damp={wcdo.get_editor_property('suspension_damping_ratio')}, "
          f"spring={wcdo.get_editor_property('spring_rate')}, "
          f"rollbar={wcdo.get_editor_property('rollbar_scaling')}, "
          f"sweep={wcdo.get_editor_property('sweep_shape')}")
