"""Blueprints of what swims: the creatures, their litters, the reef they come out of and the
defences of the water. Runs after chthon_sky.py, with the same helpers."""
from chthon_units import M, P, U, cue, lua, melee, lob, proj, unit, SOFT, HARD, FAR, PLANES
from chthon_faction import PLANTED, QUEEN, LATER, PLANTED2, PLANTED3, building, aim
from chthon_arsenal import silo, STOP
from chthon_sky import pit, eggs, NAVY
import os

UPON = {'Water': 'Land|Water|Seabed', 'Land': 'Land|Water|Seabed'}
UP = {'Water': 'Air', 'Land': 'Air'}
UNDER = {'Water': 'Water|Seabed|Sub', 'Land': 'Water|Seabed|Sub', 'Sub': 'Water|Seabed|Sub', 'Seabed': 'Water|Seabed|Sub'}
ANTINAVY = ['SUBMERSIBLE', 'MOBILE NAVAL EXPERIMENTAL', 'MOBILE NAVAL TECH3', 'MOBILE NAVAL TECH2', 'MOBILE NAVAL', '(STRUCTURE * DEFENSE - ANTIMISSILE - ANTIAIR)', 'ALLUNITS']
GUNS = ['MOBILE NAVAL EXPERIMENTAL', 'MOBILE NAVAL TECH3', 'STRUCTURE DEFENSE', 'MOBILE', 'ALLUNITS']


def turret(w, n='', yaw=180, at=0, speed=70):
    return {**w, 'Turreted': True, 'TurretBoneYaw': f'Yaw{n}', 'TurretBonePitch': f'Pitch{n}', 'TurretBoneMuzzle': f'Muzzle{n}', 'TurretDualManipulators': False, 'TurretPitch': 12, 'TurretPitchRange': 40, 'TurretPitchSpeed': 60, 'TurretYaw': at, 'TurretYawRange': yaw, 'TurretYawSpeed': speed, 'FiringTolerance': 6}


def eels(dmg, rng, every, shots, bones, gap=.2, **k):
    """Live torpedoes."""
    w = dict(Label='Eels', DisplayName='Eels', Damage=dmg, DamageRadius=0, MaxRadius=rng, RateOfFire=1 / every, NPBones=bones, NPShots=shots, NPGap=gap, ProjectileId=f'{P}/projectiles/CHEel/CHEel_proj.bp', MuzzleVelocity=5, FiringTolerance=180, Turreted=False,
             Audio={'Fire': cue('Eel_Launch', 'Weapon_LodCutoff')}, prio=ANTINAVY, cat='Anti Navy', caps=UNDER, TargetRestrictDisallow='UNTARGETABLE, HOVER')
    w.update(k)
    return w


def snap(rng, every, label='Snap', name='Snap', sound='Swatter_Lash'):
    """Takes torpedoes out of the water."""
    return dict(Label=label, DisplayName=name, Damage=1, NPSays=0, MaxRadius=rng, RateOfFire=round(1 / every, 4), FiringTolerance=180, Turreted=False, TargetRestrictOnlyAllow='TORPEDO', TargetType='RULEWTT_Projectile', Audio={'Fire': cue(sound, 'Weapon_LodCutoff')},
                prio=None, cat='Defense', caps=UNDER)


def zap(rng, every):
    return dict(Label='Zap', DisplayName='Zap', Damage=1, NPSays=0, MaxRadius=rng, RateOfFire=round(1 / every, 4), FiringTolerance=180, Turreted=False, TargetRestrictOnlyAllow='TACTICAL MISSILE', TargetType='RULEWTT_Projectile', prio=None, cat='Defense', caps=UP)


def swims(bp, u):
    """From something that walks to something that swims."""
    f = u['swim']
    for k in ('AnimationWalk', 'AnimationWalkRate', 'AnimationDeath', 'MovementEffects'): bp['Display'].pop(k, None)
    keep = {k: v for k, v in bp['Physics'].items() if k in ('BuildOnLayerCaps', 'SkirtOffsetX', 'SkirtOffsetZ', 'SkirtSizeX', 'SkirtSizeZ')}
    if 'BuildOnLayerCaps' in keep: keep['BuildOnLayerCaps'] = {**keep['BuildOnLayerCaps'], 'LAYER_Land': False, 'LAYER_Water': True}
    sub = f['kind'] == 'sub'
    speed = u['speed']
    bp['Physics'] = {**keep, 'BackUpDistance': 5, 'CatchUpAcc': 10, 'DragCoefficient': .2, 'MaxAcceleration': u['accel'], 'MaxBrake': u['accel'], 'MaxSpeed': speed, 'MaxSpeedReverse': speed * .8, 'MaxSteerForce': 5, 'TurnRadius': f.get('radius', 8), 'TurnRate': u['turn'],
                     'MotionType': {'ship': 'RULEUMT_Water', 'sub': 'RULEUMT_SurfacingSub', 'beach': 'RULEUMT_AmphibiousFloating'}[f['kind']]}
    if sub: bp['Physics'].update({'Elevation': -f['deep'], 'DiveSurfaceSpeed': 2.5 if f['deep'] > 4 else 1})
    if f['kind'] == 'beach': bp['Physics'].update({'AltMotionType': 'RULEUMT_Water', 'LandSpeedMultiplier': .35, 'LayerChangeOffsetHeight': -.6})
    a, c = f['foot']
    bp['Footprint'] = {'SizeX': a, 'SizeZ': c, **({'SizeY': .6} if sub else {}), 'MinWaterDepth': f.get('water', 1.5)}
    if f['kind'] == 'beach': bp['Footprint'].pop('MinWaterDepth'); bp['AltFootprint'] = {'MinWaterDepth': 1.5, 'SizeX': a, 'SizeZ': c}
    bp['CollisionOffsetY'] = -round(u['size'][1] * .35, 2)
    if f.get('dive'): bp['General']['CommandCaps']['RULEUCC_Dive'] = True
    bp['General']['CommandCaps'].pop('RULEUCC_CallTransport', None)
    bp['General']['CommandCaps'].update({f'RULEUCC_{c}': True for c in f.get('caps', [])})
    bp['General']['Icon'] = 'sea'
    bp['Intel'].update({'WaterVisionRadius': round(u['vision'] / 4) * 4, **({'SonarRadius': f['sonar']} if f.get('sonar') else {})})
    bp['Wreckage']['WreckageLayers'] = {'Land': True, 'Seabed': True, 'Water': True, 'Sub': True}
    bp['Defense']['SubThreatLevel'] = round(u['mass'] / 14) if 'ANTINAVY' in u['cats'] else 0
    bp['AI'] = {'GuardScanRadius': f.get('scan', 40), 'GuardReturnRadius': 60}
    if f.get('arm'):
        bp['General'].update({'CapCost': 0, 'CommandCaps': {'RULEUCC_Stop': True}})
        bp['Physics'].update({'MaxSpeed': .01, 'MaxSpeedReverse': 0})
        bp['Wreckage'] = {**bp['Wreckage'], 'MassMult': 0}
    if f.get('eco'): bp['Economy'].update(f['eco'])
    if f.get('audio'): bp['Audio'].update(f['audio'])


def swimmer(i, kind, foot, **k):
    u = dict(realm='NAVAL', shape=swims, walk=1, feet=(), move='Sea_Loop')
    swim = dict(kind=kind, foot=foot)
    for q in ('deep', 'sonar', 'dive', 'scan', 'arm', 'radius', 'eco', 'caps', 'water', 'audio'):
        if q in k: swim[q] = k.pop(q)
    u.update(k, swim=swim)
    if kind == 'sub': u['cats'] = u['cats'] + ['SUBMERSIBLE', 'OVERLAYSONAR']
    U[i] = u
    unit(i, u)


SIDES = ['Torpedo_L', 'Torpedo_R']


def creatures():
    swimmer('CHS0103', 'ship', (2, 4), name='Shoalback', head='a raft of reef that spits. Where there is one, the others last longer.', desc='Living Frigate', tier=1, icon='icon_ship1_directfire', hp=2050, mass=270, energy=2300, time=1250, speed=5.2, turn=60, accel=5, vision=32, scale=.72, size=(2.4, 1.3, 3.8), radar=52, sonar=52,
            call='Reef_Call', death='Reef_Death', cats=['DIRECTFIRE', 'FRIGATE', 'OVERLAYRADAR', 'OVERLAYSONAR', 'RADAR', 'SONAR'], abilities=['Radar', 'Sonar', 'Heals those that swim near it'],
            weapons=[turret(lob('Spit', 'CHBile', 64, 1.1, 29, 1, ['Muzzle'], 30, 5, 'Basilisk_Spit', name='Bile', NPSpread=.4, NPMuzzle='acid_flash', NPMuzzleScale=.35, prio=GUNS, caps=UPON))])
    swimmer('CHS0104', 'sub', (1, 2), name='Needlefry', head='a mouth with a tail, and never alone.', desc='Shoal of Hunters', tier=1, icon='icon_sub1_antinavy', hp=290, mass=130, energy=1040, time=520, speed=6, turn=110, accel=7, vision=26, scale=.52, size=(.8, .6, 2.2), deep=1.5, dive=True, sonar=36, radius=4,
            call='Fry_Call', death='Fry_Death', cats=['ANTINAVY', 'OVERLAYANTINAVY', 'T1SUBMARINE'], abilities=['Live torpedoes', 'Stronger in a shoal'], weapons=[eels(56, 32, 4, 2, ['Muzzle'])])
    swimmer('CHS0102', 'ship', (1, 1), name='Stingbell', head='a jellyfish that looks up.', desc='Storm Bell', tier=1, icon='icon_ship1_antiair', hp=700, mass=110, energy=1300, time=600, speed=4.8, turn=90, accel=5, vision=28, scale=.62, size=(1.4, 1.6, 1.4),
            call='Bell_Call', death='Bell_Death', cats=['ANTIAIR', 'OVERLAYANTIAIR'], extra={'Bolt': 'Storm_Bolt'}, abilities=['Its lightning brings down aircraft'],
            weapons=[dict(Label='Storm', DisplayName='Lightning', Damage=58, DamageRadius=0, MaxRadius=38, RateOfFire=1, FiringTolerance=180, Turreted=False, cat='Anti Air', cannot_ground=True, caps=UP, prio=PLANES)])
    swimmer('CHS0201', 'beach', (3, 7), name='Reefbreaker', head='a reef with two mouths. On the shore it is a fortress.', desc='Living Destroyer', tier=2, icon='icon_ship2_directfire', hp=7000, mass=2250, energy=15500, time=10000, speed=4.4, turn=45, accel=3.5, vision=36, scale=.60, size=(3.0, 2.0, 6.4), sonar=40,
            call='Reef_Call', death='Reef_Death', cats=['DIRECTFIRE', 'DESTROYER', 'ANTINAVY', 'OVERLAYANTINAVY', 'OVERLAYSONAR', 'AMPHIBIOUS'], extra={'Root': 'Rooted'}, abilities=['Takes root on the shore', 'Live torpedoes', 'Eats torpedoes', 'Crawls on land'],
            weapons=[turret(lob('Front', 'CHBile', 165, 1.4, 76, .72, ['Muzzle1'], 38, 8, 'Basilisk_Spit', name='Front mouth', NPSpread=.9, NPMuzzle='acid_flash', NPMuzzleScale=.6, prio=GUNS, caps=UPON), '1', 160), turret(lob('Back', 'CHBile', 165, 1.4, 76, .72, ['Muzzle2'], 38, 8, 'Basilisk_Spit', name='Back mouth', NPSpread=.9, NPMuzzle='acid_flash', NPMuzzleScale=.6, prio=GUNS, caps=UPON), '2', 180),
                     eels(95, 45, 4, 4, SIDES), snap(28, 3)])
    swimmer('CHS0202', 'ship', (3, 5), name='Medusa', head='nothing flies over it twice.', desc='Living Cruiser', tier=2, icon='icon_ship2_antiair', hp=3200, mass=2000, energy=18500, time=8000, speed=4.3, turn=50, accel=3.5, vision=50, scale=.86, size=(3.4, 3.4, 5.0), radar=132,
            call='Bell_Call', death='Bell_Death', cats=['ANTIAIR', 'CRUISER', 'ANTIMISSILE', 'OVERLAYANTIAIR', 'OVERLAYRADAR', 'OVERLAYDEFENSE', 'WEAKDIRECTFIRE'], extra={'Bolt': 'Storm_Bolt'}, abilities=['Lightning that jumps between aircraft', 'Burns tactical missiles', 'Radar'],
            weapons=[dict(Label='Storm', DisplayName='Lightning', Damage=310, DamageRadius=0, MaxRadius=68, RateOfFire=.75, FiringTolerance=180, Turreted=False, cat='Anti Air', cannot_ground=True, caps=UP, prio=PLANES),
                     dict(Label='Arc', DisplayName='Arc', Damage=135, DamageRadius=0, MaxRadius=50, RateOfFire=.6, FiringTolerance=180, Turreted=False, cat='Direct Fire', caps=UPON, prio=GUNS), zap(44, 1.6)])
    swimmer('CHS0204', 'sub', (2, 3), name='Remora', head='it holds on to a hull, drinks, and goes wherever that goes.', desc='Living Hunter', tier=2, icon='icon_sub2_antinavy', hp=1500, mass=900, energy=7400, time=4200, speed=6.2, turn=80, accel=6, vision=32, scale=.62, size=(1.5, .9, 3.2), deep=1.8, dive=True, sonar=60, radius=5,
            call='Fry_Call', death='Fry_Death', cats=['ANTINAVY', 'OVERLAYANTINAVY', 'T2SUBMARINE'], extra={'Latch': 'Vaulter_Bite'}, abilities=['Holds on to hulls and drinks', 'Live torpedoes', 'Eats torpedoes'], weapons=[eels(110, 45, 4, 3, ['Muzzle']), snap(25, 8)])
    swimmer('CHS0302', 'ship', (5, 13), name='Maelstrom', head='it blows, and where its breath falls the sea opens.', desc='Living Battleship', tier=3, icon='icon_ship3_directfire', hp=42000, mass=9500, energy=66000, time=30300, speed=3.0, turn=30, accel=2.4, vision=52, scale=.80, size=(5.4, 5.0, 11.6), sonar=48, radar=48, radius=22, water=2,
            call='Maelstrom_Call', death='Leviathan_Death', cats=['DIRECTFIRE', 'BATTLESHIP', 'ANTINAVY', 'OVERLAYANTINAVY', 'OVERLAYSONAR', 'OVERLAYRADAR'], abilities=['Shoots from very far away', 'Opens whirlpools', 'Live torpedoes', 'Eats torpedoes'], scan=60,
            weapons=[{**turret(lob('Breath', 'CHBreath', 3200, 4.5, 150, 1 / 11, ['Muzzle'], 46, 9, 'Maelstrom_Shot', name='Breath', NPSpread=3.2, NPMuzzle='hatch', NPMuzzleScale=2, prio=['MOBILE NAVAL EXPERIMENTAL', 'MOBILE NAVAL TECH3', 'STRUCTURE DEFENSE', 'STRUCTURE', 'MOBILE NAVAL', 'ALLUNITS'], caps=UPON), '', 180, 0, 28), 'min': 24, 'FiringTolerance': 10},
                     eels(130, 48, 5, 4, SIDES), snap(34, 2)])
    swimmer('CHS0303', 'ship', (5, 7), name='Atoll', head='the fleet lives under its caps.', desc='Living Heavy Cruiser', tier=3, icon='icon_ship3_shield', hp=16000, mass=5000, energy=52000, time=18000, speed=3.6, turn=40, accel=3, vision=46, scale=.86, size=(6.6, 4.6, 7.0), radius=12, water=2,
            call='Reef_Call', death='Leviathan_Death', cats=['ANTIAIR', 'SHIELD', 'DEFENSE', 'OVERLAYANTIAIR', 'OVERLAYDEFENSE'], extra={'Puff': 'Veilcap_Puff', 'Wilt': 'Veilcap_Death'}, abilities=['Its cloud takes the damage of the fleet', 'Leeches for the planes'], upkeep=300,
            weapons=[lob('Leeches', 'CHLeech', 95, 0, 68, .6, [f'Muzzle{k}' for k in (1, 2, 3, 4)], 34, 0, 'Vaulter_Leap', name='Leeches', NPShots=4, NPGap=.13, NPSpread=.3, NPHoming=300, CannotAttackGround=True, NPMuzzle='hatch', NPMuzzleScale=.35, prio=PLANES, cat='Anti Air', caps=UP)])
    spore = silo('Spore', 'CHSpore', 3, 460, 100, 1, 'Spore_Launch', 'Great Spore', Damage=0, DamageType='Nuke', NukeWeapon=True, MuzzleVelocity=0, NukeInnerRingDamage=16000, NukeInnerRingRadius=30, NukeInnerRingTicks=24, NukeInnerRingTotalTime=0,
                 NukeOuterRingDamage=500, NukeOuterRingRadius=40, NukeOuterRingTicks=20, NukeOuterRingTotalTime=0, FireTargetLayerCapsTable={'Water': 'Land|Water|Seabed'})
    worm = silo('Worm', 'CHWorm', 5, 200, 20, 10 / 30, 'Worm_Dive', 'Tunnelling worm', Damage=6000, DamageRadius=3, FireTargetLayerCapsTable={'Water': 'Land|Water|Seabed'})
    swimmer('CHS0304', 'sub', (2, 8), name='Abyssal', head='a trench with three seeds on its back.', desc='Strategic Submarine', tier=3, icon='icon_sub3_missile', hp=5000, mass=9500, energy=152000, time=20000, speed=3.2, turn=35, accel=2.5, vision=26, scale=.62, size=(2.6, 1.8, 9.2), deep=2.4, dive=True, sonar=60, radius=16,
            call='Maelstrom_Call', death='Leviathan_Death', cats=['INDIRECTFIRE', 'NUKE', 'SILO', 'STRATEGIC', 'T3SUBMARINE', 'SHOWATTACKRETICLE'], extra={'Dive': 'Worm_Dive'}, abilities=['Strategic missile', 'Tunnelling worms', 'It has to come up to use them'], raw=[worm, spore], weapons=[],
            eco={'BuildRate': 1080}, caps=['Nuke', 'Pause', 'SiloBuildNuke', 'SiloBuildTactical', 'Tactical'], audio={'NuclearLaunchDetected': "=Sound { Bank = 'XGG', Cue = 'Computer_Computer_MissileLaunch_01351' }"})
    swimmer('CHS0305', 'ship', (4, 7), name='Strangler', head='a knot of arms around a mouth.', desc='Living Grappler', tier=3, icon='icon_ship3_antinavy', hp=30000, mass=6500, energy=56000, time=22000, speed=4.8, turn=55, accel=4, vision=36, scale=.86, size=(5.2, 3.4, 7.6), sonar=60, radius=10, water=2,
            call='Strangler_Call', death='Leviathan_Death', cats=['ANTINAVY', 'DIRECTFIRE', 'OVERLAYANTINAVY', 'OVERLAYSONAR'], extra={'Grip': 'Vaulter_Bite', 'Chew': 'Gullet_Chew', 'Spawn': 'Pit_Birth'}, abilities=['Takes hold of ships and chews them', 'Lays eggs that sink and burst', 'Live torpedoes', 'Eats torpedoes'], scan=50,
            weapons=[lob('Roe', 'CHRoe', 420, 2.8, 24, .22, ['Muzzle'], 13, 12, 'Roe_Throw', name='Eggs', NPShots=5, NPGap=.12, NPSpread=2.6, prio=ANTINAVY, cat='Anti Navy', caps=UNDER), eels(150, 34, 4.5, 6, ['Muzzle'], .14), snap(30, 2)])
    swimmer('CHS0401', 'sub', (6, 8), name='Kraken', head='what lives at the bottom.', desc='Experimental Horror', tier=4, icon='icon_experimental_generic', hp=70000, mass=28000, energy=420000, time=44000, root=16, regen=70, speed=2.6, turn=30, accel=2, vision=52, scale=.74, size=(6.4, 4.6, 10.5), deep=6, dive=True, sonar=112, radius=14, water=3,
            builders=['BUILTBYTIER3ENGINEER', 'BUILTBYTIER3COMMANDER', 'NEEDMOBILEBUILD', 'DRAGBUILD', 'LOWSELECTPRIO', 'SNIPEMODE'], call='Kraken_Call', death='Leviathan_Death', cats=['ANTINAVY', 'DIRECTFIRE', 'OVERLAYANTINAVY'], extra={'Roar': 'Kraken_Call'}, scan=70,
            abilities=['Its arms come up on their own', 'It lives at the bottom', 'Opens a whirlpool over itself', 'Eats torpedoes'], weapons=[eels(260, 60, 4, 6, ['Muzzle'], .15), snap(40, 1.2)])
    swimmer('CHS9001', 'ship', (1, 1), name='Arm of the Kraken', head='one of the arms of the Kraken.', desc='Arm', tier=3, icon='icon_ship3_directfire', hp=6500, mass=60, energy=100, time=100, speed=.01, turn=30, accel=1, vision=14, scale=.66, size=(1.6, 5.5, 1.6), arm=True, water=.5,
            call='Kraken_Call', death='Reef_Death', cats=['UNSELECTABLE', 'NPARM'], extra={'Rise': 'Eel_Launch', 'Slam': 'Arm_Slam'}, abilities=['Grows back while the Kraken lives'], weapons=[])


SEA_LITTERS = {'CHN0103': ('CHS0103', 1, 20, ['DIRECTFIRE', 'FRIGATE']), 'CHN0104': ('CHS0104', 3, 25, ['ANTINAVY']), 'CHN0102': ('CHS0102', 2, 30, ['ANTIAIR']),
               'CHN0201': ('CHS0201', 1, 20, ['DIRECTFIRE', 'DESTROYER']), 'CHN0202': ('CHS0202', 1, 30, ['ANTIAIR', 'CRUISER']), 'CHN0204': ('CHS0204', 1, 25, ['ANTINAVY']),
               'CHN0302': ('CHS0302', 1, 20, ['DIRECTFIRE', 'BATTLESHIP']), 'CHN0303': ('CHS0303', 1, 40, ['ANTIAIR', 'SHIELD']), 'CHN0304': ('CHS0304', 1, 35, ['NUKE', 'STRATEGIC']), 'CHN0305': ('CHS0305', 1, 25, ['ANTINAVY', 'DIRECTFIRE'])}


def buildings():
    wet = lambda depth, **k: {'BuildOnLayerCaps': {'LAYER_Air': False, 'LAYER_Land': False, 'LAYER_Orbit': False, 'LAYER_Seabed': False, 'LAYER_Sub': False, 'LAYER_Water': True}, 'FlattenSkirt': False, **k}
    out = [{'UnitSpin': 0, 'X': 0, 'Y': 0, 'Z': 9}, {'UnitSpin': 180, 'X': 0, 'Y': 0, 'Z': -9}]

    def reef(i, name, hp, mass, energy, time, scale, size, regen, tier, rate, store, by, up, head):
        pit(i, name, 'Naval', 'NAVAL', hp, mass, energy, time, scale, size, regen, tier, rate, store, by, up, 'chb0103', head, 13, skirt=12, foot=9, physics=wet(1.5, RollOffPoints=out), mycelium=12)
    reef('CHB0103', 'Spawning Reef', 3000, 300, 1500, 300, .80, (8.6, 1.4, 8.6), 10, 1, 20, 80, PLANTED + QUEEN, (None, 'chb0203'), 'a ring of reef around a pool. What it breeds leaves by the mouth.')
    reef('CHB0203', 'Deep Spawning Reef', 10500, 2000, 10000, 3200, .80, (9.2, 1.8, 9.2), 20, 2, 90, 160, ['BUILTBYTIER1FACTORY'], ('chb0103', 'chb0303'), 'the reef, with more on top of it.')
    reef('CHB0303', 'Great Spawning Reef', 16000, 9500, 45000, 21600, .78, (9.8, 2.2, 9.8), 32, 3, 150, 320, ['BUILTBYTIER2FACTORY'], ('chb0203', None), 'the oldest reef.')
    gun = lambda w: aim({**{k: v for k, v in w.items() if k not in ('prio', 'cat', 'caps')}, 'TargetRestrictDisallow_': None}, w['prio'], w['cat'], w['caps'], 'UWRC_AntiNavy')
    building('CHB2109', 'Polyp', 'Torpedo Launcher', 'icon_structure1_antinavy', 1100, 420, 3400, 430, .60, skirt=1, size=(1.6, 1.5, 1.6), sort=126, mycelium=5, regen=2, threat=6, voice='Spine_Call',
             head='it floats, and grows with what it kills: more mouths, and more coral.', cats=['ANTINAVY', 'CQUEMOV', 'DEFENSE', 'OVERLAYANTINAVY', 'OVERLAYSONAR', 'SIZE4', 'SNIPEMODE', 'SORTDEFENSE'], by=PLANTED + QUEEN, caps=STOP, abilities=['Live torpedoes', 'Grows with what it kills'],
             physics=wet(1.5), intel={'VisionRadius': 20, 'WaterVisionRadius': 32, 'SonarRadius': 48}, weapons=[gun(turret(eels(185, 44, 4, 3, ['Muzzle1', 'Muzzle2', 'Muzzle3']), '', 180, 0, 60) | {'TurretBoneMuzzle': 'Muzzle1', 'FiringTolerance': 40})], audio={'Grow': cue('Grow')}, fed=(250, 900))
    building('CHB2205', 'Roe Buoy', 'Depth Charge Launcher', 'icon_structure2_antinavy', 5200, 1080, 9000, 1450, .68, skirt=3, foot=2, size=(2.8, 1.9, 2.8), sort=127, tier=2, mycelium=6, regen=6, threat=20, voice='Drink', bar=1.4,
             head='it throws eggs that sink. Nothing stops an egg.', cats=['ANTINAVY', 'CQUEMOV', 'DEFENSE', 'OVERLAYANTINAVY', 'OVERLAYSONAR', 'SIZE4', 'SNIPEMODE', 'SORTDEFENSE'], by=PLANTED2, caps=STOP, abilities=['Eggs that sink and burst', 'They cannot be shot down'],
             physics=wet(1.5), intel={'VisionRadius': 26, 'WaterVisionRadius': 44, 'SonarRadius': 60},
             weapons=[aim(lob('Roe', 'CHRoe', 260, 3, 54, .33, ['Muzzle1', 'Muzzle2', 'Muzzle3', 'Muzzle4'], 17, 11, 'Roe_Throw', name='Eggs', NPShots=4, NPGap=.14, NPSpread=1.8), ANTINAVY, 'Anti Navy', UNDER, 'UWRC_AntiNavy')])
    building('CHB2308', 'Coral Choir', 'Torpedo Ambushing System', 'icon_structure3_antinavy', 9500, 3000, 25000, 4100, .74, skirt=3, foot=2, size=(3.0, 7.4, 3.0), sort=128, tier=3, mycelium=8, regen=12, threat=50, voice='Choir_Call', bar=2, clip='idle', near=240, far=460,
             head='it grows on the bottom, tall, and sends the torpedoes back.', cats=['ANTINAVY', 'CQUEMOV', 'DEFENSE', 'OVERLAYANTINAVY', 'OVERLAYSONAR', 'SIZE4', 'SNIPEMODE', 'SORTDEFENSE', 'SUBMERSIBLE'], by=PLANTED3, caps=STOP, abilities=['Lives on the bottom', 'Returns torpedoes', 'Live torpedoes'],
             physics={'BuildOnLayerCaps': {'LAYER_Air': False, 'LAYER_Land': False, 'LAYER_Orbit': False, 'LAYER_Seabed': True, 'LAYER_Sub': False, 'LAYER_Water': False}, 'FlattenSkirt': False, 'MaxGroundVariation': 30}, intel={'VisionRadius': 26, 'WaterVisionRadius': 56, 'SonarRadius': 76},
             weapons=[gun(eels(260, 72, 4, 6, [f'Muzzle{k}' for k in (1, 3, 5, 2, 4, 6)], .16)), aim({**{k: v for k, v in snap(36, 1, 'Choir', 'Choir', 'Choir_Sing').items() if k not in ('prio', 'cat', 'caps')}, 'RangeCategory_': None}, None, 'Defense', UNDER, 'UWRC_Countermeasure')])
    toggle = {'ToggleCaps': {'RULEUTC_IntelToggle': True}, 'OrderOverrides': {'RULEUTC_IntelToggle': {'bitmapId': 'sonar', 'helpText': 'toggle_sonar'}}}
    building('CHB3102', 'Tide Ear', 'Sonar System', 'icon_structure1_intel', 380, 150, 1250, 125, .52, skirt=1, size=(1.1, 1.3, 1.1), sort=186, mycelium=4, up=(None, 'chb3202'), clip='idle', head='an ear under the water.', cats=['CQUEMOV', 'INTELLIGENCE', 'OVERLAYSONAR', 'SHOWQUEUE', 'SIZE4', 'SONAR', 'SORTINTEL'], by=PLANTED + LATER[:1],
             eco={'MaintenanceConsumptionPerSecondEnergy': 20, 'BuildRate': 13, 'BuildableCategory': ['chb3202']}, caps=['Pause'], general={'ConstructionBar': True, **toggle}, intel={'SonarRadius': 160, 'ReactivateTime': 2, 'ShowIntelOnSelect': True, 'WaterVisionRadius': 24}, abilities=['Sonar', 'Hears whoever fights'], physics=wet(1.5))
    building('CHB3202', 'Great Tide Ear', 'Sonar System', 'icon_structure2_intel', 780, 300, 7200, 780, .52, skirt=1, size=(1.4, 1.7, 1.4), sort=188, tier=2, mycelium=5, up=('chb3102', None), clip='idle', head='the same ear, that hears the other shore.', cats=['CQUEMOV', 'INTELLIGENCE', 'OVERLAYSONAR', 'SIZE4', 'SONAR', 'SORTINTEL'], by=PLANTED2,
             eco={'MaintenanceConsumptionPerSecondEnergy': 100}, caps=['Pause'], general={'UpgradesFromBase': 'chb3102', **toggle}, intel={'SonarRadius': 288, 'ReactivateTime': 5, 'ShowIntelOnSelect': True, 'VisionRadius': 24, 'WaterVisionRadius': 32}, abilities=['Sonar', 'Hears whoever fights'], physics=wet(1.5))


def shells():
    proj('CHEel', 'Eel', {'trail': [], 'impact': ['gore_drops', 'gore', 'foam', 'slag_flash'], 'scale': .8}, 'Eel_Hit', BASE='sea.lua', CATS=['ANTINAVY', 'NOSPLASHDAMAGE', 'TORPEDO'], MESH=('CHX0011', .42),
         PHYS={'Acceleration': 6, 'AccelerationRange': 1, 'DestroyOnWater': False, 'InitialSpeed': 4, 'Lifetime': 12, 'MaxSpeed': 15, 'MaxZigZag': 1.2, 'ZigZagFrequency': .5, 'StayUnderwater': True, 'TrackTarget': True, 'TurnRate': 170, 'UseGravity': True}, MORE={'Defense': {'Health': 1, 'MaxHealth': 1}, 'DesiredShooterCap': 1})
    proj('CHRoe', 'Egg', {'trail': [], 'impact': ['slag_flash', 'slag_drops', 'gore', 'foam'], 'scale': 1.3}, 'Roe_Burst', BASE='sea.lua', CATS=['ANTINAVY', 'NOSPLASHDAMAGE'], MESH=('CHX0012', .52), PHYS={'DestroyOnWater': False, 'Lifetime': 14, 'VelocityAlign': False}, NPShake=[14, .5, .3])
    proj('CHBreath', 'Breath', {'trail': ['foamball', 'acid_trail'], 'impact': ['splash', 'foam', 'acid_ring', 'quake'], 'scale': 2.6}, 'Maelstrom_Hit', BASE='sea.lua', MESH=('CHX0004', .32), PHYS={'Lifetime': 16, 'DestroyOnWater': True}, NPShake=[40, 1.6, .5])


if __name__ == '__main__':
    creatures(); buildings(); shells(); eggs(SEA_LITTERS)
    print('sea ready')
