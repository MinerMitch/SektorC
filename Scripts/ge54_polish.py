
import unreal, time

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world()

# 1. Refine M_VFX_Schneefall_Winter flake tiling & opacity for crisp, natural snowflakes up close
mat_snow = unreal.load_asset("/Game/SektorC/VFX/M_VFX_Schneefall_Winter")
if mat_snow:
    # Adjust TexCoords & SnowOpacity
    exprs = mel.get_material_expressions(mat_snow) if hasattr(mel, "get_material_expressions") else []
    # Rebuild tiling cleanly by iterating or setting parameter
    # Note: we can cleanly re-set via material expressions if available, else rebuild cleanly
    tex_snow = unreal.load_asset("/Game/SektorC/VFX/T_Schneeflocken_Alpha")
    mel.delete_all_material_expressions(mat_snow)
    tc1 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureCoordinate, -700, -100)
    tc1.set_editor_property("u_tiling", 3.2); tc1.set_editor_property("v_tiling", 3.2)
    pan1 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionPanner, -500, -100)
    pan1.set_editor_property("speed_x", 0.05); pan1.set_editor_property("speed_y", -0.26)
    mel.connect_material_expressions(tc1, "", pan1, "Coordinate")
    ts1 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureSample, -280, -100)
    ts1.set_editor_property("texture", tex_snow)
    mel.connect_material_expressions(pan1, "", ts1, "UVs")

    tc2 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureCoordinate, -700, 180)
    tc2.set_editor_property("u_tiling", 5.2); tc2.set_editor_property("v_tiling", 4.8)
    pan2 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionPanner, -500, 180)
    pan2.set_editor_property("speed_x", -0.06); pan2.set_editor_property("speed_y", -0.38)
    mel.connect_material_expressions(tc2, "", pan2, "Coordinate")
    ts2 = mel.create_material_expression(mat_snow, unreal.MaterialExpressionTextureSample, -280, 180)
    ts2.set_editor_property("texture", tex_snow)
    mel.connect_material_expressions(pan2, "", ts2, "UVs")

    add_l = mel.create_material_expression(mat_snow, unreal.MaterialExpressionAdd, -40, 40)
    mel.connect_material_expressions(ts1, "A", add_l, "A")
    mel.connect_material_expressions(ts2, "A", add_l, "B")

    c_op = mel.create_material_expression(mat_snow, unreal.MaterialExpressionScalarParameter, -40, 200)
    c_op.set_editor_property("parameter_name", "SnowOpacity")
    c_op.set_editor_property("default_value", 0.52)
    mul_op = mel.create_material_expression(mat_snow, unreal.MaterialExpressionMultiply, 120, 60)
    mel.connect_material_expressions(add_l, "", mul_op, "A")
    mel.connect_material_expressions(c_op, "", mul_op, "B")

    sat_op = mel.create_material_expression(mat_snow, unreal.MaterialExpressionSaturate, 260, 60)
    mel.connect_material_expressions(mul_op, "", sat_op, "")

    df = mel.create_material_expression(mat_snow, unreal.MaterialExpressionDepthFade, 420, 60)
    df.set_editor_property("fade_distance_default", 150.0)
    mel.connect_material_expressions(sat_op, "", df, "Opacity")
    mel.connect_material_property(df, "", unreal.MaterialProperty.MP_OPACITY)

    col = mel.create_material_expression(mat_snow, unreal.MaterialExpressionVectorParameter, 260, -140)
    col.set_editor_property("parameter_name", "FlakeColor")
    col.set_editor_property("default_value", unreal.LinearColor(0.92, 0.96, 1.0, 1.0))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat_snow)
    print("Polished M_VFX_Schneefall_Winter (crisp flakes 3.2x/5.2x, opacity=0.52)")

# 2. Lift winter snow-bounce ambient light slightly so shadow facades stay crisp & readable
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lbl = a.get_actor_label()
    if lbl == "SC_SkyLight":
        slc = a.get_component_by_class(unreal.SkyLightComponent)
        if slc:
            slc.set_intensity(1.65)
            slc.recapture_sky()
    elif lbl == "PPV_Noir_SektorC":
        st = a.get_editor_property("settings")
        st.set_editor_property("auto_exposure_bias", 0.10)
        a.set_editor_property("settings", st)

# 3. Save all dirty packages & confirm 0 dirty
saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print(f"FINAL_SAVE: saved={saved} | dirty_maps={len(dirty_m)} | dirty_content={len(dirty_c)}")

# 4. Retake close-up Salzstrasse 37 winter screenshot
ps_loc = unreal.Vector(-16930.0, -8118.0, 2117.0)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart):
    ps_loc = a.get_actor_location(); break
les.set_level_viewport_camera_info(
    unreal.Vector(ps_loc.x - 2400.0, ps_loc.y - 1800.0, ps_loc.z + 1800.0),
    unreal.Rotator(0.0, -24.0, 36.0)
)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"C:\Users\heini\Downloads\ge54_winter_salzstrasse.png")
print("Requested polished Shot 1")

