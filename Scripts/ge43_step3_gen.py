import unreal, time

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
vol = None
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "SC_PCG_Schlossberg_Gras":
        vol = a
        break

pcg_comp = vol.get_editor_property("pcg_component")
print("PCGComponent generate methods:", [m for m in dir(pcg_comp) if "gen" in m.lower() or "clean" in m.lower() or "refresh" in m.lower()])

if hasattr(pcg_comp, "generate"):
    pcg_comp.generate(True)
elif hasattr(pcg_comp, "generate_local"):
    pcg_comp.generate_local(True)

# Tick editor briefly if PCG is async
for i in range(15):
    isms = vol.get_components_by_class(unreal.InstancedStaticMeshComponent)
    total = sum(ism.get_instance_count() for ism in isms)
    if total > 0:
        break
    time.sleep(0.5)

isms = vol.get_components_by_class(unreal.InstancedStaticMeshComponent)
total_inst = 0
road_near_car = 0
near_salz_park = 0
car_pos = unreal.Vector(-16046.0, -7234.0, 1953.0)
for ism in isms:
    cnt = ism.get_instance_count()
    total_inst += cnt
    sm = ism.static_mesh
    print(f"  ISM {sm.get_name() if sm else 'None'}: {cnt} instances")
    for idx in range(cnt):
        t = ism.get_instance_transform(idx, True)
        dx = t.translation.x - car_pos.x
        dy = t.translation.y - car_pos.y
        d2 = dx*dx + dy*dy
        if d2 < 350.0*350.0:
            road_near_car += 1
        if d2 < 5000.0*5000.0:
            near_salz_park += 1

print(f"TOTAL_PCG_INSTANCES = {total_inst}")
print(f"INSTANCES_WITHIN_3.5M_OF_CAR = {road_near_car}")
print(f"INSTANCES_WITHIN_50M_OF_CAR = {near_salz_park}")
