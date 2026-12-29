import unreal, math

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
vol = [a for a in EAS.get_all_level_actors() if a.get_actor_label() == "SC_PCG_Schlossberg_Gras"][0]
origin, extent = vol.get_actor_bounds(False)
print(f"PCG_VOL bounds: origin={origin}, extent={extent}")
print(f"  X=[{origin.x-extent.x:.0f}, {origin.x+extent.x:.0f}], Y=[{origin.y-extent.y:.0f}, {origin.y+extent.y:.0f}], Z=[{origin.z-extent.z:.0f}, {origin.z+extent.z:.0f}]")

car_pos = unreal.Vector(-16046.0, -7234.0, 1953.0)
isms = vol.get_components_by_class(unreal.InstancedStaticMeshComponent)
min_d = 1e9
nearest = None
min_x = min_y = min_z = 1e9
max_x = max_y = max_z = -1e9
within_100m = 0
within_200m = 0

for ism in isms:
    cnt = ism.get_instance_count()
    for i in range(cnt):
        p = ism.get_instance_transform(i, True).translation
        min_x, max_x = min(min_x, p.x), max(max_x, p.x)
        min_y, max_y = min(min_y, p.y), max(max_y, p.y)
        min_z, max_z = min(min_z, p.z), max(max_z, p.z)
        d = math.hypot(p.x - car_pos.x, p.y - car_pos.y)
        if d < min_d:
            min_d = d
            nearest = (p.x, p.y, p.z)
        if d < 10000: within_100m += 1
        if d < 20000: within_200m += 1

print(f"GRASS_BBOX: X=[{min_x:.0f}, {max_x:.0f}], Y=[{min_y:.0f}, {max_y:.0f}], Z=[{min_z:.0f}, {max_z:.0f}]")
print(f"NEAREST_TO_CAR: {min_d/100:.1f} m at {nearest}")
print(f"WITHIN_100M_OF_CAR = {within_100m}, WITHIN_200M_OF_CAR = {within_200m}")
