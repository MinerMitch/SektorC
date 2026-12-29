
import unreal, math

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

stm = None
car = None
for a in eas.get_all_level_actors():
    if "SnowTrackManager" in a.get_class().get_name():
        stm = a
    elif "VehicleAdvSportsCar" in a.get_class().get_name():
        car = a

assert stm is not None, "Missing SnowTrackManager"
assert car is not None, "Missing Car"

car_loc = car.get_actor_location()
car_fwd = car.get_actor_forward_vector()
car_right = car.get_actor_right_vector()
print("CAR_LOC:", car_loc.x, car_loc.y, car_loc.z, "FWD:", car_fwd.x, car_fwd.y)

# First stamp_test_pattern_at to initialize rolling window, MPC, and GPU upload
center = unreal.Vector(car_loc.x + car_fwd.x * 200.0, car_loc.y + car_fwd.y * 200.0, car_loc.z)
stm.clear_all_tracks()
stm.stamp_test_pattern_at(center)

# Stamp long parallel tire tracks along the car's exact road direction
fwd2d_len = math.hypot(car_fwd.x, car_fwd.y) or 1.0
fwd2d = unreal.Vector2D(car_fwd.x / fwd2d_len, car_fwd.y / fwd2d_len)

for side in (-82.0, 82.0):
    p0 = car_loc + car_fwd * (-500.0) + car_right * side
    p1 = car_loc + car_fwd * (950.0) + car_right * side
    stm.stamp_tire_segment(p0, p1, 30.0, 1.0)

# Stamp a crisp footprint trail beside the car on the road & sidewalk
for i in range(18):
    t = -250.0 + i * 54.0
    lat = 195.0 + (14.0 if i % 2 == 0 else -14.0)
    fp = car_loc + car_fwd * t + car_right * lat
    stm.stamp_footprint(fp, fwd2d, 32.0, 15.0, 0.98)

# Call stamp_test_pattern_at one more time (Wait - that adds extra tracks, which is fine, AND triggers UploadBufferToGPU!)
stm.stamp_test_pattern_at(center)

# Position viewport camera for Shot 1: close low street angle looking across the deep snow & tire/foot tracks
cam1 = car_loc + car_fwd * 860.0 + car_right * 280.0 + unreal.Vector(0.0, 0.0, 220.0)
tgt1 = car_loc + car_fwd * 180.0 + car_right * 50.0 + unreal.Vector(0.0, 0.0, 10.0)
rot1 = unreal.MathLibrary.find_look_at_rotation(cam1, tgt1)
ues.set_level_viewport_camera_info(cam1, rot1)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge73\01_strasse_hoher_schnee_spuren.png")
print("SHOT1_TRIGGERED")

