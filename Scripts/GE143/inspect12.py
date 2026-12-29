import unreal, math
from collections import Counter, defaultdict

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def xform_point(t, p):
    # use unreal transform
    return t.transform_location(unreal.Vector(p[0], p[1], p[2]))

# pedestrian bridge instance 13
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "HISM_GTA_Bruecken_Fussgaenger":
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        t = c.get_instance_transform(13, True)
        print("INST", t.translation, t.rotation.rotator(), t.scale3d)
        bm = c.get_editor_property("static_mesh")
        md = bm.get_static_mesh_description(0)
        world_pts = []
        for i in range(md.get_vertex_count()):
            v = unreal.VertexID(i)
            if not md.is_vertex_valid(v):
                continue
            p = md.get_vertex_position(v)
            wp = t.transform_location(p)
            world_pts.append((p.x, p.y, p.z, wp.x, wp.y, wp.z))
        # deck top local z ~5 or 103?
        for lz in (1, 3, 5, 52, 101, 103, 109, -15, -39):
            sel = [w for w in world_pts if abs(w[2]-lz) < 0.6]
            if not sel: continue
            print("local z", lz, "n", len(sel), "world z", round(min(w[5] for w in sel),1), round(max(w[5] for w in sel),1),
                  "x", round(min(w[3] for w in sel)), round(max(w[3] for w in sel)),
                  "y", round(min(w[4] for w in sel)), round(max(w[4] for w in sel)))
        # lowest world z
        print("world z range", round(min(w[5] for w in world_pts),1), round(max(w[5] for w in world_pts),1))
        # ends: extreme along local x
        left = [w for w in world_pts if w[0] < -480]
        right = [w for w in world_pts if w[0] > 480]
        print("local -X end world", "z", round(min(w[5] for w in left),1), round(max(w[5] for w in left),1), "pos", round(sum(w[3] for w in left)/len(left)), round(sum(w[4] for w in left)/len(left)))
        print("local +X end world", "z", round(min(w[5] for w in right),1), round(max(w[5] for w in right),1), "pos", round(sum(w[3] for w in right)/len(right)), round(sum(w[4] for w in right)/len(right)))
        # deck surface local z=5 world by local x bins
        deck = [w for w in world_pts if abs(w[2]-5) < 1.5 or abs(w[2]-1) < 0.6]
        bins = defaultdict(list)
        for w in deck:
            bins[int(round(w[0]/100.0)*100)].append(w[5])
        print("deck by local x", [(k, round(min(v),1), round(max(v),1), len(v)) for k,v in sorted(bins.items())])

    if a.get_actor_label() == "HISM_GTA_Bruecken_Stein":
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        print("STONE count", c.get_instance_count())
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True)
            p = t.translation
            if math.hypot(p.x-30000, p.y+4000) < 25000:
                r = t.rotation.rotator()
                print(" stone", i, round(p.x), round(p.y), round(p.z), "rpy", round(r.roll,2), round(r.pitch,2), round(r.yaw,2), "s", round(t.scale3d.x,3), round(t.scale3d.y,3), round(t.scale3d.z,3))

# all pedestrian instances pitch/roll
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "HISM_GTA_Bruecken_Fussgaenger":
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        bad = []
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True)
            r = t.rotation.rotator()
            p = t.translation
            if abs(r.roll) > 1 or abs(r.pitch) > 1:
                bad.append((i, round(p.x), round(p.y), round(p.z), round(r.roll,2), round(r.pitch,2), round(r.yaw,2), round(math.hypot(p.x-27858, p.y+3227))))
        print("tilted footbridges", len(bad))
        for b in sorted(bad, key=lambda x: x[-1])[:20]:
            print(" ", b)
