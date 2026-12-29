import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/SektorC/Maps/L_Schlossberg')
ls_sub = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)
existing = ls_sub.get_landscapes()
for old in existing:
    ls_sub.delete_landscape(old)
ls = ls_sub.create_landscape(
    unreal.Vector(0.0, 0.0, 2000.0),
    unreal.Rotator(0.0, 0.0, 0.0),
    unreal.Vector(135.0, 135.0, 12.5),
    unreal.IntPoint(16, 16),
    1,
    63,
)
ls.set_actor_label('SC_Landscape_Schlossberg')
ls.set_folder_path('00_Landscape')
loc = ls.get_actor_location()
scl = ls.get_actor_scale3d()
res = ls_sub.get_landscape_resolution(ls)
unreal.log(f'[LS] Created: loc=({loc.x}, {loc.y}, {loc.z}) scale=({scl.x}, {scl.y}, {scl.z}) res=({res.x}, {res.y})')
hm = r'D:\SektorC\Assets\01_Landscape_und_Setup\01_Landscape\schlossberg_heightmap_1009.png'
ls_sub.import_heightmap_from_file(ls, 'Layer', hm, resample=False, flip_y=False)
data = ls_sub.get_heightmap_data(ls, 'Layer')
unreal.log(f'[LS] Imported heightmap! samples={len(data)} min={min(data)} max={max(data)}')
ok = les.save_current_level()
unreal.log(f'[LS] save_current_level={ok}')
