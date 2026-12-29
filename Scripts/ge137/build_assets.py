import unreal, re
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
def flush():
    open(r"D:\SektorC\Scripts\ge137\build_assets.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    base = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    def apply_assembly(sm, letter):
        sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_%s" % letter)
        txt = sk.get_editor_property("nanite_settings").export_text()
        def repl(m):
            p = m.group(1)
            pkg, obj = p.split(".")
            pkg2 = pkg.replace("/SKM_", "/")
            obj2 = obj[4:] if obj.startswith("SKM_") else obj
            return 'MeshObjectPath="%s.%s"' % (pkg2, obj2)
        txt2 = re.sub(r'MeshObjectPath="([^"]+)"', repl, txt)
        ns = sm.get_editor_property("nanite_settings")
        ns.import_text(txt2)
        sms.set_nanite_settings(sm, ns, True)
        after = sm.get_editor_property("nanite_settings").export_text()
        P(letter, "parts", len(re.findall("MeshObjectPath=", after)), "nodes", len(re.findall("PartIndex=", after)))
    def set_trunk_collision(sm):
        bs = sm.get_editor_property("body_setup")
        if not bs:
            P("no body setup", sm.get_name())
            return
        agg = bs.get_editor_property("agg_geom")
        txt = "(SphereElems=,BoxElems=,SphylElems=((Center=(X=0.000000,Y=0.000000,Z=450.000000),Rotation=(Pitch=0.000000,Yaw=0.000000,Roll=0.000000),Radius=26.000000,Length=900.000000,RestOffset=0.000000,bIsGenerated=False,Name=\"\",bContributeToMass=True,CollisionEnabled=QueryAndPhysics)),ConvexElems=,TaperedCapsuleElems=,LevelSetElems=,SkinnedLevelSetElems=,MLLevelSetElems=,SkinnedTriangleMeshElems=)"
        agg.import_text(txt)
        bs.set_editor_property("agg_geom", agg)
        try:
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        except Exception as e:
            P("trace flag err", e)
        agg2 = sm.get_editor_property("body_setup").get_editor_property("agg_geom")
        sph = list(agg2.get_editor_property("sphyl_elems"))
        P("collision", sm.get_name(), len(sph), sph[0].export_text() if sph else None, "convex", len(list(agg2.get_editor_property("convex_elems"))))
    def clear_collision(sm):
        sms.remove_collisions(sm)
        bs = sm.get_editor_property("body_setup")
        agg = bs.get_editor_property("agg_geom") if bs else None
        if agg:
            P("cleared", sm.get_name(), "sphyl", len(list(agg.get_editor_property("sphyl_elems"))), "convex", len(list(agg.get_editor_property("convex_elems"))), "box", len(list(agg.get_editor_property("box_elems"))))
    # variants
    for letter in "BCD":
        dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_%s" % letter
        if unreal.EditorAssetLibrary.does_asset_exist(dst):
            unreal.EditorAssetLibrary.delete_asset(dst)
        ok = unreal.EditorAssetLibrary.duplicate_asset(base, dst)
        P("dup", letter, bool(ok))
        sm = unreal.load_asset(dst)
        apply_assembly(sm, letter)
        mats = [
            unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01"),
            unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01"),
            unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Decorations_01"),
        ]
        for i, m in enumerate(mats):
            sm.set_material(i, m)
    # hazel copies
    hazel_src = {
        "SM_GE137_CommonHazel_Forest_03": "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Forest_03",
        "SM_GE137_CommonHazel_Forest_04": "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Forest_04",
        "SM_GE137_CommonHazel_Sapling_02": "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Sapling_02",
        "SM_GE137_CommonHazel_Sapling_03": "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Sapling_03",
    }
    for name, src in hazel_src.items():
        dst = "/Game/SektorC/FabFoliage_GE137/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(dst):
            unreal.EditorAssetLibrary.delete_asset(dst)
        ok = unreal.EditorAssetLibrary.duplicate_asset(src, dst)
        P("hazel dup", name, bool(ok))
    # material copies
    mel = unreal.MaterialEditingLibrary
    def dup_mi(src, dst, strength, noise):
        if unreal.EditorAssetLibrary.does_asset_exist(dst):
            unreal.EditorAssetLibrary.delete_asset(dst)
        ok = unreal.EditorAssetLibrary.duplicate_asset(src, dst)
        mi = unreal.load_asset(dst)
        if strength is not None:
            mel.set_material_instance_scalar_parameter_value(mi, "Wind Animation Strength", strength)
            mel.set_material_instance_scalar_parameter_value(mi, "Wind Noise Strength", noise)
            mel.set_material_instance_scalar_parameter_value(mi, "Additional Wind Animation Noise Strength", min(noise, 0.25))
        unreal.EditorAssetLibrary.save_loaded_asset(mi, False)
        vals = []
        for n in ["Wind Animation Strength", "Wind Noise Strength"]:
            try:
                vals.append((n, round(mel.get_material_instance_scalar_parameter_value(mi, n), 3)))
            except Exception as e:
                vals.append((n, "n/a"))
        P("MI", dst, bool(ok), vals)
        return mi
    mi_two = dup_mi("/Game/CommonHazel/Materials/SimpleWind/MI_EuropeanHazel_TwoSided", "/Game/SektorC/FabFoliage_GE137/MI_GE137_Hazel_TwoSided", 0.26, 0.25)
    mi_tile = dup_mi("/Game/CommonHazel/Materials/SimpleWind/MI_EuropeanHazel_Tileable", "/Game/SektorC/FabFoliage_GE137/MI_GE137_Hazel_Tileable", 0.12, 0.15)
    # spruce material copies (no wind params exist)
    dup_mi("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01", "/Game/SektorC/FabFoliage_GE137/MI_GE137_Spruce_Bark", None, None)
    dup_mi("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01", "/Game/SektorC/FabFoliage_GE137/MI_GE137_Spruce_Foliage", None, None)
    dup_mi("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Decorations_01", "/Game/SektorC/FabFoliage_GE137/MI_GE137_Spruce_Decorations", None, None)
    mi_bark = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/MI_GE137_Spruce_Bark")
    mi_fol = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/MI_GE137_Spruce_Foliage")
    mi_dec = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/MI_GE137_Spruce_Decorations")
    # decorations parent is bark MI; reparent copy to copied bark so originals stay untouched if edited later
    try:
        mi_dec.set_editor_property("parent", mi_bark)
        unreal.MaterialEditingLibrary.update_material_instance(mi_dec)
        P("dec parent", mi_dec.get_editor_property("parent").get_path_name())
    except Exception as e:
        P("dec parent err", e)
    for letter in "ABCD":
        sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_%s" % letter)
        sm.set_material(0, mi_bark)
        sm.set_material(1, mi_fol)
        sm.set_material(2, mi_dec)
        set_trunk_collision(sm)
        b = sm.get_bounding_box()
        P("spruce", letter, "bounds", round(b.min.x), round(b.min.y), round(b.min.z), round(b.max.x), round(b.max.y), round(b.max.z))
        P(" slots", [m.material_interface.get_name() if m.material_interface else None for m in sm.static_materials])
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
    for name in hazel_src:
        sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/" + name)
        for i, m in enumerate(sm.static_materials):
            mi = m.material_interface
            nm = mi.get_name() if mi else ""
            if "TwoSided" in nm:
                sm.set_material(i, mi_two)
            elif "Tileable" in nm:
                sm.set_material(i, mi_tile)
        clear_collision(sm)
        P("hazel mats", name, [m.material_interface.get_name() if m.material_interface else None for m in sm.static_materials])
        b = sm.get_bounding_box()
        P(" hazel bounds z", round(b.max.z - b.min.z, 1), "xy", round(b.max.x-b.min.x,1), round(b.max.y-b.min.y,1))
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
    P("DONE")
except Exception:
    import traceback
    P(traceback.format_exc())
flush()
