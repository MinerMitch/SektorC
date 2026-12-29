
import unreal, json

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

out = {}

# 1. SnowTrackManager actor in level
stm = [a for a in actors if "SnowTrack" in a.get_name() or "SnowTrack" in a.get_class().get_name()]
out["snow_track_managers"] = []
for a in stm:
    d = {"name": a.get_name(), "class": a.get_class().get_name(), "loc": [a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z]}
    for prop in ["track_world_size_cm", "snow_depth_cm", "player_step_length_cm", "foot_lateral_offset_cm", "tire_width_cm", "snowfall_fill_time_sec", "npc_track_radius_cm"]:
        try:
            d[prop] = a.get_editor_property(prop)
        except Exception as e:
            d[prop] = str(e)
    out["snow_track_managers"].append(d)

# 2. Road & Sidewalk meshes
mesh_info = {}
for name in ["SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6", "SM_Strassen_Bordsteine_v6"]:
    found = [a for a in actors if name in a.get_name()]
    mesh_info[name] = []
    for a in found[:5]:
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc and smc.static_mesh:
            sm = smc.static_mesh
            mats = [m.get_path_name() if m else None for m in smc.get_materials()]
            nverts = -1
            ntris = -1
            try:
                mesh_ed = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
                nverts = mesh_ed.get_number_verts(sm, 0)
            except Exception:
                pass
            mesh_info[name].append({
                "actor": a.get_name(),
                "mesh": sm.get_path_name(),
                "num_verts": nverts,
                "mats": mats
            })
out["meshes"] = mesh_info

# 3. Landscape info
landscapes = [a for a in actors if isinstance(a, unreal.LandscapeProxy)]
out["landscapes"] = []
for l in landscapes:
    mat = l.get_editor_property("landscape_material")
    info = {"name": l.get_name(), "mat": mat.get_path_name() if mat else None}
    if isinstance(mat, unreal.MaterialInstance):
        info["parent"] = mat.parent.get_path_name() if mat.parent else None
        info["scalars"] = {str(p.parameter_info.name): p.parameter_value for p in mat.scalar_parameter_values}
    out["landscapes"].append(info)

# 4. MPC_SnowTracks
mpc = eal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
if mpc:
    vps = mpc.get_editor_property("vector_parameters")
    out["mpc_vectors"] = []
    for v in vps:
        try:
            dv = v.get_editor_property("default_value")
            out["mpc_vectors"].append({"name": str(v.get_editor_property("parameter_name")), "val": [dv.r, dv.g, dv.b, dv.a]})
        except Exception as e:
            out["mpc_vectors"].append({"err": str(e)})

# 5. RT_SnowTracks
rt = eal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
if rt:
    out["rt_info"] = {
        "size_x": rt.get_editor_property("size_x"),
        "size_y": rt.get_editor_property("size_y"),
        "fmt": str(rt.get_editor_property("render_target_format")),
        "addr_x": str(rt.get_editor_property("address_x")),
        "addr_y": str(rt.get_editor_property("address_y")),
    }

# 6. List /Game/SektorC/Materials/Winter_v2 and /Game/SektorC/Textures/Winter_v2
out["winter_v2_mats"] = eal.list_assets("/Game/SektorC/Materials/Winter_v2", recursive=True)
out["winter_v2_tex"] = eal.list_assets("/Game/SektorC/Textures/Winter_v2", recursive=True)

# 7. Check PlayerStart / Car location
starts = [a for a in actors if isinstance(a, unreal.PlayerStart) or "Vehicle" in a.get_class().get_name() or "Car" in a.get_name()]
out["starts"] = [{"name": a.get_name(), "class": a.get_class().get_name(), "loc": [round(a.get_actor_location().x,1), round(a.get_actor_location().y,1), round(a.get_actor_location().z,1)]} for a in starts[:10]]

print("DIAG_JSON_START")
print(json.dumps(out, indent=2, default=str))
print("DIAG_JSON_END")


