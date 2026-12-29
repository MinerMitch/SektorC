
import gc, types, dis
want = {("tick",34),("done",65),("tick",67),("on_tick",62),("finish",19),("on_tick",31)}
for o in gc.get_objects():
    if isinstance(o, types.FunctionType) and o.__code__.co_filename == "<string>" and (o.__name__, o.__code__.co_firstlineno) in want:
        c = o.__code__
        print("=====", o.__name__, c.co_firstlineno, "names", c.co_names, "consts", [x for x in c.co_consts if isinstance(x,(str,int,float))][:25])
gl = None
for o in gc.get_objects():
    if isinstance(o, types.FunctionType) and o.__code__.co_filename == "<string>" and o.__name__ == "on_tick":
        gl = o.__globals__
        break
if gl:
    for k in ["SHOT_DIR","DONE_FILE","shot_dir","done_file","OUT","OUT_DIR"]:
        print("G", k, repr(gl.get(k))[:200])
    print("LOG", repr(gl.get("state",{}).get("log"))[:1500])
