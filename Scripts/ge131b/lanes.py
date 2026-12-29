import unreal, math, json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if 'Salzstrasse' in lab and ('Lane' in lab or 'Sidewalk' in lab):
        for c in a.get_components_by_class(unreal.SplineComponent):
            n=c.get_number_of_spline_points()
            pts=[]
            L=c.get_spline_length()
            for s in range(0, int(L)+1, 500):
                p=c.get_location_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD)
                if -22000<p.x<-12000 and -10000<p.y<-2000: pts.append((round(p.x),round(p.y),round(p.z)))
            print('SPLINE', lab, n, round(L), pts)
    if lab.startswith('SM_Salz_GE111_Car') or lab.startswith('GE127_TrafficVeh'):
        l=a.get_actor_location()
        if -23000<l.x<-12000 and -10000<l.y<-1000:
            o,e=a.get_actor_bounds(False)
            print('CAR', lab, round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw,1))
for lab in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37'):
    for a in eas.get_all_level_actors():
        if a.get_actor_label()==lab:
            o,e=a.get_actor_bounds(False); print('PV', lab, a.get_actor_location(), a.get_actor_rotation(), 'ext', e)
            print('  cls', a.get_class().get_path_name())

