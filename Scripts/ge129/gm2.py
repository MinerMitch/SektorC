
import unreal, json, math
for n in ['GeometryScript_MeshDecomposition','GeometryScript_MeshQueries','GeometryScript_MeshEdits']:
    print(n, [m for m in dir(getattr(unreal,n)) if not m.startswith('_')])
