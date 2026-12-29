
import unreal

car_bp = unreal.load_asset('/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar')
car_cdo = unreal.get_default_object(car_bp.generated_class())
cvmc = car_cdo.get_editor_property('vehicle_movement_component')

print("=== CDO AFTER COMPILE ===")
print("  mass:", cvmc.get_editor_property('mass'))
print("  engine_setup:", cvmc.get_editor_property('engine_setup').export_text())
print("  transmission_setup:", cvmc.get_editor_property('transmission_setup').export_text())
print("  differential_setup:", cvmc.get_editor_property('differential_setup').export_text())
print("  steering_setup:", cvmc.get_editor_property('steering_setup').export_text())
print("  steering_input_rate:", cvmc.get_editor_property('steering_input_rate').export_text())
print("  throttle_input_rate:", cvmc.get_editor_property('throttle_input_rate').export_text())
