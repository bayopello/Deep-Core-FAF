"""Blueprints of what flies: the creatures, their litters, the tower they come out of and the
perch where they rest. Runs after chthon_arsenal.py, with the same helpers."""
from chthon_units import M, P, U, cue, lua, melee, lob, proj, unit, SOFT, HARD, FAR, PLANES
from chthon_faction import PLANTED, QUEEN, LATER, PLANTED2, PLANTED3, RING, building, lods, litters
import os

DOWN = {'Air': 'Land|Water|Seabed', 'Land': 'Land|Water|Seabed', 'Water': 'Land|Water|Seabed'}
UPON = {'Air': 'Air', 'Land': 'Air', 'Water': 'Air'}
BOTH = {'Air': 'Air|Land|Water|Seabed', 'Land': 'Air|Land|Water|Seabed', 'Water': 'Air|Land|Water|Seabed'}
WET = {'Air': 'Water|Seabed|Sub', 'Land': 'Water|Seabed|Sub', 'Water': 'Water|Seabed|Sub'}
NAVY = ['MOBILE NAVAL EXPERIMENTAL', 'MOBILE NAVAL TECH3', 'MOBILE NAVAL', 'STRUCTURE', 'ALLUNITS']
SHIPS = ['EXPERIMENTAL', 'MOBILE TECH3', 'STRUCTURE TECH3', 'STRUCTURE TECH2', '(ALLUNITS - SPECIALLOWPRI)']


def hover(speed, turn=1.0, near=1.0, lift=7):
    """It stops in the air, and stays around its prey."""
    return dict(AutoLandTime=1, BankFactor=.2, BankForward=False, CanFly=True, CirclingDirChange=True, CirclingDirChangeFrequencySec=2, CirclingElevationChangeRatio=.25, CirclingRadiusChangeMaxRatio=round(.7 * near, 2), CirclingRadiusChangeMinRatio=round(.45 * near, 2),
                CirclingRadiusVsAirMult=.66, CirclingTurnMult=3, KLift=3, KLiftDamping=2.5, KMove=.8 * turn, KMoveDamping=2, KTurn=.9 * turn, KTurnDamping=1.6, LiftFactor=lift, MaxAirspeed=speed, MinAirspeed=3, StartTurnDistance=5, Winged=False)


def glide(speed, turn=1.2, engage=50, away=32, slow=None, fight=None):
    """It flies past, and comes back."""
    return dict(AutoLandTime=1, BankFactor=2, BankForward=False, BreakOffDistance=away, BreakOffIfNearNewTarget=True, BreakOffTrigger=20, CanFly=True, CombatTurnSpeed=fight or turn, EngageDistance=engage, KLift=3, KLiftDamping=2.5, KMove=1, KMoveDamping=1.5,
                KRoll=2, KRollDamping=2, KTurn=1, KTurnDamping=1.4, LiftFactor=8, MaxAirspeed=speed, MinAirspeed=slow or round(speed * .85, 1), PredictAheadForBombDrop=3, RandomBreakOffDistanceMult=1.5, StartTurnDistance=2, TightTurnMultiplier=.5, TurnSpeed=turn, Winged=True)


def bomb(label, projectile, dmg, radius, every, sound, name, rng=40, row=0, caps=DOWN, prio=HARD, **k):
    w = dict(Label=label, DisplayName=name, Damage=dmg, DamageRadius=radius, MaxRadius=rng, RateOfFire=1 / every, NPBones=['Muzzle'], NPDrop=20, NPRow=row, ProjectileId=f'{P}/projectiles/{projectile}/{projectile}_proj.bp', MuzzleVelocity=0,
             Audio={'Fire': cue(sound, 'Weapon_LodCutoff')}, FiringTolerance=6, Turreted=False, NeedToComputeBombDrop=True, BombDropThreshold=3, FixBombTrajectory=True, AutoInitiateAttackCommand=True, prio=prio, cat='Bomb', caps=caps)
    w.update(k)
    return w


def dive(projectile, dmg, radius, sound, name, rng=22, caps=DOWN, prio=SHIPS, cat='Kamikaze', **k):
    w = dict(Label='Dive', DisplayName=name, Damage=dmg, DamageRadius=radius, MaxRadius=rng, RateOfFire=5, ProjectileId=f'{P}/projectiles/{projectile}/{projectile}_proj.bp', MuzzleVelocity=14, FiringTolerance=180, Turreted=False,
             Audio={'Fire': cue(sound, 'Weapon_LodCutoff')}, prio=prio, cat=cat, caps=caps, NPSays=round(dmg))
    w.update(k)
    return w


def flies(bp, u):
    """From something that walks to something that flies."""
    f = u['fly']
    for k in ('AnimationWalk', 'AnimationWalkRate', 'AnimationDeath', 'MovementEffects'): bp['Display'].pop(k, None)
    bp['Air'] = f['air']
    bp['Physics'] = {**{k: v for k, v in bp['Physics'].items() if k in ('BuildOnLayerCaps', 'SkirtOffsetX', 'SkirtOffsetZ', 'SkirtSizeX', 'SkirtSizeZ')}, 'Elevation': f['high'], 'GroundCollisionOffset': 1.2, 'MaxSpeed': .5, 'MotionType': 'RULEUMT_Air'}
    if u['tier'] < 4: bp['Transport'] = {'AirClass': True, 'TransportClass': 1 if u['tier'] < 3 else 2}
    if f.get('carry'): bp['Transport'] = {'AirClass': True, 'TransportClass': 10, **f['carry']}
    if u['tier'] == 4 or f.get('carry'): bp['Air'] = {**bp['Air'], 'EnableVisionWhileFalling': True} if u['tier'] == 4 else bp['Air']
    bp['General']['Icon'] = 'air'
    bp['SizeSphere'] = round(max(max(u['size'][0], u['size'][2]) * .55, f['air']['MaxAirspeed'] * .1 + .05), 2)
    if f.get('bones'): bp['General']['CommandCaps'].update({'RULEUCC_Transport': True, 'RULEUCC_Ferry': True, 'RULEUCC_CallTransport': False})
    if f.get('drone'):
        bp['General'].update({'CapCost': 0, 'CommandCaps': {'RULEUCC_Attack': True, 'RULEUCC_Move': True, 'RULEUCC_Stop': True, 'RULEUCC_Guard': True}})
        bp['Wreckage'] = {**bp['Wreckage'], 'MassMult': 0}
    bp['Weapon'].append(dict(AboveWaterTargetsOnly=True, Damage=f['crash'][0], DamageFriendly=True, DamageRadius=f['crash'][1], DamageType='Normal', DisplayName='Air Crash', DummyWeapon=True, FiringTolerance=2, Label='DeathImpact', WeaponCategory='Death'))
    bp['Wreckage']['WreckageLayers'] = {'Land': True, 'Water': True, 'Seabed': True}
    bp['Defense']['AirThreatLevel'] = round(u['mass'] / 12) if 'ANTIAIR' in u['cats'] else 0
    bp['AI'] = {'GuardScanRadius': f.get('scan', 45), 'GuardReturnRadius': 75, **({'InitialAutoMode': True} if False else {})}


def flyer(i, air, high, crash, **k):
    u = dict(realm='AIR', shape=flies, turn=100, accel=5, speed=air['MaxAirspeed'], walk=1, feet=(), move='Wing_Loop')
    fly = dict(air=air, high=high, crash=crash)
    for q in ('carry', 'bones', 'drone', 'scan'):
        if q in k: fly[q] = k.pop(q)
    u.update(k, fly=fly)
    U[i] = u
    unit(i, u)


def creatures():
    flyer('CHA0101', glide(17, 1, away=20), 15, (10, 1), name='Flit', head='an eye with the wings of a moth.', desc='Watcher', tier=1, icon='icon_fighter1_intel', hp=40, mass=40, energy=540, time=200, vision=42, scale=.34, size=(1.1, .5, .8), radar=60,
          call='Flit_Call', death='Mote_Death', cats=['SCOUT', 'INTELLIGENCE', 'OVERLAYRADAR'], abilities=['Radar', 'Its eye goes on seeing where it falls'], weapons=[])
    flyer('CHA0302', glide(25, .9, away=30), 21, (120, 2), name='Seer', body='CHA0101', head='a Flit that lived long enough. It sees what hides.', desc='Great Watcher', tier=3, icon='icon_fighter3_intel', hp=900, mass=190, energy=7200, time=900, vision=64, scale=.70, size=(2.3, 1.0, 1.6), radar=100,
          call='Flit_Call', death='Mote_Death', cats=['SCOUT', 'INTELLIGENCE', 'OVERLAYRADAR', 'OVERLAYOMNI'], abilities=['Radar', 'Omni sensor', 'Its eye goes on seeing where it falls'], weapons=[])
    flyer('CHA0102', hover(14.5, 1.7, .55), 14, (20, 1), name='Spitfly', head='a hornet that does not know how to turn back: it stays behind its prey and spits.', desc='Pursuer', tier=1, icon='icon_fighter1_antiair', hp=230, mass=40, energy=1500, time=360, vision=28, scale=.42, size=(1.0, .6, 1.1),
          call='Spitfly_Call', death='Vaulter_Death', cats=['ANTIAIR', 'OVERLAYANTIAIR'], abilities=['Chases aircraft without letting go', 'Flies in threes'],
          weapons=[lob('Spit', 'CHSpittle', 17, 0, 19, 2, ['Muzzle'], 34, 0, 'Spitfly_Spit', name='Spit', NPClip='spit', NPClipTime=.3, NPHoming=240, NPSpread=.2, CannotAttackGround=True, prio=PLANES, cat='Anti Air', caps=UPON)])
    flyer('CHA0103', glide(11, 1.4), 13, (80, 1), name='Smearwing', head='what it lets fall goes on burning behind it.', desc='Acid Bomber', tier=1, icon='icon_bomber1_directfire', hp=260, mass=90, energy=1900, time=480, vision=32, scale=.42, size=(1.9, .5, 1.6),
          call='Smear_Call', death='Droner_Death', cats=['BOMBER', 'DIRECTFIRE'], abilities=['Leaves a trail of acid'],
          weapons=[bomb('Smear', 'CHSmear', 40, 1.7, 5, 'Slagtail_Spit', 'Acid', row=1.9, NPShots=6, NPGap=.1, NPSpread=.35)])
    flyer('CHA0105', hover(13, 1.3), 11, (20, 1), name='Cinderfly', head='a tick with wings. Four of them, and none comes back.', desc='Living Shot', tier=1, icon='icon_fighter1_bomb', hp=60, mass=28, energy=420, time=150, vision=18, scale=.36, size=(.9, .5, .7),
          call='Tick_Call', death='Tick_Burst', cats=['BOMB', 'DIRECTFIRE', 'KAMIKAZE'], abilities=['Throws itself at ground units', 'Flies in fours'], scan=30,
          weapons=[dive('CHFlyCinder', 160, 2, 'Kamikaze_Dive', 'Burst', rng=20)])
    carry = lambda a, b, c: dict(Class1Capacity=a, Class2AttachSize=2, Class3AttachSize=4, SlotsLarge=c, SlotsMedium=b, SlotsSmall=a)
    bearer = {**hover(10.5, 1.6), 'BankForward': True, 'CirclingDirChange': False, 'KLift': 5, 'KLiftDamping': 5, 'KMove': 2, 'KTurn': 2, 'KTurnDamping': 2, 'StartTurnDistance': 10, 'TransportHoverHeight': 4}
    flyer('CHA0107', bearer, 9, (80, 1), name='Podbearer', head='it carries others in pods. If it falls, they do not.', desc='Living Transport', tier=1, icon='icon_gunship1_transport', hp=600, mass=120, energy=4400, time=760, vision=30, scale=.62, size=(1.9, 1.3, 2.3),
          call='Bearer_Call', death='Droner_Death', cats=['TRANSPORTATION', 'OVERLAYMISC'], abilities=['Carries units', 'What it carries survives if it falls'], carry=carry(6, 2, 1), bones=True, weapons=[])
    flyer('CHA0208', {**bearer, 'MaxAirspeed': 11.5}, 10, (200, 2), name='Great Podbearer', body='CHA0107', head='the Podbearer, grown up.', desc='Living Transport', tier=2, icon='icon_gunship2_transport', hp=1900, mass=330, energy=12000, time=2400, vision=32, scale=.98, size=(3.0, 2.0, 3.6),
          call='Bearer_Call', death='Droner_Death', cats=['TRANSPORTATION', 'OVERLAYMISC'], abilities=['Carries units', 'What it carries survives if it falls'], carry=dict(Class1Capacity=14, Class2AttachSize=2, Class3AttachSize=4, SlotsLarge=3, SlotsMedium=6, SlotsSmall=14), bones=True, weapons=[])
    flyer('CHA0202', glide(19, 1.9, away=14, slow=10, fight=2.1), 17, (120, 1), name='Razorwing', head='thin, very fast, and with a beak for the ones on the ground.', desc='Fast Hunter', tier=2, icon='icon_fighter2_directfire', hp=800, mass=330, energy=7600, time=2000, vision=34, scale=.46, size=(1.8, .5, 1.9),
          call='Razor_Call', death='Lurcher_Death', cats=['ANTIAIR', 'DIRECTFIRE', 'OVERLAYANTIAIR'], abilities=['The fastest of the hive', 'Comes down to bite what is on the ground'],
          weapons=[lob('Quills', 'CHQuill', 30, 0, 27, 1, ['Muzzle'], 48, 0, 'Lurcher_Quill', name='Quills', NPShots=4, NPGap=.1, NPHoming=260, NPSpread=.3, CannotAttackGround=True, prio=PLANES, cat='Anti Air', caps=UPON),
                   dict(Label='Rake', DisplayName='Rake', Damage=280, DamageRadius=0, MaxRadius=42, RateOfFire=.4, FiringTolerance=40, Turreted=False, prio=SOFT, cat='Direct Fire', caps=DOWN, Audio={'Fire': cue('Lurcher_Bite', 'Weapon_LodCutoff')})])
    flyer('CHA0203', hover(10.5, 1.0, .5), 9, (100, 1), name='Drencher', head='a bag of acid with wings. It stops over somebody, and empties itself.', desc='Acid Gunship', tier=2, icon='icon_gunship2_directfire', hp=800, mass=200, energy=4600, time=1400, vision=30, scale=.52, size=(1.7, 1.1, 1.7),
          call='Drench_Call', death='Droner_Death', cats=['GROUNDATTACK', 'DIRECTFIRE'], abilities=['Drenches in acid what is under it', 'Its acid stays and infects'],
          weapons=[lob('Pour', 'CHDrench', 44, 1.6, 11, 1.25, ['Muzzle'], 12, 14, 'Drench_Pour', name='Acid', NPClip='pour', NPClipTime=.6, NPSpread=.8, NPMuzzle='acid_flash', NPMuzzleScale=.35, prio=SOFT, cat='Direct Fire', caps=DOWN)])
    flyer('CHA0204', glide(14, 1, engage=70, away=42, slow=12.5, fight=.6), 12, (140, 1), name='Gannet', head='it carries two eels, and knows where to let them go.', desc='Torpedo Bomber', tier=2, icon='icon_bomber2_antinavy', hp=850, mass=250, energy=7400, time=1500, vision=32, scale=.47, size=(1.8, .7, 1.9),
          call='Gannet_Call', death='Droner_Death', cats=['ANTINAVY', 'BOMBER', 'OVERLAYANTINAVY'], abilities=['Live torpedoes'],
          weapons=[bomb('Eels', 'CHEel', 150, 0, 10, 'Eel_Launch', 'Eels', row=1.4, rng=42, caps=WET, prio=NAVY, cat='Anti Navy', NPShots=5, NPGap=.12, NPSpread=.5, TargetRestrictDisallow='UNTARGETABLE, HOVER')])
    flyer('CHA0205', glide(12, 1.3), 14, (120, 1), name='Broodrain', head='its young are born falling, and hungry.', desc='Larva Bomber', tier=2, icon='icon_bomber2_directfire', hp=1000, mass=340, energy=8600, time=1900, vision=32, scale=.46, size=(2.1, .6, 1.5),
          call='Smear_Call', death='Droner_Death', cats=['BOMBER', 'DIRECTFIRE'], abilities=['Rains larvae', 'They hold on and bite'],
          weapons=[bomb('Larvae', 'CHLarva', 40, 1, 6, 'Vaulter_Leap', 'Larvae', row=1.1, NPShots=8, NPGap=.06, NPSpread=2.2)])
    flyer('CHA0206', hover(13, .9), 11, (30, 2), name='Martyr', head='one use. It is worth it.', desc='Living Missile', tier=2, icon='icon_fighter2_bomb', hp=150, mass=270, energy=7800, time=1500, vision=14, scale=.48, size=(1.3, .9, 1.2),
          call='Tick_Call', death='Tick_Burst', cats=['BOMB', 'DIRECTFIRE', 'KAMIKAZE'], abilities=['Throws itself at ground units', 'Leaves a pool of acid'], scan=30,
          weapons=[dive('CHFlyMartyr', 1300, 3.5, 'Kamikaze_Dive', 'Burst', rng=25)])
    flyer('CHA0207', hover(14.5, 1.3), 15, (30, 2), name='Puffer', head='it swells, and there is no room for the others.', desc='Living Flak', tier=2, icon='icon_fighter2_antiair', hp=300, mass=150, energy=3300, time=800, vision=24, scale=.50, size=(1.2, 1.0, 1.1),
          call='Puffer_Call', death='Veilcap_Death', cats=['ANTIAIR', 'BOMB', 'KAMIKAZE', 'OVERLAYANTIAIR'], abilities=['Bursts among aircraft', 'Its dust is contagious'], scan=30,
          weapons=[dive('CHFlyPuffer', 320, 4, 'Kamikaze_Dive', 'Burst', rng=24, caps=UPON, prio=PLANES, cat='Anti Air', CannotAttackGround=True)])
    flyer('CHA0303', hover(8.5, .8, .8), 12, (250, 2), name='Urchin', head='not a fighter: a turret that floats. It has no front.', desc='Floating Defence', tier=3, icon='icon_gunship3_antiair', hp=6400, mass=1200, energy=52000, time=5600, vision=34, scale=.70, size=(2.2, 2.4, 2.2),
          call='Urchin_Call', death='Kiln_Death', cats=['ANTIAIR', 'GROUNDATTACK', 'OVERLAYANTIAIR'], abilities=['Shoots spines in every direction', 'Slow and hard'], scan=60,
          weapons=[lob('Spines', 'CHSpine', 52, 0, 60, 1, ['Muzzle1'], 52, 0, 'Barb_Shot', name='Spines', NPShots=3, NPGap=.13, NPHoming=300, NPSpread=.3, CannotAttackGround=True, prio=PLANES, cat='Anti Air', caps=UPON),
                   lob('Drip', 'CHSpine', 26, 0, 25, 1, ['Muzzle1'], 34, 0, 'Barb_Shot', name='Spines at the ground', NPShots=3, NPGap=.15, NPSpread=.6, prio=SOFT, cat='Direct Fire', caps=DOWN)])
    flyer('CHA0304', glide(15.5, 1.1, engage=60, away=48, slow=14), 18, (400, 2), name='Harrow', head='where it has been, the dead get up.', desc='Plague Bomber', tier=3, icon='icon_bomber3_directfire', hp=4000, mass=1900, energy=150000, time=11500, vision=34, scale=.52, size=(3.6, 1.1, 3.0), radar=52,
          call='Harrow_Call', death='Basilisk_Death', cats=['BOMBER', 'DIRECTFIRE', 'OVERLAYRADAR'], abilities=['One great bomb', 'What it kills comes back on your side'],
          weapons=[bomb('Bomb', 'CHHarrow', 2500, 6, 9, 'Spore_Launch', 'Plague', rng=80, NPShots=1, prio=['STRUCTURE TECH3', 'EXPERIMENTAL', 'STRUCTURE TECH2', 'MOBILE TECH3', 'ALLUNITS'])])
    flyer('CHA0305', hover(9.5, 1.0, .5), 10, (300, 2), name='Snatcher', head='it chooses one, takes it up, and lets it go over the others.', desc='Heavy Gunship', tier=3, icon='icon_gunship3_directfire', hp=6500, mass=1500, energy=60000, time=6200, vision=32, scale=.56, size=(2.8, 1.5, 2.6),
          call='Snatcher_Call', death='Basilisk_Death', cats=['GROUNDATTACK', 'DIRECTFIRE'], extra={'Snatch': 'Vaulter_Leap', 'Impact': 'Ramback_Gore'}, abilities=['Lifts units and drops them on others', 'Two acid mouths'],
          weapons=[lob('Spit', 'CHBile', 160, 1.2, 22, 1.6, ['Muzzle_L', 'Muzzle_R'], 30, 4, 'Basilisk_Spit', name='Acid', NPSpread=.5, NPMuzzle='acid_flash', NPMuzzleScale=.4, prio=SOFT, cat='Direct Fire', caps=DOWN)])
    flyer('CHA0306', hover(12.5, .8), 13, (300, 3), name='Womb', head='it comes down on purpose, and what is inside survives.', desc='Living Drop', tier=3, icon='icon_fighter3_bomb', hp=1800, mass=900, energy=17000, time=4200, vision=20, scale=.58, size=(2.2, 1.4, 2.2),
          call='Bearer_Call', death='Broodmother_Death', cats=['BOMB', 'DIRECTFIRE', 'KAMIKAZE'], abilities=['Throws itself at the enemy', 'Creatures come out of what is left'], scan=36,
          weapons=[dive('CHFlyWomb', 1600, 4, 'Kamikaze_Dive', 'Crash', rng=28)])
    flyer('CHA0401', hover(4.6, .8, 1.2, 9), 12, (4000, 8), name='Vespiary', head='a nest that got up and left. It breeds its own army, and sends it.', desc='Experimental Nest', tier=4, icon='icon_experimental_generic', hp=48000, mass=26000, energy=620000, time=42000, root=16, regen=50, vision=50, scale=1.15,
          builders=['BUILTBYTIER3ENGINEER', 'BUILTBYTIER3COMMANDER', 'NEEDMOBILEBUILD', 'DRAGBUILD', 'LOWSELECTPRIO', 'SNIPEMODE'], size=(5.5, 6.5, 5.5), call='Vespiary_Call', death='Broodmother_Death', move='Nest_Loop', cats=['GROUNDATTACK', 'DIRECTFIRE', 'ANTIAIR', 'OVERLAYANTIAIR'], scan=70,
          abilities=['Breeds wasps by itself', 'They attack ground and air', 'If it falls, they go mad'],
          weapons=[lob('Spit', 'CHBile', 130, 1.4, 30, 1.0, ['Muzzle1', 'Muzzle2', 'Muzzle3', 'Muzzle4'], 32, 4, 'Basilisk_Spit', name='Acid', NPShots=4, NPGap=.12, NPSpread=.8, NPMuzzle='acid_flash', NPMuzzleScale=.7, prio=SOFT, cat='Direct Fire', caps=BOTH)])
    flyer('CHA9001', hover(15, 1.8, .5), 11, (10, 1), name='Vespid', head='a wasp of the Vespiary.', desc='Wasp', tier=1, icon='icon_fighter1_directfire', hp=420, mass=10, energy=100, time=50, vision=16, scale=.46, size=(.8, .4, .7), drone=True,
          call='Spitfly_Call', death='Vaulter_Death', cats=['UNSELECTABLE', 'NPDRONE'], abilities=['Goes where the nest says'],
          weapons=[lob('Sting', 'CHSpine', 42, 0, 14, 1, ['Muzzle'], 40, 0, 'Thorn_Hit', name='Sting', NPSpread=.25, NPHoming=260, prio=['ALLUNITS'], cat='Direct Fire', caps=BOTH),
                   dive('CHFlyVespid', 260, 1.8, 'Kamikaze_Dive', 'Wrath', rng=16, caps=BOTH, prio=['ALLUNITS'], NPSays=0)])


AIR_LITTERS = {'CHR0101': ('CHA0101', 2, 15, ['SCOUT', 'INTELLIGENCE']), 'CHR0102': ('CHA0102', 3, 20, ['ANTIAIR']), 'CHR0103': ('CHA0103', 1, 30, ['BOMBER']), 'CHR0105': ('CHA0105', 4, 35, ['BOMB']), 'CHR0107': ('CHA0107', 1, 50, ['TRANSPORTATION']),
               'CHR0202': ('CHA0202', 1, 20, ['ANTIAIR', 'DIRECTFIRE']), 'CHR0203': ('CHA0203', 1, 25, ['GROUNDATTACK']), 'CHR0204': ('CHA0204', 1, 32, ['ANTINAVY', 'BOMBER']), 'CHR0205': ('CHA0205', 1, 30, ['BOMBER']), 'CHR0206': ('CHA0206', 1, 35, ['BOMB']),
               'CHR0207': ('CHA0207', 1, 22, ['ANTIAIR', 'BOMB']), 'CHR0208': ('CHA0208', 1, 50, ['TRANSPORTATION']),
               'CHR0302': ('CHA0302', 1, 15, ['SCOUT', 'INTELLIGENCE']), 'CHR0303': ('CHA0303', 1, 20, ['ANTIAIR']), 'CHR0304': ('CHA0304', 1, 30, ['BOMBER']), 'CHR0305': ('CHA0305', 1, 25, ['GROUNDATTACK']), 'CHR0306': ('CHA0306', 1, 35, ['BOMB'])}


def pit(i, name, what, realm, hp, mass, energy, time, scale, size, regen, tier, rate, store, by, up, base, head, sort, **k):
    """A pit of another kind: a tower for what flies, a reef for what swims."""
    building(i, name, f'{what} Factory', f'icon_factory{tier}_{"air" if realm == "AIR" else "naval"}', hp, mass, energy, time, scale, size=size, regen=regen, sort=sort, bar=4.5, tier=tier, up=up, clip='idle', voice='Pit_Call', head=head,
             cats=['CONSTRUCTION', 'FACTORY', realm, 'RALLYPOINT', 'SHOWQUEUE', 'SIZE16', 'SORTCONSTRUCTION'], by=by,
             eco={'BuildRate': rate, 'BuildableCategory': [f'BUILTBYTIER{tier}FACTORY CHTHON MOBILE {realm}', f'BUILTBYTIER{tier}FACTORY CHTHON MOBILE CONSTRUCTION'] + ([f'BUILTBYTIER{tier}FACTORY CHTHON STRUCTURE {realm}'] if tier < 3 else []), 'StorageMass': store, 'StorageEnergy': 0, 'InitialRallyX': 0, 'InitialRallyZ': 8 if realm == 'AIR' else 14},
             caps=['Guard', 'Move', 'Patrol', 'Pause', 'RetaliateToggle', 'Stop'], general={'ConstructionBar': True, 'BuildBones': {'BuildEffectBones': ['Nest']}, **({'UpgradesFromBase': base} if tier > 1 else {}), **k.pop('general', {})}, extra={'BuildAttachBone': 'Nest', 'NPQuiet': True},
             abilities=['Breeds in litters'], audio={'Birth': cue('Pit_Birth')}, near=220, far=440, **k)


def buildings():
    spire = lambda *a, **k: pit(*a, skirt=8, foot=5, physics={'MaxGroundVariation': 1.1, 'RollOffPoints': RING}, mycelium=10, sort=12, base='chb0102', what='Air', realm='AIR', **k)
    kw = lambda i, name, hp, mass, energy, time, scale, size, regen, tier, rate, store, by, up, head: spire(i, name, hp=hp, mass=mass, energy=energy, time=time, scale=scale, size=size, regen=regen, tier=tier, rate=rate, store=store, by=by, up=up, head=head)
    kw('CHB0102', 'Brood Spire', 2200, 210, 2400, 300, .86, (3.6, 3.2, 3.6), 8, 1, 20, 80, PLANTED + QUEEN, (None, 'chb0202'), 'a hollow tower. What it breeds leaves by the top.')
    kw('CHB0202', 'High Brood Spire', 5400, 920, 17000, 2200, .86, (3.9, 4.2, 3.9), 16, 2, 40, 160, ['BUILTBYTIER1FACTORY'], ('chb0102', 'chb0302'), 'the tower, taller, with others beside it.')
    kw('CHB0302', 'Great Brood Spire', 10000, 4000, 92000, 11500, .80, (4.2, 6, 4.2), 28, 3, 120, 320, ['BUILTBYTIER2FACTORY'], ('chb0202', None), 'the tower, with bags of gas that call from very far.')
    building('CHB5202', 'Roost', 'Resting Place', 'icon_structure1_air', 700, 175, 1900, 320, .82, skirt=6, foot=3, size=(2.6, 2.6, 2.6), sort=190, regen=4, mycelium=7, voice='Bearer_Call', bar=1.6,
             head='what flies comes here to mend.', cats=['OVERLAYMISC', 'SIZE12', 'SORTSTRATEGIC'], by=PLANTED + LATER, abilities=['Heals what flies near it'], audio={'Mend': cue('Shepherd_Mend')}, near=180, far=360)


def shells():
    proj('CHSpittle', 'Spittle', {'trail': ['acid_ball'], 'impact': ['acid_drops', 'acid_flash'], 'scale': .32}, 'Acid_Hit', PHYS={'Lifetime': 2, 'DestroyOnWater': False})
    proj('CHSpine', 'Spine', {'trail': [], 'tail': 'quill', 'impact': ['gore_drops'], 'scale': .5}, 'Thorn_Hit', MESH=('CHX0001', .13), PHYS={'Lifetime': 4})
    proj('CHSmear', 'Acid', {'trail': ['acid_ball', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash'], 'scale': .7}, 'Acid_Hit', NPGround={'kind': 'mire', 'radius': 1.7, 'seconds': 5, 'damage': 12})
    proj('CHDrench', 'Acid', {'trail': ['acid_ball', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash'], 'scale': .8}, 'Acid_Hit', NPGround={'kind': 'acid', 'radius': 1.9, 'seconds': 4, 'damage': 12, 'chance': .6}, NPInfect=5, NPReach=1.6)
    proj('CHLarva', 'Larva', {'trail': [], 'impact': ['gore_drops', 'spit_dust'], 'scale': .5}, None, BASE='sky.lua', MESH=('CHX0010', .34))
    proj('CHHarrow', 'Plague', {'trail': ['acid_ball', 'spores', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash', 'hatch', 'acid_ring', 'slag_flash', 'quake', 'gore'], 'scale': 2.6}, 'Siege_Hit', NPGround={'kind': 'fungus', 'radius': 5, 'seconds': 14, 'damage': 40}, NPInfect=16, NPReach=7, NPShake=[40, 1.8, .5], MESH=('CHX0004', .40))
    air = {'InitialSpeed': 13, 'MaxSpeed': 30, 'Acceleration': 13, 'TrackTarget': True, 'TurnRate': 160, 'UseGravity': False, 'Lifetime': 9, 'DestroyOnWater': False}
    proj('CHFlyCinder', 'Cinderfly', {'trail': ['slag_trail'], 'impact': ['slag_drops', 'slag_flash', 'slag_splash', 'gore'], 'scale': .8}, 'Tick_Burst', BASE='sky.lua', CATS=['DIRECTFIRE', 'NOSPLASHDAMAGE'], MESH=('CHA0105', .36), PHYS=air)
    proj('CHFlyMartyr', 'Martyr', {'trail': ['acid_trail'], 'impact': ['acid_drops', 'acid_splash', 'acid_flash', 'acid_ring', 'gore', 'quake'], 'scale': 1.9}, 'Bladder_Hit', NPGround={'kind': 'mire', 'radius': 3.6, 'seconds': 10, 'damage': 50}, NPShake=[26, 1, .4], BASE='sky.lua', CATS=['DIRECTFIRE', 'NOSPLASHDAMAGE'], MESH=('CHA0206', .48), PHYS=air)
    proj('CHFlyPuffer', 'Puffer', {'trail': ['dustball'], 'impact': ['choke_burst', 'gore', 'hatch'], 'scale': 1.4}, 'Tick_Burst', BASE='sky.lua', CATS=['ANTIAIR', 'NOSPLASHDAMAGE'], MESH=('CHA0207', .50), PHYS={**air, 'MaxSpeed': 34, 'TurnRate': 240})
    proj('CHFlyWomb', 'Womb', {'trail': ['slag_trail', 'spores'], 'impact': ['slag_flash', 'slag_splash', 'gore', 'gore_drops', 'hatch', 'rock', 'quake'], 'scale': 2.4}, 'Hurl_Hit', NPShake=[36, 1.6, .5], BASE='sky.lua', CATS=['DIRECTFIRE', 'NOSPLASHDAMAGE'], MESH=('CHA0306', .58), PHYS={**air, 'MaxSpeed': 24})
    proj('CHFlyVespid', 'Vespid', {'trail': ['gnats_few'], 'impact': ['slag_flash', 'gore', 'gore_drops'], 'scale': .7}, 'Hornet_Hit', BASE='sky.lua', CATS=['DIRECTFIRE', 'NOSPLASHDAMAGE'], MESH=('CHA9001', .46), PHYS=air)
    os.makedirs(f'{M}/units/CHX0010', exist_ok=True)
    open(f'{M}/units/CHX0010/CHX0010_mesh.bp', 'w').write('MeshBlueprint ' + lua({'IconFadeInZoom': 130, 'LODs': lods('CHX0010', 90, 180, 'CHX0010'), 'UniformScale': .3}, 0) + '\n')


def eggs(table):
    litters(table)
    for i in table:         # each kind of egg has the script of the first
        open(f'{M}/units/{i}/{i}_script.lua', 'w').write(open(f'{M}/units/CHQ0101/CHQ0101_script.lua').read().replace('CHQ0101', i))


if __name__ == '__main__':
    creatures(); buildings(); shells(); eggs(AIR_LITTERS)
    print('sky ready')
