
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
vis = unreal.load_asset("/Game/SektorC/LeipzigRouteFix_GE129/SM_GE129_Gelaende_West_CollFix")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_Gelaende_West":
        c = a.get_components_by_class(unreal.StaticMeshComponent)[0]
        c.set_static_mesh(vis)
        print("assigned", c.static_mesh.get_path_name(), [ (c.get_material(i).get_name() if c.get_material(i) else None) for i in range(c.get_num_materials())])
def one(x,y,z0,z1):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,z1), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t=h.to_tuple()
    if not t[0]: return None
    return (round(t[4].z,1), (t[9].get_actor_label() if t[9] else "?")[:30])
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(5):
        h=one(x,y,z0,-20000.0)
        if not h: break
        out.append(h); z0=h[0]-2
    return out
for p in [(-69803,-31888), (-71263,-32812), (-71425,-33304), (-71910,-34779), (-72665,-34158), (-109753,-54424)]:
    print(p, stack(*p))
