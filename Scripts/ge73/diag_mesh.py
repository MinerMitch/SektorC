
import unreal, json

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()
mesh_ed = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

road_actors = []
for a in actors:
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    if not smc or not smc.static_mesh:
        continue
    sm_name = smc.static_mesh.get_name()
    if any(k in sm_name for k in ["Fahrbahn", "Buergersteig", "Bordstein", "Strassen"]):
        mats = [m.get_path_name() if m else None for m in smc.get_materials()]
        road_actors.append({
            "actor": a.get_name(),
            "label": a.get_actor_label(),
            "mesh": smc.static_mesh.get_path_name(),
            "verts": mesh_ed.get_number_verts(smc.static_mesh, 0),
            "mats": mats
        })

# Check M_Landscape_SektorC Custom nodes / SnowTrack usage
m_land = eal.load_asset("/Game/SektorC/Materials/M_Landscape_SektorC")
land_info = {"loaded": bool(m_land)}
if m_land:
    land_info["scalars"] = [str(n) for n in mel.get_scalar_parameter_names(m_land)]
    land_info["vectors"] = [str(n) for n in mel.get_vector_parameter_names(m_land)]
    land_info["textures"] = [str(n) for n in mel.get_texture_parameter_names(m_land)]

# Check MI_Buergersteig_Winter parameters
mi_sw = eal.load_asset("/Game/SektorC/Materials/Winter_v2/MI_Buergersteig_Winter")
sw_info = {}
if mi_sw:
    sw_info["scalars"] = {str(p.parameter_info.name): p.parameter_value for p in mi_sw.scalar_parameter_values}

print("MESH_JSON_START")
print(json.dumps({"road_actors": road_actors, "land_info": land_info, "sw_info": sw_info}, indent=2, default=str))
print("MESH_JSON_END")

