import unreal, math, json
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=None
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    if a.get_actor_label()=="BP_Auto_Salzstrasse37": car=a
if pc.get_controlled_pawn() != car:
    pc.possess(car)
cfg=json.load(open("C:/Users/heini/ge133_stage/place.json"))
tx,ty=cfg["x"],cfg["y"]
osm=json.load(open("D:/SektorC/Scripts/ge132/osm_projected_ue.json"))
def pts_of(wd):
    if isinstance(wd, dict):
        for k in ("pts","points","pts_z"):
            if k in wd: return wd[k]
    return wd
best=(1e18,None,None)
for key in cfg.get("ways", ["A4","A72","motorway_link","Leipziger"]):
    for wd in osm[key]:
        pts=pts_of(wd)
        for i in range(len(pts)-1):
            x,y=pts[i][0],pts[i][1]
            d=math.hypot(x-tx,y-ty)
            if d<best[0]:
                best=(d,(x,y),(pts[i+1][0]-x,pts[i+1][1]-y))
(px,py),(dx,dy)=best[1],best[2]
if cfg.get("snap", True) is False:
    px,py=tx,ty
if "yaw" in cfg:
    yaw=cfg["yaw"]
else:
    yaw=math.degrees(math.atan2(dy,dx))
    if cfg.get("flip"): yaw+=180
def trace(x,y):
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,30000.0), unreal.Vector(x,y,-5000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [car], unreal.DrawDebugTrace.NONE, True)
    if h and h.to_tuple()[0]:
        t=h.to_tuple(); return t[4].z, (t[9].get_owner().get_actor_label() if (t[9] and t[9].get_owner()) else "?")
    return None,None
z,lbl=trace(px,py)
print("PLACE", cfg["name"], round(px), round(py), "z", z, lbl, "yaw", round(yaw,1), "dist_to_osm", round(best[0]))
car.set_actor_location_and_rotation(unreal.Vector(px,py,(z or 2500)+60.0), unreal.Rotator(0.0,0.0,yaw), False, True)
m=car.get_component_by_class(unreal.SkeletalMeshComponent)
if m:
    try:
        m.set_physics_linear_velocity(unreal.Vector(0,0,0), False)
        m.set_physics_angular_velocity_in_degrees(unreal.Vector(0,0,0), False)
    except Exception as e: print("vel err", e)
print("controlled", pc.get_controlled_pawn().get_actor_label())

