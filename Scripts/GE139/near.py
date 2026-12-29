import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
for a in eas.get_all_level_actors():
    if a is None: continue
    loc = a.get_actor_location()
    dx, dy = loc.x-gx, loc.y-gy
    if abs(dx) > 25000 or abs(dy) > 25000:
        # HISM at origin
        if abs(loc.x) < 1 and abs(loc.y) < 1:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
            near = 0
            for c in comps:
                n = c.get_instance_count()
                for i in range(n):
                    t = c.get_instance_transform(i, True)
                    p = t.translation
                    if abs(p.x-gx) < 8000 and abs(p.y-gy) < 8000:
                        s = ((p.x-gx)*fx + (p.y-gy)*fy)/100
                        tt = ((p.x-gx)*rx + (p.y-gy)*ry)/100
                        if abs(tt) < 12 and -30 < s < 80:
                            near += 1
                            if near <= 8:
                                print("INST", a.get_actor_label(), "s=%.1f t=%.1f z=%.1f" % (s, tt, p.z))
            if near:
                print("INSTCOUNT", a.get_actor_label(), near)
        continue
    s = (dx*fx + dy*fy)/100
    tt = (dx*rx + dy*ry)/100
    if -40 < s < 90 and abs(tt) < 20:
        print("NEAR|%s|%s|s=%.1f|t=%.1f|z=%.1f" % (a.get_actor_label(), a.get_class().get_name(), s, tt, loc.z))
