import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    P("allow", unreal.SystemLibrary.get_console_variable_int_value("r.Nanite.AllowAssemblies"))
    # find project settings related
    P([n for n in dir(unreal) if "RendererSettings" in n or "Nanite" in n])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\cvar.txt","w",encoding="utf-8").write("\n".join(OUT))
