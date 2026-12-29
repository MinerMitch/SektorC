
import unreal

print("=== NiagaraCoordinateSpace enum ===")
for a in dir(unreal.NiagaraCoordinateSpace):
    if not a.startswith("_"):
        print(" ", a)

print("\n=== NSM_ShapePrimitive & NSM_VelocityType enums ===")
for ename in ["NSM_ShapePrimitive", "NSM_VelocityType"]:
    e = getattr(unreal, ename, None)
    if e:
        print(ename, [a for a in dir(e) if not a.startswith("_")])

print("\n=== Check Standard DefaultSystem subobjects & VersionedNiagaraEmitterData ===")
sys_std = unreal.load_asset("/Niagara/DefaultAssets/DefaultSystem")
# Check NiagaraEmitterHandle properties
h = sys_std.get_editor_property("emitter_handles")[0]
print("Handle export_text:", h.export_text()[:600])

print("\n=== Check NiagaraStatelessEmitter all properties via export/dir ===")
sys_lw = unreal.load_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight")
em_lw = sys_lw.get_editor_property("emitter_handles")[0].get_editor_property("stateless_emitter")
# Check if NiagaraStatelessEmitter has bLocalSpace or sim_space or similar
for p in ["b_local_space", "local_space", "sim_space", "coordinate_space", "b_deterministic", "random_seed", "b_requires_persistent_ids", "fixed_bounds", "emitter_state", "spawn_infos", "renderer_properties"]:
    try:
        v = em_lw.get_editor_property(p)
        print(f"  LW.{p} = {v}")
    except Exception:
        pass

print("\n=== Check StatelessModule_ScaleColor full export_text ===")
for m in em_lw.get_editor_property("modules"):
    if "ScaleColor" in m.get_class().get_name():
        print("ScaleColor:", m.get_editor_property("scale_distribution").export_text()[:800])
    if "ShapeLocation" in m.get_class().get_name():
        print("ShapeLocation box_size:", m.get_editor_property("box_size").export_text()[:400])
    if "AddVelocity" in m.get_class().get_name():
        print("AddVelocity linear:", m.get_editor_property("linear_velocity_distribution").export_text()[:400])
    if "InitializeParticle" in m.get_class().get_name():
        print("Init sprite_size:", m.get_editor_property("sprite_size_distribution").export_text()[:400])
        print("Init lifetime:", m.get_editor_property("lifetime_distribution").export_text()[:400])

