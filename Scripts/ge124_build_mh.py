import unreal

pkg_path = "/Game/SektorC/UE5_AAA_Upgrade/MetaHumans"
asset_name = "MH_LukasRichter"
full_path = f"{pkg_path}/{asset_name}"

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
if unreal.EditorAssetLibrary.does_asset_exist(full_path):
    mh = unreal.load_asset(full_path)
    print("LOADED_EXISTING:", full_path)
else:
    mh = asset_tools.create_asset(
        asset_name=asset_name,
        package_path=pkg_path,
        asset_class=unreal.MetaHumanCharacter,
        factory=unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew)
    )
    print("CREATED_NEW:", full_path, mh is not None)

mh_sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if not mh_sub.try_add_object_to_edit(mh):
    print("ERR: could not add to edit")
else:
    try:
        # Customize skin for Lukas Richter (realistic Central European tone)
        skin_props = unreal.MetaHumanCharacterSkinProperties()
        skin_props.u = 0.25
        skin_props.v = 0.35
        skin_props.body_texture_index = 1
        skin_props.face_texture_index = 1
        skin_props.roughness = 0.65
        skin_settings = unreal.MetaHumanCharacterSkinSettings()
        skin_settings.skin = skin_props
        skin_settings.enable_texture_overrides = False
        mh.preview_material_type = unreal.MetaHumanCharacterSkinPreviewMaterial.EDITABLE
        mh_sub.commit_skin_settings(mh, skin_settings)
        print("SKIN_COMMITTED")

        # Check can_build before cloud
        print("CAN_BUILD_INITIAL:", mh_sub.can_build_meta_human(mh))
        print("HAS_HIGH_RES_TEX:", mh.has_high_resolution_textures)

        # Try synthesize_skin_textures (local!) if available
        if hasattr(mh_sub, "synthesize_skin_textures"):
            print("HAS_SYNTHESIZE_SKIN_TEXTURES: True")
        # Check if assemble_for_preview works locally
        print("TRY_BUILD_WITHOUT_CLOUD:")
        try:
            autorig_params = unreal.MetaHumanCharacterAutoRiggingRequestParams()
            autorig_params.blocking = True
            autorig_params.report_progress = False
            autorig_params.rig_type = unreal.MetaHumanRigType.JOINTS_ONLY
            mh_sub.request_auto_rigging(character=mh, params=autorig_params)
            print("AUTORIG_DONE")
        except Exception as e:
            print("AUTORIG_ERR:", repr(e))

        print("CAN_BUILD_AFTER_RIG:", mh_sub.can_build_meta_human(mh))
        print("HAS_HIGH_RES_AFTER_RIG:", mh.has_high_resolution_textures)

        try:
            tex_params = unreal.MetaHumanCharacterTextureRequestParams()
            tex_params.blocking = True
            tex_params.report_progress = False
            mh_sub.request_texture_sources(character=mh, params=tex_params)
            print("TEX_REQ_DONE")
        except Exception as e:
            print("TEX_REQ_ERR:", repr(e))

        print("CAN_BUILD_FINAL:", mh_sub.can_build_meta_human(mh))
        print("HAS_HIGH_RES_FINAL:", mh.has_high_resolution_textures)

        if mh_sub.can_build_meta_human(mh):
            bp = unreal.MetaHumanCharacterEditorBuildParameters()
            bp.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
            bp.pipeline_quality = unreal.MetaHumanQualityLevel.MEDIUM
            bp.absolute_build_path = "/Game/SektorC/UE5_AAA_Upgrade/MetaHumans/Built"
            bp.common_folder_path = "/Game/SektorC/UE5_AAA_Upgrade/MetaHumans/Common"
            bp.enable_wardrobe_item_validation = False
            mh_sub.build_meta_human(character=mh, params=bp)
            print("BUILD_META_HUMAN_SUCCESS")
        else:
            print("CANNOT_BUILD_YET (likely needs Epic Cloud sign-in for Auto-Rig / Texture Sources)")
    finally:
        if mh_sub.is_object_added_for_editing(mh):
            mh_sub.remove_object_to_edit(mh)
    unreal.EditorAssetLibrary.save_asset(full_path, only_if_is_dirty=False)
    print("SAVED_MH_ASSET")