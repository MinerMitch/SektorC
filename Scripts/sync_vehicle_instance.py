
import unreal

car_bp = unreal.load_asset('/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar')
car_cdo = unreal.get_default_object(car_bp.generated_class())
cvmc = car_cdo.get_editor_property('vehicle_movement_component')

actors = unreal.EditorLevelLibrary.get_all_level_actors()
found = 0
for a in actors:
    if isinstance(a, unreal.WheeledVehiclePawn) or a.get_actor_label() == 'BP_Auto_Salzstrasse37':
        found += 1
        ivmc = a.get_editor_property('vehicle_movement_component')
        ivmc.modify()
        # Copy all tuned properties & structs from CDO to the live instance
        for prop in [
            'mass', 'drag_coefficient', 'downforce_coefficient',
            'enable_center_of_mass_override', 'center_of_mass_override',
            'inertia_tensor_scale', 'reverse_as_brake',
            'engine_setup', 'transmission_setup', 'differential_setup', 'steering_setup',
            'steering_input_rate', 'throttle_input_rate', 'brake_input_rate', 'handbrake_input_rate'
        ]:
            ivmc.set_editor_property(prop, cvmc.get_editor_property(prop))

        print(f"=== VERIFIED LIVE INSTANCE: {a.get_actor_label()} ({a.get_name()}) ===")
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

        # Verify exact parity with CDO
        all_match = True
        for sub in ['engine_setup', 'transmission_setup', 'differential_setup', 'steering_setup',
                    'steering_input_rate', 'throttle_input_rate', 'brake_input_rate', 'handbrake_input_rate']:
            if ivmc.get_editor_property(sub).export_text() != cvmc.get_editor_property(sub).export_text():
                print("  MISMATCH ON:", sub)
                all_match = False
        print("  ALL_STRUCTS_MATCH_CDO:", all_match)

print("TOTAL_VEHICLES_UPDATED:", found)
