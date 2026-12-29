
import unreal, json
from collections import Counter
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
pts=json.load(open(r"D:\SektorC\Scripts\ge130\samplepts.json"))
cnt=Counter(); bad=[]
for m,x,y,z in pts:
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,60000.0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not hs: cnt[(m,"none")]+=1; continue
    t=hs[0].to_tuple(); a=t[9]; lb=a.get_actor_label() if a else "?"
    cnt[(m,lb)]+=1
    if not lb.startswith("GE118"):
        bad.append((m,x,y,round(t[4].z,1),z,lb))
for k,v in sorted(cnt.items()): print(k,v)
json.dump(bad, open(r"D:\SektorC\Scripts\ge130\badtop.json","w"))
print("bad", len(bad))
for b in bad[:80]: print(b)
