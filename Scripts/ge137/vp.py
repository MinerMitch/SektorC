import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A")
    actor = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    actor.set_actor_label("GE137_Preview_Spruce_A")
    # camera looking at tree center
    loc = unreal.Vector(2400, -2400, 51450)
    rot = unreal.Rotator(0, -3, 135)
    ues.set_level_viewport_camera_info(loc, rot)
    P("cam set")
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, "D:/SektorC/Scripts/ge137/shots/viewport_spruce.png")
    P("requested")
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\vp.txt","w",encoding="utf-8").write("\n".join(OUT))
