
import unreal

print("=== STATELESS NIAGARA CLASSES ===")
sl = [n for n in sorted(dir(unreal)) if "Stateless" in n]
print(f"Count: {len(sl)}")
print(sl)

print("\n=== INSPECT FountainLightweight StatelessEmitter ===")
sys_lw = unreal.load_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight")
handles = sys_lw.get_editor_property("emitter_handles")
for h in handles:
    em = h.get_editor_property("stateless_emitter")
    print("Emitter:", em, type(em))
    print("Props:", [p for p in dir(em) if not p.startswith("_") and not callable(getattr(em, p, None))])
    for p in ["sim_target", "b_local_space", "local_space", "fixed_bounds", "emitter_template_class", "modules", "renderers", "spawn_infos", "emitter_state"]:
        try:
            print(f"  {p} = {em.get_editor_property(p)}")
        except Exception as e:
            pass

print("\n=== CHECK NiagaraSystem / NiagaraEmitter / NiagaraSpriteRendererProperties props ===")
for cls_name in ["NiagaraSystem", "NiagaraEmitter", "NiagaraSpriteRendererProperties", "NiagaraStatelessEmitter"]:
    cls = getattr(unreal, cls_name, None)
    if cls:
        cdo = cls.get_default_object()
        try:
            pnames = [str(x) for x in cdo.get_editor_property_names()]
        except Exception:
            pnames = [a for a in dir(cdo) if not a.startswith("_")]
        print(f"  {cls_name} props ({len(pnames)}):", pnames[:40])

