
import unreal

# Check MPC_SnowTracks parameters
mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
if mpc:
    print("MPC_SnowTracks scalar:", [(p.parameter_name, p.default_value) for p in mpc.scalar_parameters])
    print("MPC_SnowTracks vector:", [(p.parameter_name, (p.default_value.r, p.default_value.g, p.default_value.b, p.default_value.a)) for p in mpc.vector_parameters])

# Check if any StaticMeshActors in L_Schlossberg have grass/wiese/park/green/terrain materials
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()
mat_hits = {}
for a in actors:
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        if not smc:
            continue
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            if m:
                mp = m.get_path_name()
                if any(k in mp.lower() or k in a.get_actor_label().lower() for k in ["wiese", "gras", "grass", "park", "gruen", "green", "meadow", "rasen", "landuse", "landscape", "terrain"]):
                    mat_hits.setdefault(mp, []).append(a.get_actor_label())

print("OTHER_GREEN_MATS:", len(mat_hits))
for k, v in list(mat_hits.items())[:25]:
    print(f"  {k} ({len(v)}x, e.g. {v[:3]})")
