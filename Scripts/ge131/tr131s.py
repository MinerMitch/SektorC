import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def lab(a):
    try: return a.get_actor_label()
    except Exception: return str(a)
for x,y in [(-20800,-3000),(-19827,-2908),(-19222,-3366),(-20300,-2600),(-19500,-3100),(-20000,-2400)]:
    ign=[]; out=[]
    for k in range(4):
        t=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,4000), unreal.Vector(x,y,0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign, unreal.DrawDebugTrace.NONE, True)
        if not t: break
        d=t.to_tuple(); a=d[9]; out.append((lab(a), round(d[4].z)))
        if a: ign.append(a)
    print(x,y,out)
