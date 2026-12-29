import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
print('pawn', pawn.get_actor_label(), pawn.get_actor_location())
cm=pawn.get_component_by_class(unreal.CharacterMovementComponent)
print('mode', cm.get_editor_property('movement_mode'))
start=pawn.get_actor_location()
hit=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(start.x,start.y,start.z+50), unreal.Vector(start.x,start.y,start.z-400), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pawn], unreal.DrawDebugTrace.NONE, True)
t=hit.to_tuple()
comp=t[9]
print('below', comp.get_owner().get_actor_label() if comp else None, comp.get_name() if comp else None, t[4])
imc=unreal.load_asset('/Game/Input/IMC_Default')
try:
    maps=list(imc.get_editor_property('default_key_mappings').get_editor_property('mappings'))
except Exception:
    maps=list(imc.get_editor_property('mappings'))
for mp in maps:
    a=mp.get_editor_property('action'); k=mp.get_editor_property('key')
    print('  imc', a.get_name() if a else None, k.get_editor_property('key_name'))
