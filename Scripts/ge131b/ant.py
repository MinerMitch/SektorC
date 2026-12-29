import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in ('HISM_NWO_Reused_Haus_05','HISM_AAA_Dachantenne','HISM_AAA_Schornstein'):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i, True); l=t.translation
                if math.hypot(l.x+144800,l.y+89700)<5000:
                    r=t.rotation.rotator()
                    print(lab, i, round(l.x), round(l.y), round(l.z), round(r.yaw,1), round(r.pitch,1), round(r.roll,1), [round(t.scale3d.x,2),round(t.scale3d.y,2),round(t.scale3d.z,2)])
            if lab=='HISM_AAA_Dachantenne':
                bb=c.static_mesh.get_bounding_box(); print('ant bb', bb.min, bb.max, [m.get_name() if m else None for m in [c.get_material(j) for j in range(c.get_num_materials())]])

