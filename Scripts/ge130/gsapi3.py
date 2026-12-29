
import unreal
for n in dir(unreal.GeometryScript_MeshBooleans):
    if not n.startswith("_"): print("bool", n)
for n in dir(unreal.GeometryScript_MeshEdits):
    if not n.startswith("_"): print("edit", n)
for n in dir(unreal.GeometryScript_MeshModeling):
    if not n.startswith("_") and ("plane" in n or "cut" in n): print("model", n)
for cls in ["GeometryScript_MeshDecomposition","GeometryScript_MeshRepair"]:
    if hasattr(unreal, cls):
        for n in dir(getattr(unreal, cls)):
            if not n.startswith("_"): print(cls, n)
