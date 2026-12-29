
import unreal, os, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()
print("WORLD:", world.get_name())

# 1. Inspect materials in /Game/SektorC/Materials/Winter_v2
mat_names = [
    "/Game/SektorC/Materials/Winter_v2/M_Fenster_InteriorParallax",
    "/Game/SektorC/Materials/Winter_v2/M_Gebaeude_Winter_WetBase",
    "/Game/SektorC/Materials/Winter_v2/M_Bordstein_Granit_Winter",
]
print("\n=== MATERIALS ===")
for mp in mat_names:
    m = unreal.load_asset(mp)
    if not m:
        print("MISSING:", mp)
        continue
    print(f"{m.get_name()}: two_sided={m.get_editor_property('two_sided')}, tangent_space_normal={m.get_editor_property('tangent_space_normal')}, blend_mode={m.get_editor_property('blend_mode')}")

# 2. List all StaticMeshActors related to buildings, windows, curbs, sidewalks
print("\n=== RELEVANT ACTORS & MATERIALS ===")
relevant = []
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    if not comps:
        continue
    sm = comps[0].static_mesh
    if not sm:
        continue
    sm_name = sm.get_name()
    mats = []
    for i in range(comps[0].get_num_materials()):
        mat = comps[0].get_material(i)
        mats.append(mat.get_name() if mat else "None")
    low = (lbl + " " + sm_name + " " + " ".join(mats)).lower()
    if any(k in low for k in ["gebaeude", "fenster", "glas", "bordstein", "curb", "landmark", "sockel", "fassade"]):
        relevant.append((lbl, sm_name, sm.get_path_name(), mats, a.get_actor_location(), a.get_actor_scale3d()))

print(f"Found {len(relevant)} relevant actors:")
for lbl, sm_name, sm_path, mats, loc, scl in relevant[:50]:
    print(f"  {lbl} | mesh={sm_name} | scale=({scl.x:.2f},{scl.y:.2f},{scl.z:.2f}) | mats={mats[:6]}{'...' if len(mats)>6 else ''}")
if len(relevant) > 50:
    print(f"  ... ({len(relevant)-50} more)")

# 3. Check for negative scales or unusual transforms
neg_scales = [r for r in relevant if r[5].x < 0 or r[5].y < 0 or r[5].z < 0]
print(f"\nActors with negative scale: {len(neg_scales)}")
for r in neg_scales[:10]:
    print("  NEG:", r[0], r[5])

# 4. Inspect actual material instances of M_Gebaeude_Winter_WetBase and M_Bordstein_Granit_Winter
eal = unreal.EditorAssetLibrary
assets = eal.list_assets("/Game/SektorC/Materials/Winter_v2", recursive=True)
print(f"\n=== ALL ASSETS IN Winter_v2 ({len(assets)}) ===")
for ap in sorted(assets):
    a = unreal.load_asset(ap)
    if isinstance(a, unreal.MaterialInstanceConstant):
        par = a.get_editor_property("parent")
        par_name = par.get_name() if par else "None"
        # Check override two_sided
        bpo = a.get_editor_property("base_property_overrides")
        ov_ts = bpo.get_editor_property("override_two_sided")
        ts = bpo.get_editor_property("two_sided")
        print(f"  MI: {a.get_name()} -> parent={par_name} | ov_two_sided={ov_ts}({ts})")
    elif isinstance(a, unreal.Material):
        print(f"  M : {a.get_name()} | two_sided={a.get_editor_property('two_sided')} | ts_norm={a.get_editor_property('tangent_space_normal')}")
