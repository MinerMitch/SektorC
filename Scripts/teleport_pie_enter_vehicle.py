import unreal

gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
print("BEFORE", pawn.get_class().get_name(), "DRIVING", pc.is_driving_vehicle())
print("PROMPT", pc.has_active_interact_prompt(), pc.get_active_interact_prompt_text())

car = None
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
    if a.get_actor_label() == "BP_Auto_Salzstrasse37":
        car = a
        break
if not car:
    print("NO_CAR")
    raise SystemExit(1)

char = pawn if isinstance(pawn, unreal.Character) else None
if char:
    move = char.get_component_by_class(unreal.CharacterMovementComponent)
    if move:
        move.stop_movement_immediately()
        move.disable_movement()
    char.set_actor_enable_collision(False)
    char.set_actor_hidden_in_game(True)
    char.attach_to_actor(
        car,
        "None",
        unreal.AttachmentRule.SNAP_TO_TARGET,
        unreal.AttachmentRule.SNAP_TO_TARGET,
        unreal.AttachmentRule.KEEP_WORLD,
        False,
    )

pc.possess(car)
pc.set_view_target_with_blend(car, 0.35)
print("AFTER_PAWN", pc.get_pawn().get_class().get_name() if pc.get_pawn() else None)
print("DRIVING", pc.is_driving_vehicle())
loc = car.get_actor_location()
print("CAR %.1f %.1f %.1f" % (loc.x, loc.y, loc.z))
