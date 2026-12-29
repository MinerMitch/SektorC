
import unreal

# Inspect DefaultSystem's Standard NiagaraEmitter subobject
sys_std = unreal.load_asset("/Niagara/DefaultAssets/DefaultSystem")
em = unreal.find_object(sys_std, "Fountain")
print("Found Fountain emitter:", em, type(em))
if em:
    # Check NiagaraEmitter methods and subobjects
    print("em dir:", [m for m in dir(em) if not m.startswith("_") and not m.startswith("get_") and not m.startswith("set_")][:30])
    # Check if there's any python wrapper or subsystem for Niagara
    for name in sorted(dir(unreal)):
        if "Niagara" in name and ("Sub" in name or "Tool" in name or "Edit" in name or "Script" in name or "Graph" in name):
            print("  cls:", name)

# Check if NiagaraStatelessEmitter has any world-space or transform property via C++ reflection or export_text
sys_lw = unreal.load_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight")
# Export FountainLightweight to text via AssetExportTask or just check NiagaraActor
print("\n=== Check NiagaraStatelessEmitter subobjects ===")
em_lw = sys_lw.get_editor_property("emitter_handles")[0].get_editor_property("stateless_emitter")
print("LW fixed_bounds:", em_lw.get_editor_property("fixed_bounds"))
# Check if NiagaraSystem has bFixedBounds / fixed_bounds / warmup_time
for p in ["fixed_bounds", "warmup_time", "warmup_tick_count", "warmup_tick_delta", "b_fixed_bounds"]:
    try:
        print(f"  sys_lw.{p} = {sys_lw.get_editor_property(p)}")
    except Exception:
        pass

