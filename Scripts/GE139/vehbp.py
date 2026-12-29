import unreal
paths = [
 "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
 "/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar",
 "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
 "/Game/SektorC/UE5_AAA_Upgrade/Vehicles/BP_SektorC_Offroad_Patrol",
 "/Game/CitySampleVehicles/Blueprint/BP_Vehicle",
 "/Game/CitySampleVehicles/vehicle02_Car/BP_vehicle02_Car",
 "/Game/CitySampleVehicles/vehicle01_Van/BP_vehicle01_Van",
]
for p in paths:
    bp = unreal.EditorAssetLibrary.load_asset(p)
    if not bp:
        print("MISSING", p); continue
    gc = unreal.EditorAssetLibrary.load_blueprint_class(p)
    cdo = unreal.get_default_object(gc)
    info = {}
    for prop in ["auto_possess_player", "auto_possess_ai", "ai_controller_class"]:
        try:
            info[prop] = str(cdo.get_editor_property(prop))
        except Exception as e:
            info[prop] = "n/a"
    mesh = None
    try:
        sm = cdo.get_editor_property("mesh")
        if sm:
            sk = sm.get_editor_property("skeletal_mesh_asset")
            mesh = sk.get_path_name() if sk else None
    except Exception as e:
        mesh = "err " + str(e)
    print("CDO|%s|%s|mesh=%s" % (p, info, mesh))

# graphs / input hints via generated class components
for p in ["/Game/CitySampleVehicles/Blueprint/BP_Vehicle", "/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar", "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase"]:
    gc = unreal.EditorAssetLibrary.load_blueprint_class(p)
    cdo = unreal.get_default_object(gc)
    comps = cdo.get_components_by_class(unreal.ActorComponent)
    print("COMPS", p, [c.get_class().get_name() + ":" + c.get_name() for c in comps])
