
import unreal, gc
print(unreal.unregister_tick_callbacks_for_module.__doc__)
print(unreal.unregister_slate_post_tick_callback.__doc__)
print(unreal.register_slate_post_tick_callback.__doc__)
# look for delegate objects referencing python callbacks
import types
targets = []
for o in gc.get_objects():
    if isinstance(o, types.FunctionType) and o.__code__.co_filename == "<string>" and o.__name__ in ("tick","on_tick") and o.__code__.co_firstlineno in (34,62,31,67):
        targets.append(o)
print("targets", [(f.__name__, f.__code__.co_firstlineno) for f in targets])
for f in targets:
    for r in gc.get_referrers(f):
        tn = type(r).__name__
        if tn not in ("list","dict","tuple"):
            print(" ref", f.__name__, tn, repr(r)[:200])
