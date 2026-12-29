
import unreal

sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_w = sub.get_editor_world()
assert ed_w is not None, 'Editor world is None!'

cam_cls = unreal.load_class(None, '/Script/SektorC.SektorCSurveillanceCamera')
npc_cls = unreal.load_class(None, '/Script/SektorC.SektorCInformantNPC')
sub_cls = unreal.load_class(None, '/Script/SektorC.SektorCSurveillanceSubsystem')
trail_cls = unreal.load_class(None, '/Script/SektorC.SektorCFalseTrail')
assert cam_cls and npc_cls and sub_cls and trail_cls, 'Not all SektorC C++ classes loaded!'

# Idempotent cleanup of any previously spawned SC_Cam_ / SC_NPC_ actors
for a in eas.get_all_level_actors():
    if a.get_class() in (cam_cls, npc_cls):
        eas.destroy_actor(a)

def find_ground_z(x, y):
    offsets = [(0,0), (250,0), (-250,0), (0,250), (0,-250), (350,350), (-350,350), (350,-350), (-350,-350)]
    for ox, oy in offsets:
        sx, sy = x + ox, y + oy
        hit = unreal.SystemLibrary.line_trace_single(
            ed_w,
            unreal.Vector(sx, sy, 4800.0),
            unreal.Vector(sx, sy, -500.0),
            unreal.TraceTypeQuery.ECC_VISIBILITY,
            False, [], unreal.DrawDebugTrace.NONE, True
        )
        if hit:
            res = hit.to_tuple()
            imp = res[5]
            act = res[9]
            aname = act.get_actor_label() if act else ''
            if 'Daecher' not in aname and imp.z < 2450.0:
                return sx, sy, imp.z, aname
    return x, y, 1920.0, 'Fallback'

CAMERAS = [
    ('SC_Cam_01_Salzstrasse37_Vorplatz',  'Salzstraße 37 · Vorplatz',       -16650, -7850, -135.0, 460.0, 50.0),
    ('SC_Cam_02_Salzstrasse_Ecke_Nord',   'Salzstraße · Nordecke',          -16130, -6518,  -45.0, 480.0, 52.0),
    ('SC_Cam_03_Salzstrasse_Kreuzung',    'Salzstraße · Kreuzung',          -15600, -6800, -120.0, 470.0, 55.0),
    ('SC_Cam_04_Salzstrasse_West',        'Salzstraße · Westzufahrt',       -18130, -5718,   35.0, 460.0, 48.0),
    ('SC_Cam_05_Salzstrasse_Hof_Nord',    'Salzstraße · Hinterhof',         -16200, -8700,   60.0, 450.0, 45.0),
    ('SC_Cam_06_Bergstrasse_Eckmast',     'Bergstraße · Übergang',          -15730, -7718,  140.0, 480.0, 50.0),
    ('SC_Cam_07_Kuechwaldstrasse_Nord',   'Küchwaldstraße · Kontrollpunkt', -14930, -8518,  -90.0, 470.0, 50.0),
    ('SC_Cam_08_Schlossschule_Vorplatz',  'Schloßschule · Haupteingang',    -13730, -8518,  180.0, 500.0, 55.0),
    ('SC_Cam_09_Schlossteich_Promenade',  'Schloßteich · Promenade',        -12530,-10518,  135.0, 460.0, 52.0),
]

ROLE_NAMES = {0: 'Blockwart', 1: 'Spitzel', 2: 'Nachbar'}
NPCS = [
    ('SC_NPC_01_Blockwart_Salz37',        0, 'Blockwart Krause (Salzstr. 37)',   -16450, -7650, -140.0, False, (0,0,0),
     '»... Blockwart Krause an Dr. Kästners Stelle: Bewegung vor Salzstraße 37, Hausbuch-Abgleich läuft...«'),
    ('SC_NPC_02_Blockwart_Bergstrasse',   0, 'Blockwart Richter (Bergstr.)',     -15550, -6950, -160.0, False, (0,0,0),
     '»... Hier Blockwart Bergstraße — jemand klettert nachts über die Dächer, melde Sektor Schloßberg...«'),
    ('SC_NPC_03_Blockwart_Schlossschule', 0, 'Blockwart Seidel (Schloßschule)',  -13850, -8350,  160.0, False, (0,0,0),
     '»... Posten Schloßschule an Zentrale: Keine ungemeldeten Personen durchlassen, Kästner verlangt Meldung...«'),

    ('SC_NPC_04_Spitzel_Salzstrasse_Ost', 1, 'Spitzel „Amsel“ (Salzstr. Ost)',   -15950, -7200,   45.0, True,  (550, 450, 0),
     '»... Zivilposten Amsel: Zielperson Richtung Kreuzung gesichtet, halte Funkkontakt für Kästners Trupp...«'),
    ('SC_NPC_05_Spitzel_Kuechwald',       1, 'Spitzel „Falke“ (Küchwaldstr.)',   -15200, -8200,  -30.0, True,  (600,-300, 0),
     '»... Hier Falke auf Streife Küchwaldstraße — Social-Score-Scanner meldet Unregelmäßigkeit im Block...«'),
    ('SC_NPC_06_Spitzel_Salzstrasse_NW',  1, 'Spitzel „Bussard“ (Salzstr. NW)',  -17330, -6518,  -45.0, True,  (500, 450, 0),
     '»... Bussard an Leitstelle Parteifalte: Verdächtiger ohne Ausweis am Gehweg, warte auf Zugriffsbefehl...«'),
    ('SC_NPC_07_Spitzel_Promenade',       1, 'Spitzel „Elster“ (Promenade)',     -13330, -9718,   30.0, True,  (650,-500, 0),
     '»... Elster am Schloßteich: Überwache die Promenade, melde jede verdächtige Funkaktivität an Kästner...«'),

    ('SC_NPC_08_Nachbar_Salzstrasse',     2, 'Frau Müller (Nachbarin)',          -16750, -7920,   60.0, False, (0,0,0),
     '»... Hast du gehört? Im Konsum gibt es heute wieder keinen Kaffee — und nachts läuft auf Kurzwelle Musik aus Seebenisch...«'),
    ('SC_NPC_09_Nachbar_Ecke_Nord',       2, 'Herr Berger (Anwohner)',           -16930, -5718,  -80.0, True,  (400,-350, 0),
     '»... Dieses graue Wetter über dem Schloßberg... früher war hier am Teich abends noch richtig Leben...«'),
    ('SC_NPC_10_Nachbar_Schlossschule',   2, 'Junge Mutter (Schloßschule)',      -14530, -7718,  110.0, False, (0,0,0),
     '»... Komm Kleiner, wir gehen schnell nach Hause, die Apparat-Kameras drehen sich heute wieder so unheimlich...«'),
]

print('=== PLACING 9 SURVEILLANCE CAMERAS ===')
for lbl, zone, x, y, yaw, h_above, sweep in CAMERAS:
    gx, gy, gz, hit_name = find_ground_z(x, y)
    loc = unreal.Vector(gx, gy, gz + h_above)
    rot = unreal.Rotator(0.0, yaw, 0.0)
    actor = eas.spawn_actor_from_class(cam_cls, loc, rot)
    actor.set_actor_label(lbl)
    actor.set_folder_path('04_Ueberwachung_Schattenprotokoll')
    actor.set_editor_property('CameraZoneName', zone)
    actor.set_editor_property('SweepHalfAngleDeg', sweep)
    print(f'  CAM {lbl:34s} @ ({gx:7.0f}, {gy:7.0f}, {gz+h_above:6.1f}) [ground={gz:.1f} {hit_name}]')

print('=== PLACING 10 INFORMANTS & NEIGHBORS ===')
for lbl, role_idx, codename, x, y, yaw, patrols, poff, line in NPCS:
    gx, gy, gz, hit_name = find_ground_z(x, y)
    loc = unreal.Vector(gx, gy, gz)
    rot = unreal.Rotator(0.0, yaw, 0.0)
    actor = eas.spawn_actor_from_class(npc_cls, loc, rot)
    actor.set_actor_label(lbl)
    actor.set_folder_path('04_Spitzel_Blockwarte')
    actor.set_editor_property('Codename', codename)
    actor.set_editor_property('bPatrols', patrols)
    actor.set_editor_property('PatrolOffset', unreal.Vector(poff[0], poff[1], poff[2]))
    actor.set_editor_property('CustomInterceptedLine', line)
    actor.call_method('SetInformantRoleIndex', (role_idx,))
    print(f'  NPC {lbl:34s} [{ROLE_NAMES[role_idx]:9s}] @ ({gx:7.0f}, {gy:7.0f}, {gz:6.1f}) [{hit_name}]')

# Verify all placed actors in L_Schlossberg
cams = unreal.GameplayStatics.get_all_actors_of_class(ed_w, cam_cls)
npcs = unreal.GameplayStatics.get_all_actors_of_class(ed_w, npc_cls)
print(f'VERIFIED_IN_L_SCHLOSSBERG: {len(cams)} cameras, {len(npcs)} NPCs')

# Save L_Schlossberg and all dirty packages cleanly
saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('SAVE_DIRTY_PACKAGES:', saved)
