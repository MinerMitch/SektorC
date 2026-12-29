import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lb = a.get_actor_label()
    if lb in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37") or isinstance(a, unreal.PlayerStart):
        print("=====", lb, a.get_class().get_path_name())
        print(" loc", a.get_actor_location(), "rot", a.get_actor_rotation(), "scale", a.get_actor_scale3d())
        o, e = a.get_actor_bounds(False)
        print(" bounds origin", o, "ext", e)
        print(" hidden_game", a.get_editor_property("hidden"), "tags", a.tags)
        for c in a.get_components_by_class(unreal.SceneComponent):
            extra = ""
            if isinstance(c, unreal.PrimitiveComponent):
                extra = " vis=%s hiddenInGame=%s coll=%s" % (c.is_visible(), c.get_editor_property("hidden_in_game"), c.get_collision_enabled())
                if isinstance(c, unreal.MeshComponent):
                    mats = [ (c.get_material(i).get_name() if c.get_material(i) else None) for i in range(c.get_num_materials())]
                    extra += " mats=%s" % mats
                if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh:
                    extra += " mesh=%s" % c.static_mesh.get_name()
                if isinstance(c, unreal.SkeletalMeshComponent):
                    sk = c.get_skeletal_mesh_asset()
                    extra += " skm=%s sim=%s" % (sk.get_name() if sk else None, c.is_simulating_physics())
            print("  ", c.get_name(), c.get_class().get_name(), "rel", c.get_editor_property("relative_location"), extra)
