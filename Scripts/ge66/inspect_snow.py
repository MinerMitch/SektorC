
import unreal, json

el = unreal.EditorAssetLibrary
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# 1. Find all Snow / MPC / Track assets
all_assets = el.list_assets("/Game/SektorC", recursive=True, include_folder=False)
for a in sorted(all_assets):
    al = a.lower()
    if any(k in al for k in ["snow", "schnee", "mpc_", "track", "winter", "pbr_real"]):
        if "foliage" not in al and "sm_baum" not in al and "sm_gebuesch" not in al:
            print("ASSET:", a)

# 2. Check all Landmark actors with Dach/Roof materials
actors = ea.get_all_level_actors()
for a in actors:
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if m and any(k in m.get_name().lower() for k in ["dach", "roof", "ziegel", "schiefer"]):
                print(f"ROOF_ACTOR: {a.get_actor_label()} | slot {i} | {m.get_path_name()}")

# 3. Check MPC_SnowTracks or similar properties
for a in all_assets:
    if "MPC_" in a:
        mpc = unreal.load_asset(a)
        if mpc:
            sc = [str(p.parameter_name) for p in mpc.get_editor_property("scalar_parameters")]
            vc = [str(p.parameter_name) for p in mpc.get_editor_property("vector_parameters")]
            print(f"MPC {a}: scalars={sc}, vectors={vc}")
