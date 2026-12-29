import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
out = {"t": unreal.GameplayStatics.get_time_seconds(gw)}
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
out["pawn"] = str(pawn.get_actor_location())
veh = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SektorCTrafficVehicle)
ped = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SektorCPedestrian)
out["veh_count"] = len(veh); out["ped_count"] = len(ped)
out["veh"] = {a.get_name(): [a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z] for a in veh}
out["ped"] = {a.get_name(): [a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z] for a in ped}
prev = globals().get("_snap")
import builtins
prev = getattr(builtins, "_ge128_snap", None)
if prev:
    def moved(k):
        d = []
        for n, p in out[k].items():
            if n in prev[k]:
                q = prev[k][n]
                d.append(((p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2) ** 0.5)
        return d
    dv = moved("veh"); dp = moved("ped")
    out["dt"] = out["t"] - prev["t"]
    out["veh_moved"] = sum(1 for x in dv if x > 5.0); out["veh_max_cm"] = round(max(dv), 1) if dv else 0
    out["ped_moved"] = sum(1 for x in dp if x > 5.0); out["ped_max_cm"] = round(max(dp), 1) if dp else 0
    out["pawn_prev"] = prev["pawn"]
builtins._ge128_snap = out
print({k: v for k, v in out.items() if k not in ("veh", "ped")})
