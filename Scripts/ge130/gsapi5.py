
import unreal
for cls in ["GeometryScript_MeshQueries","GeometryScript_UVs","GeometryScript_List","GeometryScript_Normals","GeometryScript_VertexColors"]:
    if hasattr(unreal, cls):
        print(cls, [n for n in dir(getattr(unreal, cls)) if not n.startswith("_") and ("uv" in n.lower() or "normal" in n.lower() or "color" in n.lower() or "tangent" in n.lower())])
