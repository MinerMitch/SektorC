import unreal

ASSET_TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# 1. Create PCG Graph /Game/SektorC/PCG/PCG_Schlossberg_Gras
graph_pkg = "/Game/SektorC/PCG"
graph_name = "PCG_Schlossberg_Gras"
graph_path = f"{graph_pkg}/{graph_name}"

if EAL.does_asset_exist(graph_path):
    EAL.delete_asset(graph_path)

graph = ASSET_TOOLS.create_asset(graph_name, graph_pkg, unreal.PCGGraph, unreal.PCGGraphFactory())
if not graph:
    raise RuntimeError("Failed to create PCGGraph")

def add_node(settings_cls, pos_x, pos_y, title=None):
    node, settings = graph.add_node_of_type(settings_cls)
    node.set_node_position(pos_x, pos_y)
    if title:
        node.node_title = title
    return node, settings

def make_attr_filter(attr_name, op, float_val, px, py, title):
    node, st = add_node(unreal.PCGAttributeFilteringSettings, px, py, title)
    ta = unreal.PCGAttributePropertyInputSelector()
    ta.set_from_string(attr_name)
    st.set_editor_property("target_attribute", ta)
    st.set_editor_property("operator", op)
    st.set_editor_property("use_constant_threshold", True)
    at = st.get_editor_property("attribute_types")
    at.set_editor_property("type", unreal.PCGMetadataTypes.FLOAT)
    at.set_editor_property("float_value", float_val)
    at.set_editor_property("double_value", float_val)
    st.set_editor_property("attribute_types", at)
    st.set_editor_property("warn_on_data_missing_attribute", False)
    return node, st

# Nodes
n_land, s_land = add_node(unreal.PCGGetLandscapeSettings, -1400, 0, "GetLandscapeData")
sp = s_land.get_editor_property("sampling_properties")
sp.set_editor_property("get_layer_weights", True)
s_land.set_editor_property("sampling_properties", sp)

n_surf, s_surf = add_node(unreal.PCGSurfaceSamplerSettings, -1100, 0, "SurfaceSampler")
s_surf.set_editor_property("points_per_squared_meter", 0.25)
s_surf.set_editor_property("looseness", 1.0)
s_surf.set_editor_property("point_extents", unreal.Vector(42.0, 42.0, 42.0))

OP = unreal.PCGAttributeFilterOperator
# Filter out Roads, Paths, Water, Urban Basis, and below-water Z
n_f_str, _ = make_attr_filter("Strassen", OP.LESSER, 0.15, -800, 0, "Filter_NoStrassen")
n_f_weg, _ = make_attr_filter("Wege", OP.LESSER, 0.15, -550, 0, "Filter_NoWege")
n_f_was, _ = make_attr_filter("Wasser", OP.LESSER, 0.15, -300, 0, "Filter_NoWasser")
n_f_bas, _ = make_attr_filter("Basis", OP.LESSER, 0.45, -50, 0, "Filter_OnlyGreenLayers")
n_f_z, _ = make_attr_filter("$Position.Z", OP.GREATER, 320.0, 200, 0, "Filter_AboveSchlossteich")

# Density Noise & Density Filter for organic patches
n_noise, s_noise = add_node(unreal.PCGDensityNoiseSettings, 450, 0, "DensityNoise")
s_noise.set_editor_property("noise_min", 0.0)
s_noise.set_editor_property("noise_max", 1.0)

n_dfilt, s_dfilt = add_node(unreal.PCGDensityFilterSettings, 700, 0, "DensityFilter")
s_dfilt.set_editor_property("lower_bound", 0.30)
s_dfilt.set_editor_property("upper_bound", 1.0)

# Transform Points (random yaw, scale, slight tilt & ground seat)
n_xform, s_xform = add_node(unreal.PCGTransformPointsSettings, 950, 0, "TransformPoints")
s_xform.set_editor_property("offset_min", unreal.Vector(0.0, 0.0, -4.0))
s_xform.set_editor_property("offset_max", unreal.Vector(0.0, 0.0, -1.0))
s_xform.set_editor_property("rotation_min", unreal.Rotator(-6.0, 0.0, -6.0))
s_xform.set_editor_property("rotation_max", unreal.Rotator(6.0, 360.0, 6.0))
s_xform.set_editor_property("scale_min", unreal.Vector(0.75, 0.75, 0.75))
s_xform.set_editor_property("scale_max", unreal.Vector(1.45, 1.45, 1.45))
s_xform.set_editor_property("uniform_scale", True)

# Static Mesh Spawner
n_spawn, s_spawn = add_node(unreal.PCGStaticMeshSpawnerSettings, 1250, 0, "StaticMeshSpawner")
s_spawn.set_mesh_selector_type(unreal.PCGMeshSelectorWeighted)
selector = s_spawn.get_editor_property("mesh_selector_instance")

mesh_weights = [
    ("/Game/SektorC/PCG/Meshes/SM_PCG_Gras_Lang", 45),
    ("/Game/SektorC/PCG/Meshes/SM_PCG_Gras_Kurz", 35),
    ("/Game/SektorC/PCG/Meshes/SM_PCG_Wildkraut", 15),
    ("/Game/SektorC/PCG/Meshes/SM_PCG_Kiesel_Gruppe", 5),
]
entries = []
for mpath, w in mesh_weights:
    sm = EAL.load_asset(mpath)
    if not sm:
        raise RuntimeError(f"Missing mesh {mpath}")
    entry = unreal.PCGMeshSelectorWeightedEntry()
    entry.set_editor_property("weight", w)
    desc = entry.get_editor_property("descriptor")
    desc.set_editor_property("static_mesh", sm)
    desc.set_editor_property("instance_start_cull_distance", 6000)
    desc.set_editor_property("instance_end_cull_distance", 9500)
    desc.set_editor_property("cast_shadow", True)
    entry.set_editor_property("descriptor", desc)
    entries.append(entry)

selector.set_editor_property("mesh_entries", entries)

# Connect edges
graph.add_edge(n_land, "Out", n_surf, "Surface")
graph.add_edge(n_surf, "Out", n_f_str, "In")
graph.add_edge(n_f_str, "InsideFilter", n_f_weg, "In")
graph.add_edge(n_f_weg, "InsideFilter", n_f_was, "In")
graph.add_edge(n_f_was, "InsideFilter", n_f_bas, "In")
graph.add_edge(n_f_bas, "InsideFilter", n_f_z, "In")
graph.add_edge(n_f_z, "InsideFilter", n_noise, "In")
graph.add_edge(n_noise, "Out", n_dfilt, "In")
graph.add_edge(n_dfilt, "Out", n_xform, "In")
graph.add_edge(n_xform, "Out", n_spawn, "In")
graph.add_edge(n_spawn, "Out", graph.get_output_node(), "Out")

EAL.save_asset(graph_path)
print("SAVED_PCG_GRAPH:", graph_path)

# 2. Place or replace SC_PCG_Schlossberg_Gras PCGVolume in folder 03_Vegetation
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "SC_PCG_Schlossberg_Gras":
        EAS.destroy_actor(a)

vol = EAS.spawn_actor_from_class(unreal.PCGVolume, unreal.Vector(-2000.0, 2000.0, 1500.0))
vol.set_actor_label("SC_PCG_Schlossberg_Gras")
vol.set_folder_path("03_Vegetation")
vol.set_actor_scale3d(unreal.Vector(360.0, 320.0, 40.0))

pcg_comp = vol.get_editor_property("pcg_component")
pcg_comp.set_graph(graph)
pcg_comp.generate_local(True)

# Count generated ISM components & instances
isms = vol.get_components_by_class(unreal.InstancedStaticMeshComponent)
total_inst = 0
road_near_car = 0
near_salz_park = 0
car_pos = unreal.Vector(-16046.0, -7234.0, 1953.0)
for ism in isms:
    cnt = ism.get_instance_count()
    total_inst += cnt
    sm = ism.static_mesh
    print(f"  ISM {sm.get_name() if sm else 'None'}: {cnt} instances")
    step = max(1, cnt // 30000)
    for idx in range(0, cnt, step):
        t = ism.get_instance_transform(idx, True)
        dx = t.translation.x - car_pos.x
        dy = t.translation.y - car_pos.y
        d2 = dx*dx + dy*dy
        if d2 < 350.0*350.0:
            road_near_car += 1
        if d2 < 5000.0*5000.0:
            near_salz_park += 1

print(f"TOTAL_PCG_INSTANCES = {total_inst}")
print(f"INSTANCES_WITHIN_3.5M_OF_CAR = {road_near_car}")
print(f"INSTANCES_WITHIN_50M_OF_CAR = {near_salz_park}")
