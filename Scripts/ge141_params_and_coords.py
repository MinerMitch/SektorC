import unreal

mel = unreal.MaterialEditingLibrary
for p in [
    '/Game/WaterMaterials/Materials/M_Lake',
    '/Game/WaterMaterials/Materials/M_River',
    '/Game/WaterPlane/Lake/Materials/M_LakeWater_01',
    '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater',
]:
    m = unreal.load_asset(p)
    if not m:
        continue
    print(f"=== ALL PARAMS {p} ===")
    sc = [(str(n), round(mel.get_material_default_scalar_parameter_value(m, n), 4)) for n in mel.get_scalar_parameter_names(m)]
    vc = [(str(n), [round(v.r,3), round(v.g,3), round(v.b,3), round(v.a,3)]) for n in mel.get_vector_parameter_names(m) for v in [mel.get_material_default_vector_parameter_value(m, n)]]
    print("  SCALARS_COUNT:", len(sc))
    for i in range(0, len(sc), 10):
        print("   ", sc[i:i+10])
    print("  VECTORS:", vc)

# Check UV bounds & sample locations for Slot 0 (Wasser) and Slot 1 (Wasser_Bachlaeufe) + find bridges near center (|x|<60000, |y|<60000)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl in ('HISM_GTA_Bruecken_Stein', 'HISM_GTA_Bruecken_Fussgaenger'):
        hism = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        if hism:
            cnt = hism.get_instance_count()
            print(f"=== {lbl} ({cnt} instances) near center ===")
            shown = 0
            for i in range(cnt):
                tf = hism.get_instance_transform(i, world_space=True)
                loc = tf.translation
                if abs(loc.x) < 60000 and abs(loc.y) < 60000:
                    print(f"  inst[{i}] loc=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f})")
                    shown += 1
                    if shown >= 12:
                        break

# Also check player vehicles current locations so we know where cars are
print("=== PLAYER VEHICLES & PLAYERSTART ===")
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if any(k in lbl for k in ['BP_Auto_', 'BP_SektorC_Offroad', 'BP_Offroad_', 'SC_PlayerStart']):
        loc = a.get_actor_location()
        print(f"  {lbl} ({a.get_class().get_name()}) loc=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f})")
