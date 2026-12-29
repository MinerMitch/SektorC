import unreal
print([n for n in dir(unreal.GeometryScript_Materials) if not n.startswith("_")])
print([n for n in dir(unreal.GeometryScript_MeshQueries) if "indic" in n.lower()])
