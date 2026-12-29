import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
ign=[pawn]+list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn))
def lab(a):
    try: return a.get_actor_label()[:18]
    except Exception: return str(a)[:30]
for x in range(-21000,-16500,500):
  row=[]
  for y in range(-5500,-1500,500):
    z0=4000; hits=[]
    for n in range(4):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-1000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; hits.append((lab(a), round(t[4].z)))
        if a: ign.append(a)
        z0=t[4].z-0.5
    row.append("%d:%s"%(y, hits[:2]))
  print(x, " | ".join(row))
