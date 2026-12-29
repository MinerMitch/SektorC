import unreal,json
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
acts=EAS.get_all_level_actors()
dn=[a for a in acts if a.get_class().get_name()=='SektorCDayNightManager'][0]
orig=dn.get_editor_property('time_of_day_hours'); open(r'D:\SektorC\Scripts\_ge64_orig.txt','w').write(str(orig)); print("ORIG",orig)
sky=[a for a in acts if isinstance(a,unreal.SkyLight)][0].light_component
fog=[a for a in acts if isinstance(a,unreal.ExponentialHeightFog)][0].component
sun=dn.get_editor_property('sun_light').light_component
for t in [9.0,12.0,15.5,15.833,16.333,17.0,21.0]:
    dn.call_method('SetTimeOfDay',args=(t,))
    print(t, "sky",round(sky.intensity,3),"skyIL",round(sky.indirect_lighting_intensity,2),"lower",sky.lower_hemisphere_color, "sunI",round(sun.intensity,2),"sunIL",round(sun.indirect_lighting_intensity,2),"fog",fog.fog_inscattering_luminance if hasattr(fog,'fog_inscattering_luminance') else fog.get_editor_property('fog_inscattering_luminance'))
for p in [a for a in acts if isinstance(a,unreal.PostProcessVolume)]:
    s=p.settings
    print("PPV",p.get_actor_label(),s.auto_exposure_method,s.auto_exposure_bias,s.auto_exposure_min_brightness,s.auto_exposure_max_brightness,s.override_auto_exposure_bias)
dn.call_method('SetTimeOfDay',args=(15.9167,))
UES.set_level_viewport_camera_info(unreal.Vector(9114,-8610,1720),unreal.Rotator(0,6,-145))
LES.editor_set_viewport_realtime(True)
unreal.AutomationLibrary.take_high_res_screenshot(1280,720,r"D:\SektorC\Screenshots\ge64_daemmerung.png")


