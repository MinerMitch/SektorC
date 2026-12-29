import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
for x in range(-21000, -12000, 500):
    row=[]
    for y in range(-10000, -2500, 250):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(float(x),float(y),8000.0), unreal.Vector(float(x),float(y),-2000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [car], unreal.DrawDebugTrace.NONE, True)
        if h and h.to_tuple()[0]:
            t=h.to_tuple()
            lab=t[9].get_actor_label() if t[9] else '?'
            if 'Corridor' in lab or 'Fahrbahn' in lab:
                row.append(str(y)+':'+str(round(t[4].z)))
    print(x, ' '.join(row))
