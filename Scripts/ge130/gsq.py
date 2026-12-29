import unreal
for cls in ["GeometryScript_MeshEdits","GeometryScript_MeshQueries","GeometryScript_AssetUtils","GeometryScript_MeshDecomposition"]:
    c=getattr(unreal,cls,None)
    if c: print(cls, [m for m in dir(c) if "vert" in m.lower() or "position" in m.lower()])

