import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
m=car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
print("hb", m.get_handbrake_input(), "thr", m.get_throttle_input(), "brk", m.get_brake_input(), "gear", m.get_current_gear(), "engine", m.get_engine_rotation_speed())
p0=car.get_actor_location()
st={"h":None,"n":0,"maxv":0}
def tick(dt):
    st["n"]+=1
    if st["n"]<40:
        m.set_handbrake_input(False); m.set_brake_input(0.0); m.set_throttle_input(1.0)
    else:
        m.set_throttle_input(0.0); m.set_brake_input(1.0)
    st["maxv"]=max(st["maxv"], car.get_velocity().length())
    if st["n"]>=60:
        unreal.unregister_slate_post_tick_callback(st["h"])
        p1=car.get_actor_location()
        print("DRIVE dist", round(((p1.x-p0.x)**2+(p1.y-p0.y)**2)**0.5), "maxspeed", round(st["maxv"]), "ticks", st["n"], p1)
st["h"]=unreal.register_slate_post_tick_callback(tick)
