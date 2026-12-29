import unreal, math, os

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "GE118_LeipzigerStr_Asphalt_Ribbon":
        sm = a.static_mesh_component.static_mesh
        dm = unreal.DynamicMesh()
        r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        if isinstance(r, tuple): dm = r[0]
        print("GE118 tris:", dm.get_triangle_count())
        for tid in [0, 1, 2, 100, 101]:
            if tid < dm.get_triangle_count():
                ok, uv0, uv1, uv2 = unreal.GeometryScript_MeshQueries.get_triangle_u_vs(dm, 0, tid)
                ok2, p0, p1, p2 = unreal.GeometryScript_MeshQueries.get_triangle_positions(dm, tid)
                print(f"  tri {tid}: p0=({p0.x:.0f},{p0.y:.0f},{p0.z:.0f}) p1=({p1.x:.0f},{p1.y:.0f},{p1.z:.0f}) uv0=({uv0.x:.2f},{uv0.y:.2f}) uv1=({uv1.x:.2f},{uv1.y:.2f})")
        break

obj_path = "D:/SektorC/Scripts/ge132/_test_axis.obj"
with open(obj_path, "w") as f:
    f.write("usemtl MatA\n")
    f.write("v 1000.0 2000.0 300.0\n")
    f.write("v 1500.0 2000.0 300.0\n")
    f.write("v 1000.0 2500.0 300.0\n")
    f.write("vt 0.0 0.0\nvt 1.0 0.0\nvt 0.0 1.0\n")
    f.write("vn 0.0 0.0 1.0\n")
    f.write("f 1/1/1 2/2/1 3/3/1\n")

t = unreal.AssetImportTask()
t.filename = obj_path
t.destination_path = "/Game/SektorC/AutobahnOSMFix_GE132"
t.destination_name = "_TestAxis"
t.automated = True
t.replace_existing = True
t.save = False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
m = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/AutobahnOSMFix_GE132/_TestAxis")
if m:
    dm = unreal.DynamicMesh()
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    if isinstance(r, tuple): dm = r[0]
    ok, p0, p1, p2 = unreal.GeometryScript_MeshQueries.get_triangle_positions(dm, 0)
    n = unreal.GeometryScript_MeshQueries.get_triangle_face_normal(dm, 0)
    print(f"TEST OBJ IMPORTED: p0=({p0.x:.1f},{p0.y:.1f},{p0.z:.1f}) p1=({p1.x:.1f},{p1.y:.1f},{p1.z:.1f}) p2=({p2.x:.1f},{p2.y:.1f},{p2.z:.1f}) normal={n}")
    unreal.EditorAssetLibrary.delete_asset("/Game/SektorC/AutobahnOSMFix_GE132/_TestAxis")
else:
    print("TEST OBJ FAILED TO LOAD")
