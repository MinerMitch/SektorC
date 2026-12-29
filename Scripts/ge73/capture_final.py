
import unreal, os, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
stm=car=ppv=None
for a in eas.get_all_level_actors():
    c=a.get_class().get_name()
    if "SnowTrackManager" in c: stm=a
    elif "VehicleAdvSportsCar" in c: car=a
    elif c=="PostProcessVolume" and ("Noir" in a.get_actor_label() or a.unbound): ppv=a
    elif c=="SceneCapture2D": a.destroy_actor()
L=car.get_actor_location(); F=car.get_actor_forward_vector(); R=car.get_actor_right_vector()
fl=math.hypot(F.x,F.y) or 1; f2=unreal.Vector2D(F.x/fl,F.y/fl)
stm.clear_all_tracks()
for s in (-82.0,82.0):
    stm.stamp_tire_segment(L+F*(-500.0)+R*s, L+F*950.0+R*s, 30.0, 1.0)
for i in range(18):
    stm.stamp_footprint(L+F*(-250.0+i*54.0)+R*(195.0+(14.0 if i%2==0 else -14.0)), f2, 32.0, 15.0, 0.98)
stm.stamp_test_pattern_at(L+F*200.0)
out=r"D:\SektorC\Screenshots\ge73"
rt=unreal.RenderingLibrary.create_render_target2d(world,1280,720,unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D,unreal.Vector(0,0,0),unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cc.capture_every_frame=False; cc.capture_on_movement=False; cc.fov_angle=65.0
if ppv:
    s=ppv.settings
    s.override_dynamic_global_illumination_method=True
    s.dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.NONE
    s.override_reflection_method=True
    s.reflection_method=unreal.ReflectionMethod.NONE
    cc.post_process_settings=s; cc.post_process_blend_weight=1.0
def snap(c,t,fn):
    cap.set_actor_location_and_rotation(c,unreal.MathLibrary.find_look_at_rotation(c,t),False,True)
    for _ in range(5): cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(world,rt,out,fn); print("CAP",fn)
snap(L+F*860.0+R*280.0+unreal.Vector(0,0,220), L+F*180.0+R*50.0+unreal.Vector(0,0,10), "01_strasse_hoher_schnee_spuren.png")
snap(L+F*(-780.0)+R*(-420.0)+unreal.Vector(0,0,580), L+F*550.0+R*140.0+unreal.Vector(0,0,20), "02_strasse_gehweg_uebersicht.png")
cap.destroy_actor()
stm.clear_all_tracks()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
print("DIRTY", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))

