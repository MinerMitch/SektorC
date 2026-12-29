
import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("WORLD",w.get_path_name() if w else None)
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    c=a.get_class().get_name()
    if "SnowTrack" in c:
        print("STM",c,a.get_actor_label())
        for p in ["snow_depth_cm","snow_depth","track_depth_cm","max_depth_cm","depth_cm"]:
            try: print(" ",p,a.get_editor_property(p))
            except Exception: pass
    if "Landscape" in c and c!="LandscapeStreamingProxy":
        try: print("LS",a.get_actor_label(),a.get_editor_property("landscape_material").get_path_name())
        except Exception as e: pass
ar=unreal.AssetRegistryHelpers.get_asset_registry()
for d in ["/Game/SektorC/Materials"]:
    for ad in ar.get_assets_by_path(d,True):
        n=str(ad.asset_name)
        if any(k in n for k in ["Schnee","Snow","Fahrbahn","Buergersteig","Gehweg","Landscape"]): print("MAT",ad.package_name)
print("DIRTY",len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()),len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
