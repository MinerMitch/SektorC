import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
P([x for x in dir(unreal.ScriptingCollisionShapeType) if x[0] != "_"])
try:
    P(unreal.StaticMeshEditorSubsystem.add_simple_collisions.__doc__)
except Exception as e:
    P(e)
open(r"D:\SektorC\Scripts\ge137\collapi2.txt","w",encoding="utf-8").write("\n".join(OUT))
