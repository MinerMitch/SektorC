import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

def hits_of(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x,y,3000), unreal.Vector(x,y,-500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not hits: return "-"
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        lab = actor.get_actor_label() if actor else "?"
        if any(k in lab for k in ("Baum","Gras","Bush","WaterVolume")): continue
        mat = ""
        comp = d.get("hit_component")
        face = d.get("face_index")
        try:
            if comp and face is not None and face >= 0 and hasattr(comp, "get_material_from_collision_face_index"):
                m, sec = comp.get_material_from_collision_face_index(face)
                if m: mat = m.get_name().replace("MI_Parkweg_Kies_Sommer","KIES").replace("M_GTA_Bridge_Concrete","BETON")[:12]
        except Exception:
            pass
        short = lab.replace("SC_Landscape_Schlossberg","L").replace("SM_Strassen_Fahrbahn_v6","P").replace("HISM_GTA_Bruecken_Fussgaenger","B")
        out.append("%s%.0f%s" % (short, d["impact_point"].z, ("/"+mat if mat else "")))
    return ",".join(out[:2]) if out else "-"

acrosses = [-200,-100,0,100,200]
print("along", acrosses)
for along in list(range(-1400, -350, 50)) + list(range(250, 700, 50)):
    row = []
    for across in acrosses:
        x = 27858 + ax[0]*along + px[0]*across
        y = -3227 + ax[1]*along + px[1]*across
        row.append(hits_of(x, y))
    print(along, " | ".join(row))
