"""Blueprints of v3: the princess, and every building that the other factions have and the Chthon did not.
Runs after chthon_units.py and chthon_faction.py, with the same helpers."""
import os
from chthon_units import M, P, U, cue, lua, melee, lob, proj, LAND, SOFT, HARD, FAR, PLANES, MISSILE
from chthon_faction import AIR, PLANTED, QUEEN, LATER, PLANTED2, PLANTED3, ECO, RING, aim, building, lods, wreck, write, up, SLOTS, thorns

STOP = ['Attack', 'RetaliateToggle', 'Stop']
FIRST = ['MOBILE EXPERIMENTAL', 'MOBILE TECH3', 'MOBILE TECH2', '(STRUCTURE * DEFENSE - ANTIMISSILE)', 'MOBILE TECH1', 'ALLUNITS']
FIELD = {'AlwaysAlignToTerrain': True, 'FlattenSkirt': False}


def gun(w, prio, cat='Direct Fire', caps=LAND, rng='UWRC_DirectFire', **k):
    w = {**w, **k}
    if w.get('min') is not None: w['MinRadius'] = w['min']
    w.pop('min', None)
    return aim(w, prio, cat, caps, rng)


def silo(label, projectile, most, rng, mn, rof, sound, name, **k):
    """A weapon that shoots what it has stored."""
    w = dict(Label=label, DisplayName=name, Damage=0, DamageRadius=0, MaxRadius=rng, MinRadius=mn, RateOfFire=rof, FiringTolerance=180, Turreted=False, CountedProjectile=True, ForceSingleFire=True, InitialProjectileStorage=0, MaxProjectileStorage=most,
             ProjectileId=f'{P}/projectiles/{projectile}/{projectile}_proj.bp', MuzzleVelocity=10, CollideFriendly=False, DamageFriendly=False, DamageType='Normal', FireTargetLayerCapsTable=LAND, BallisticArc='RULEUBA_None',
             RangeCategory='UWRC_IndirectFire', TargetRestrictDisallow='UNTARGETABLE', TargetPriorities=['ALLUNITS'], WeaponCategory='Missile', AboveWaterTargetsOnly=True, ManualFire=True,
             Audio={'Fire': cue(sound, 'Weapon_LodCutoff')})
    w.update(k)
    return dict(sorted((a, b) for a, b in w.items() if b is not None))


def pd():
    turret = dict(Turreted=True, TurretBoneYaw='Yaw', TurretBonePitch='Pitch', TurretBoneMuzzle='Muzzle', TurretDualManipulators=False, TurretPitch=10, TurretPitchRange=50, TurretPitchSpeed=70, TurretYaw=0, TurretYawRange=180, TurretYawSpeed=120, FiringTolerance=6)
    w = lob('Nails', 'CHNail', 285, .9, 50, .5, ['Muzzle'], 62, 0, 'Spine_Heavy', name='Nail', NPSpread=.1, NPMuzzle='spit_dust', NPMuzzleScale=1.0, **turret)
    building('CHB2301', 'Nailer', 'Point Defense', 'icon_structure2_directfire', 2350, 540, 3780, 675, .62, size=(1.1, 1.7, 1.1), sort=112, tier=2, mycelium=5, regen=4, threat=45, voice='Spine_Call', bar=1.2,
             head='what it hits stays where it is.', cats=['DEFENSE', 'DIRECTFIRE', 'OVERLAYDIRECTFIRE', 'SIZE4', 'SORTDEFENSE', 'SNIPEMODE'], by=PLANTED2, caps=STOP, abilities=['Long range', 'Nails what it hits to the ground'],
             physics=FIELD, intel={'VisionRadius': 30}, weapons=[gun(w, FIRST)])
    horns = lob('Horns', 'CHBile', 165, 1.4, 44, .8, ['Muzzle1', 'Muzzle2', 'Muzzle3'], 30, 9, 'Basilisk_Spit', name='Bile', NPShots=3, NPGap=.18, NPSpread=.7, NPMuzzle='acid_flash', NPMuzzleScale=.5)
    tongues = dict(Label='Tongues', DisplayName='Tongues', Damage=1, NPSays=175, DamageRadius=0, MaxRadius=30, RateOfFire=2, FiringTolerance=180, Turreted=False)
    building('CHB2306', 'Gullet', 'Heavy Point Defense', 'icon_structure3_directfire', 8200, 2000, 17600, 2000, .70, skirt=3, foot=2, size=(2.3, 2.0, 2.3), sort=114, tier=3, mycelium=7, regen=15, threat=160, voice='Pit_Call', bar=2,
             head='a throat. Its tongues bring in whatever comes near, and it does not come out.', cats=['DEFENSE', 'DIRECTFIRE', 'OVERLAYDIRECTFIRE', 'SIZE8', 'SORTDEFENSE', 'SNIPEMODE'], by=PLANTED3, caps=STOP, clip='idle',
             abilities=['Four tongues that swallow units', 'Spits at what it does not reach'], intel={'VisionRadius': 34}, weapons=[gun(horns, FIRST), gun(tongues, FIRST, 'Direct Fire')],
             audio={'Lash': cue('Swatter_Lash'), 'Chew': cue('Gullet_Chew')}, near=200, far=400)


def far():
    b = lob('Bladder', 'CHMire', 520, 3, 115, 1 / 16, ['Muzzle'], 20, 12, 'Bladder_Shot', name='Acid', NPClip=None, NPSpread=1.6, NPMuzzle='acid_flash', NPMuzzleScale=2)
    building('CHB2303', 'Acid Bladder', 'Artillery Installation', 'icon_structure2_artillery', 2600, 2000, 14300, 1600, .66, size=(1.7, 2.2, 1.7), sort=130, tier=2, mycelium=6, regen=4, threat=40, voice='Drink', bar=1.4, clip='idle',
             head='its acid stays where it falls, and each shell makes the pool bigger.', cats=['ARTILLERY', 'INDIRECTFIRE', 'OVERLAYINDIRECTFIRE', 'SHOWATTACKRETICLE', 'SIZE4', 'SORTSTRATEGIC', 'SNIPEMODE'], by=PLANTED2, caps=STOP,
             abilities=['Leaves acid that keeps burning', 'Pools that grow'], intel={'VisionRadius': 28}, weapons=[gun(b, FAR, 'Artillery', LAND, 'UWRC_IndirectFire', min=50)])
    w = silo('Worm', 'CHWorm', 5, 256, 25, 10 / 30, 'Worm_Dive', 'Tunnelling worm', Damage=6000, DamageRadius=3)
    building('CHB2108', 'Wormhole', 'Tactical Missile Launcher', 'icon_structure2_missile', 950, 800, 4000, 800, .58, size=(1.6, .8, 1.6), sort=132, tier=2, mycelium=5, regen=3, voice='Pit_Call', bar=1.2, clip='idle', blow=(750, 2),
             head='its missile is a worm. It goes under the ground, and nobody can stop it until it comes out.', cats=['INDIRECTFIRE', 'OVERLAYINDIRECTFIRE', 'SHOWATTACKRETICLE', 'SILO', 'SIZE4', 'SORTSTRATEGIC', 'STRATEGIC', 'TACTICALMISSILEPLATFORM', 'VOLATILE'],
             by=PLANTED2, caps=['Pause', 'RetaliateToggle', 'SiloBuildTactical', 'Stop', 'Tactical'], eco={'BuildRate': 80}, abilities=['Goes under the ground', 'Slow, and it leaves a trail'], weapons=[w], audio={'Dive': cue('Worm_Dive'), 'Dig': cue('Worm_Dig')})
    s = lob('Horn', 'CHSowing', 260, 3.2, 825, .1, ['Muzzle'], 46, 9, 'Sower_Shot', name='Sowing', NPSpread=14, NPMuzzle='kiln', NPMuzzleScale=5)
    building('CHB2302', 'Sower', 'Heavy Artillery Installation', 'icon_structure3_artillery', 14000, 74000, 1400000, 120000, 1.05, skirt=8, foot=7, size=(5.2, 5.0, 5.2), sort=140, tier=3, mycelium=12, regen=20, voice='Broodmother_Call', bar=4, clip='idle',
             head='each shell opens in the air into a field of them.', cats=['ARTILLERY', 'CQUEMOV', 'INDIRECTFIRE', 'OVERLAYINDIRECTFIRE', 'SHOWATTACKRETICLE', 'SIZE16', 'SNIPEMODE', 'SORTSTRATEGIC', 'STRATEGIC'], by=PLANTED3, caps=STOP,
             abilities=['Every shell splits into many', 'Covers a very large area'], intel={'VisionRadius': 28}, weapons=[gun(s, ['STRUCTURE STRATEGIC', 'STRUCTURE SHIELD', 'STRUCTURE FACTORY', 'STRUCTURE', 'ALLUNITS'], 'Artillery', LAND, 'UWRC_IndirectFire', min=150)], near=320, far=640)
    n = silo('Spore', 'CHSpore', 5, 20000, 0, 1, 'Spore_Launch', 'Great Spore', Damage=0, DamageType='Nuke', NukeWeapon=True, MuzzleVelocity=0, NukeInnerRingDamage=16000, NukeInnerRingRadius=30, NukeInnerRingTicks=24, NukeInnerRingTotalTime=0,
             NukeOuterRingDamage=500, NukeOuterRingRadius=40, NukeOuterRingTicks=20, NukeOuterRingTotalTime=0)
    building('CHB2305', 'Great Spore', 'Strategic Missile Launcher', 'icon_structure3_missile', 4500, 16500, 412500, 25000, .95, skirt=6, foot=5, size=(4.6, 4.8, 4.6), sort=142, tier=3, mycelium=12, regen=10, voice='Broodmother_Call', bar=3, clip='idle', blow=(10000, 6),
             head='not a blast but a plague: what is left standing is infected, and the land is yours.', cats=['CQUEMOV', 'NUKE', 'SHOWATTACKRETICLE', 'SILO', 'SIZE12', 'SORTSTRATEGIC', 'STRATEGIC', 'VOLATILE'], by=PLANTED3,
             caps=['Nuke', 'Pause', 'RetaliateToggle', 'SiloBuildNuke', 'Stop'], eco={'BuildRate': 1500}, abilities=['Strategic missile', 'Leaves an infected land behind'], weapons=[n],
             audio={'Launch': cue('Spore_Launch'), 'NuclearLaunchDetected': "=Sound { Bank = 'XGG', Cue = 'Computer_Computer_MissileLaunch_01351' }"}, near=300, far=600)


def sky():
    c = lob('Puffs', 'CHPuff', 62, 4, 46, 1.25, ['Muzzle1', 'Muzzle2', 'Muzzle3', 'Muzzle4', 'Muzzle5'], 42, 0, 'Droner_Swarm', name='Dust', NPSpread=1.0, NPHoming=60, CannotAttackGround=True, NPMuzzle='hatch', NPMuzzleScale=.35)
    building('CHB2204', 'Choker', 'Anti-Air Flak Artillery', 'icon_structure2_antiair', 2450, 400, 4000, 540, .60, size=(1.4, 1.6, 1.4), sort=122, tier=2, mycelium=5, regen=4, air=40, voice='Veilcap_Call', bar=1.2, clip='idle',
             head='its dust sticks to the wings, and passes from one to the next.', cats=['ANTIAIR', 'CQUEMOV', 'DEFENSE', 'OVERLAYANTIAIR', 'SIZE4', 'SORTDEFENSE'], by=PLANTED2, caps=STOP, abilities=['Hits groups', 'Its dust is contagious'],
             physics=FIELD, intel={'VisionRadius': 26}, weapons=[gun(c, PLANES, 'Anti Air', AIR, 'UWRC_AntiAir')])
    l = lob('Leeches', 'CHLeech', 85, 0, 60, .5, [f'Muzzle{k}' for k in (1, 3, 5, 2, 4, 6)], 34, 0, 'Vaulter_Leap', name='Leeches', NPShots=3, NPGap=.15, NPSpread=.3, NPHoming=300, CannotAttackGround=True, NPMuzzle='hatch', NPMuzzleScale=.35)
    building('CHB2304', 'Leech Tree', 'Anti-Air SAM Launcher', 'icon_structure3_antiair', 5200, 800, 8000, 1400, .60, size=(1.5, 2.6, 1.5), sort=124, tier=3, mycelium=6, regen=10, air=90, voice='Spine_Call', bar=1.6, clip='idle',
             head='its leeches hold on to the plane, drink it, and pull it down.', cats=['ANTIAIR', 'CQUEMOV', 'DEFENSE', 'OVERLAYANTIAIR', 'SIZE4', 'SORTDEFENSE'], by=PLANTED3, caps=STOP, abilities=['Leeches that hold on', 'They slow down what they bite'],
             physics=FIELD, intel={'VisionRadius': 28}, weapons=[gun(l, PLANES, 'Anti Air', AIR, 'UWRC_AntiAir')])
    w = silo('Biter', 'CHBiter', 7, 90, 0, 10 / 17, 'Slinger_Throw', 'Biter', Damage=30000, FireTargetLayerCapsTable={'Land': 'Air', 'Seabed': 'Air'}, RangeCategory='UWRC_Countermeasure', TargetRestrictOnlyAllow='STRATEGIC MISSILE', TargetType='RULEWTT_Projectile',
             TargetPriorities=None, ManualFire=None, WeaponCategory='Defense', AboveWaterTargetsOnly=None, TargetCheckInterval=.2)
    building('CHB4302', 'Slinger', 'Strategic Missile Defense', 'the_chthon/icon_chthon_slinger', 4000, 7500, 105000, 5841, .80, skirt=3, foot=2, size=(2.2, 3.4, 2.2), sort=162, tier=3, mycelium=6, regen=8, voice='Vaulter_Call', bar=2, clip='idle',
             head='a sling. It throws a beast at the missile, and the beast eats it.', cats=['ANTIMISSILE', 'DEFENSE', 'OVERLAYDEFENSE', 'SILO', 'SIZE8', 'SORTDEFENSE'], by=PLANTED3, caps=['Pause', 'RetaliateToggle', 'SiloBuildTactical', 'Stop'], eco={'BuildRate': 1080},
             abilities=['Throws a beast at nuclear missiles', 'What it eats, you get'], general={'ExcludeFromVeterancy': True}, weapons=[w], audio={'Throw': cue('Slinger_Throw')}, near=220, far=440)


def economy():
    building('CHB1102', 'Gas Maw', 'Hydrocarbon Power Plant', 'icon_structure1_energy', 1900, 160, 800, 400, 1.15, skirt=6, foot=3, size=(3.4, 2.4, 3.4), sort=72, mycelium=14, regen=4, voice='Ember_Call', bar=2.4, clip='idle', blow=(1000, 6),
             head='a mouth over the vent. Its mycelium goes further than any.', cats=['ECONOMIC', 'ENERGYPRODUCTION', 'HYDROCARBON', 'SIZE12', 'SORTECONOMY', 'VOLATILE'], by=PLANTED + LATER, adjacency='HydrocarbonAdjacencyBuffs', eco={'ProductionPerSecondEnergy': 100},
             abilities=['Volatile', 'Spreads a lot of mycelium'], physics={'BuildRestriction': 'RULEUBR_OnHydrocarbonDeposit', 'FlattenSkirt': False, 'MaxGroundVariation': 512}, near=200, far=400)
    building('CHB1104', 'Rumen', 'Mass Fabricator', 'icon_structure2_mass', 450, 200, 4000, 500, .74, size=(1.3, 1.2, 1.3), sort=50, tier=2, mycelium=4, regen=3, voice='Drink', clip='idle',
             head='a stomach: fire comes in and mass comes out. Dead things too.', cats=ECO + ['MASSFABRICATION', 'MASSPRODUCTION', 'VOLATILE'], by=PLANTED2, adjacency='T1MassFabricatorAdjacencyBuffs', eco={'ProductionPerSecondMass': 1, 'MaintenanceConsumptionPerSecondEnergy': 100}, caps=['Pause'],
             general={'ToggleCaps': {'RULEUTC_ProductionToggle': True}}, abilities=['Turns energy into mass', 'Dissolves wrecks'], blow=(300, 2), audio={'Devour': cue('Borer_Devour')})
    building('CHB1303', 'Great Rumen', 'Mass Fabricator', 'icon_structure3_mass', 6500, 4000, 120000, 5000, .98, skirt=6, foot=5, size=(4.6, 2.4, 4.6), sort=52, tier=3, mycelium=9, regen=12, voice='Drink', bar=3, clip='idle',
             head='six stomachs.', cats=['ECONOMIC', 'MASSFABRICATION', 'MASSPRODUCTION', 'SIZE12', 'SORTECONOMY', 'VOLATILE'], by=PLANTED3, adjacency='T3MassFabricatorAdjacencyBuffs', eco={'ProductionPerSecondMass': 16, 'MaintenanceConsumptionPerSecondEnergy': 1500}, caps=['Pause'],
             general={'ToggleCaps': {'RULEUTC_ProductionToggle': True}}, abilities=['Turns energy into mass', 'Dissolves wrecks'], blow=(5000, 10), audio={'Devour': cue('Borer_Devour')}, near=240, far=460)
    building('CHB0104', 'Tender', 'Engineering Station', 'icon_structure2_engineer', 950, 400, 2300, 900, .64, size=(1.5, 1.5, 1.5), sort=20, tier=2, mycelium=6, regen=4, voice='Borer_Call', bar=1.2, clip='idle',
             head='arms that come out of the ground and help whatever is near.', cats=['CONSTRUCTION', 'CQUEMOV', 'ENGINEER', 'ENGINEERSTATION', 'OVERLAYMISC', 'PATROLHELPER', 'RECLAIM', 'REPAIR', 'SHOWQUEUE', 'SORTCONSTRUCTION', 'STATIONASSISTPOD'], by=PLANTED2,
             eco={'BuildRate': 22, 'MaxBuildDistance': 18}, caps=['Guard', 'Pause', 'Reclaim', 'Repair', 'RetaliateToggle', 'Stop'], general={'BuildBones': {'AimBone': 0, 'BuildEffectBones': ['Tip1', 'Tip2', 'Tip3']}}, abilities=['Helps what grows and what breeds', 'Mends the hive'],
             audio={'Construct': cue('Plant'), 'StartReclaim': cue('Borer_Devour')})


def senses():
    toggle = lambda k, bit, text: {'ToggleCaps': {f'RULEUTC_{k}Toggle': True}, 'OrderOverrides': {f'RULEUTC_{k}Toggle': {'bitmapId': bit, 'helpText': text}}}
    building('CHB3201', 'Great Listener', 'Radar System', 'icon_structure2_intel', 60, 180, 3600, 780, .58, size=(1, 3.0, 1), sort=182, tier=2, mycelium=5, up=('chb3101', 'chb3104'),
             head='it hears who shoots.', cats=['INTELLIGENCE', 'OVERLAYRADAR', 'RADAR', 'SHOWQUEUE', 'SIZE4', 'SORTINTEL'], by=PLANTED2, eco={'MaintenanceConsumptionPerSecondEnergy': 150, 'BuildRate': 20, 'BuildableCategory': ['chb3104']}, caps=['Pause'],
             general={'ConstructionBar': True, 'UpgradesFromBase': 'chb3101', **toggle('Intel', 'radar', 'toggle_radar')}, intel={'RadarRadius': 200, 'ReactivateTime': 5, 'ShowIntelOnSelect': True, 'VisionRadius': 24}, abilities=['Radar', 'Hears whoever shoots'])
    building('CHB3104', 'All-Seer', 'Omni Sensor Array', 'icon_structure3_intel', 120, 2400, 30000, 2400, .70, size=(1.6, 3.4, 1.6), sort=184, tier=3, mycelium=6, up=('chb3201', None), clip='idle', voice='Mote_Call',
             head='an eye that does not close.', cats=['INTELLIGENCE', 'OMNI', 'OVERLAYOMNI', 'OVERLAYRADAR', 'SIZE4', 'SORTINTEL'], by=PLANTED3, eco={'MaintenanceConsumptionPerSecondEnergy': 2000}, caps=['Pause'],
             general={'UpgradesFromBase': 'chb3101', **toggle('Intel', 'omni', 'toggle_omni')}, intel={'OmniRadius': 200, 'RadarRadius': 600, 'ReactivateTime': 6, 'ShowIntelOnSelect': True, 'VisionRadius': 30}, abilities=['Omni', 'Sees any place for a moment'], audio={'Open': cue('Mote_Call')})
    building('CHB4203', 'Mistcap', 'Stealth Field Generator', 'icon_structure2_counterintel', 320, 340, 4600, 560, .92, skirt=6, foot=3, size=(2.6, 3.0, 2.6), sort=170, tier=2, mycelium=8, voice='Veilcap_Call', bar=1.6, clip='idle',
             head='its mist hides the hive from radar, and blinds whoever walks into it.', cats=['COUNTERINTELLIGENCE', 'INTELLIGENCE', 'OVERLAYCOUNTERINTEL', 'SIZE12', 'SORTINTEL', 'STEALTHFIELD'], by=PLANTED2, eco={'MaintenanceConsumptionPerSecondEnergy': 110}, caps=['Pause'],
             general=toggle('Stealth', 'stealth-field', 'toggle_stealth_field'), intel={'RadarStealthFieldRadius': 28, 'SonarStealthFieldRadius': 28, 'ReactivateTime': 5, 'VisionRadius': 20}, abilities=['Hides from radar', 'Blinds the enemies in it'], near=180, far=340)
    building('CHB4301', 'Great Canopy', 'Heavy Living Shield', 'icon_structure3_shield', 3200, 3200, 52000, 5000, .98, skirt=6, foot=5, size=(3.0, 6.4, 3.0), sort=152, tier=3, mycelium=12, regen=12, voice='Veilcap_Call', bar=3, clip='idle', up=('chb4202', None),
             head='the Spore Canopy, grown into a grove.', cats=['DEFENSE', 'OVERLAYDEFENSE', 'SHIELD', 'SIZE12', 'SORTDEFENSE'], by=PLANTED3, abilities=['Its cloud takes the damage'], eco={'MaintenanceConsumptionPerSecondEnergy': 450}, general={'UpgradesFromBase': 'chb4202'},
             audio={'Puff': cue('Veilcap_Puff'), 'Wilt': cue('Veilcap_Death')}, near=260, far=520)


def royal():
    ring = [{'UnitSpin': a['UnitSpin'], 'X': round(a['X'] * 1.7, 2), 'Y': 0, 'Z': round(a['Z'] * 1.7, 2)} for a in RING]
    building('CHB0304', 'Royal Chamber', 'Princess Nursery', 'icon_structure3_transport', 10500, 3000, 30000, 4097, 1.08, skirt=10, foot=7, size=(7, 4, 7), sort=14, tier=3, mycelium=14, regen=30, voice='Regent_Call', bar=5, clip='idle',
             head='where the princesses are bred.', cats=['FACTORY', 'GATE', 'RALLYPOINT', 'SHOWQUEUE', 'SIZE20', 'SORTSTRATEGIC'], by=PLANTED3, eco={'BuildRate': 120, 'BuildableCategory': ['BUILTBYQUANTUMGATE CHTHON'], 'InitialRallyX': 0, 'InitialRallyZ': 9},
             caps=['Guard', 'Move', 'Patrol', 'Pause', 'RetaliateToggle', 'Stop'], general={'ConstructionBar': True, 'BuildBones': {'BuildEffectBones': ['Nest']}}, extra={'BuildAttachBone': 'Nest'}, physics={'MaxGroundVariation': 1.4, 'RollOffPoints': ring},
             abilities=['Breeds princesses'], audio={'Birth': cue('Regent_Cry')}, near=300, far=600)
    d = f'{P}/units/CHL0301/CHL0301'
    # three slots, three to choose from in each: she fights, breeds or feeds the hive
    ups = {'Carapace': up('Back', 'plates', 1100, 40000, 5000, NewHealth=9000, NewRegenRate=30, Name='Royal carapace'),
           'Wings': up('Back', 'wings', 1400, 60000, 6000, NewHealth=3000, Name='Wings'),
           'Roots': up('Back', 'roots', 1200, 46000, 5400, NPFaster=1.5, NPRadius=30, NPHeal=.8, Name='Deep roots'),
           'Venom': up('RCH', 'virulence', 1100, 48000, 5600, NPDamage=1.7, NPInfect=8, Name='Venom'),
           'Marrow': up('RCH', 'marrow', 1600, 62000, 6600, Name='Marrow'),
           'Leaping': up('RCH', 'tendons', 1200, 50000, 5800, Name='Steel tendons'),
           'Nursery': up('LCH', 'brood', 1300, 52000, 6200, NPEvery=18, NPMost=8, Name='Nursery'),
           'Nectar': up('LCH', 'jelly', 4500, 90000, 8400, ProductionPerSecondMass=10, ProductionPerSecondEnergy=1000, Name='Nectar'),
           'Stomach': up('LCH', 'stomach', 1200, 44000, 5200, NPBite=26, NPRadius=24, NPHeals=2, Name='Great stomach')}
    ups.update({f'{k}Remove': dict(BuildCostEnergy=1, BuildCostMass=1, BuildTime=.1, Icon=v['Icon'], Slot=v['Slot'], Name=f'Remove {v["Name"]}', Prerequisite=k, RemoveEnhancements=[k, f'{k}Remove']) for k, v in list(ups.items())})
    dead = dict(Damage=2000, DamageFriendly=True, DamageRadius=9, DamageType='DeathExplosion', DisplayName='Death Weapon', DummyWeapon=True, Label='DeathWeapon', WeaponCategory='Death')
    write('CHL0301', 'The Princess: a small queen. Where she takes root, there is a hive.', {
        'Description': 'Royal Heir', 'AI': {'GuardRadius': 10, 'GuardScanRadius': 30},
        'Audio': {'UISelection': cue('Regent_Call'), 'Killed': cue('Regent_Death'), 'Born': cue('Hatch'), 'Cry': cue('Regent_Cry'), 'Construct': cue('Plant'), 'StartReclaim': cue('Borer_Devour'), 'AmbientMove': cue('Heavy_Loop'), 'EnhanceStart': cue('Cocoon'), 'EnhanceEnd': cue('Regent_Cry'),
                  'Birth': cue('Pit_Birth'), 'Root': cue('Rooted'), 'Leap': cue('Vaulter_Leap'), 'Impact': cue('Ramback_Gore')},
        'AverageDensity': 1000, 'Categories': sorted(['AMPHIBIOUS', 'CAPTURE', 'CHTHON', 'CONSTRUCTION', 'DIRECTFIRE', 'ENGINEER', 'LAND', 'MOBILE', 'OVERLAYDIRECTFIRE', 'OVERLAYOMNI', 'PATROLHELPER', 'RECLAIM', 'REPAIR', 'SELECTABLE', 'SHOWQUEUE', 'SNIPEMODE', 'SUBCOMMANDER', 'TECH3', 'VISIBLETORECON', 'ENERGYPRODUCTION', 'MASSPRODUCTION']),
        'Defense': {'ArmorType': 'Normal', 'Health': 17000, 'MaxHealth': 17000, 'RegenRate': 25, 'SurfaceThreatLevel': 60},
        'Display': {'Abilities': ['Engineering Suite T3', 'Takes root', 'Omni Sensor', 'Amphibious'], 'AnimationWalk': f'{d}_awalk.sca', 'AnimationWalkRate': 1.2, 'AnimationDeath': [{'Animation': f'{d}_adeath.sca', 'AnimationRateMax': 1, 'AnimationRateMin': .9, 'Weight': 100}],
                    'Mesh': {'IconFadeInZoom': 130, 'LODs': lods('CHL0301', 150, 300)}, 'MovementEffects': {'Land': {'Effects': [{'Bones': ['Front_L_Claw', 'Front_R_Claw', 'Rear_L_Claw', 'Rear_R_Claw'], 'Type': 'GroundKickup01'}]}}, 'UniformScale': .40},
        'Economy': {'BuildCostEnergy': 26000, 'BuildCostMass': 2100, 'BuildRate': 56, 'BuildTime': 14400, 'BuildableCategory': ['BUILTBYTIER3ENGINEER CHTHON', 'BUILTBYTIER2ENGINEER CHTHON', 'BUILTBYTIER1ENGINEER CHTHON'], 'MaintenanceConsumptionPerSecondEnergy': 0, 'MaxBuildDistance': 10, 'NaturalProducer': True,
                    'ProductionPerSecondEnergy': 20, 'ProductionPerSecondMass': 1, 'StorageEnergy': 0, 'StorageMass': 50},
        'Enhancements': {**ups, 'Slots': SLOTS},
        'General': {'BuildBones': {'BuildEffectBones': ['Hand_L', 'Hand_R']}, 'CommandCaps': {f'RULEUCC_{c}': True for c in ('Attack', 'CallTransport', 'Capture', 'Guard', 'Move', 'Patrol', 'Pause', 'Reclaim', 'Repair', 'RetaliateToggle', 'Stop')}, 'ConstructionBar': True, 'FactionName': 'Chthon', 'Icon': 'amph',
                    'SelectionPriority': 3, 'UnitName': 'Princess'},
        'Intel': {'ActiveIntel': {'Omni': True}, 'FreeIntel': False, 'OmniRadius': 16, 'ReactivateTime': 2, 'VisionRadius': 28},
        'LifeBarHeight': .1, 'LifeBarOffset': .9, 'LifeBarSize': 1.4,
        'Physics': {'MaxAcceleration': 2.2, 'MaxBrake': 2.2, 'MaxSpeed': 2.2, 'MaxSpeedReverse': 0, 'MaxSteerForce': 12, 'MotionType': 'RULEUMT_Amphibious', 'TurnRadius': 0, 'TurnRate': 110},
        'SelectionSizeX': .8, 'SelectionSizeZ': .9, 'SelectionThickness': .5, 'SizeX': 1.15, 'SizeY': 2.0, 'SizeZ': 1.3, 'StrategicIconName': 'icon_subcommander', 'StrategicIconSortPriority': 45,
        'Transport': {'CanFireFromTransport': False, 'ClassSAttachSize': 0, 'TransportClass': 3}, 'VeteranMassMult': .5,
        'Weapon': [gun(lob('Marrow', 'CHPike', 1000, 0, 42, 1 / 2.2, ['Hand_L', 'Hand_R'], 55, 0, 'Impaler_Shot', name='Marrow', EnabledByEnhancement='Marrow', NPMuzzle='spit_dust', NPMuzzleScale=.7, NPClip='slash', NPClipTime=.6, NPHit=.2), HARD),
                   gun(melee('Scythes', 420, 5, .9, 'slash', .37, 'Regent_Slash', radius=1.9, name='Scythes', NPClipTime=.8, NPSparks=.8, SlavedToBodyArcRange=75), SOFT),
                   gun(lob('Thorns', 'CHThorn', 115, 0, 26, 1.0, ['Head'], 36, 0, 'Spine_Shot', name='Crown thorns', NPShots=2, NPGap=.14, NPSpread=.2, NPMuzzle='gore', NPMuzzleScale=.25), SOFT), dead],
        'Wreckage': wreck()})


def enders():
    building('CHB2401', 'Broodhurler', 'Experimental Birth Cannon', 'icon_experimental_generic', 24000, 140000, 2800000, 190000, 1.08, skirt=12, foot=9, size=(8, 8, 8), sort=30, tier=4, mycelium=18, regen=40, voice='Broodmother_Call', bar=6, clip='idle', near=460, far=900,
             head='it breeds an army and throws it to the other end of the world.', cats=['CONSTRUCTION', 'CQUEMOV', 'FACTORY', 'LAND', 'RALLYPOINT', 'SHOWQUEUE', 'SIZE20', 'SNIPEMODE', 'STRATEGIC'], by=PLANTED3,
             eco={'BuildRate': 330, 'BuildableCategory': ['BUILTBYTIER3FACTORY CHTHON MOBILE LAND', 'BUILTBYQUANTUMGATE CHTHON'], 'StorageMass': 500, 'InitialRallyX': 0, 'InitialRallyZ': 14}, caps=['Guard', 'Move', 'Patrol', 'Pause', 'RetaliateToggle', 'Stop'],
             general={'ConstructionBar': True, 'BuildBones': {'BuildEffectBones': ['Nest']}, 'FractionThreshold': .4}, extra={'BuildAttachBone': 'Nest'}, physics={'MaxGroundVariation': 1.6, 'RollOffPoints': RING},
             abilities=['Breeds all the land army', 'Throws it anywhere on the map'], audio={'Birth': cue('Hurl_Shot'), 'Load': cue('Pit_Birth')})
    building('CHB2402', 'Usurper', 'Experimental Mind Plague', 'icon_experimental_generic', 20000, 32000, 800000, 43600, 1.05, skirt=12, foot=9, size=(7.5, 9, 7.5), sort=32, tier=4, mycelium=18, regen=40, voice='Usurper_Call', bar=6, clip='idle', near=460, far=900,
             head='what it calls stops being theirs. Then it hatches.', cats=['CQUEMOV', 'DEFENSE', 'SIZE20', 'SNIPEMODE', 'STRATEGIC'], by=PLANTED3, eco={'MaintenanceConsumptionPerSecondEnergy': 1500}, caps=['Pause', 'RetaliateToggle', 'Stop'],
             general={'ToggleCaps': {'RULEUTC_ProductionToggle': True}, 'FractionThreshold': .4}, abilities=['Takes the units of the enemy', 'What it takes ends up hatching'], intel={'VisionRadius': 60}, audio={'Call': cue('Usurper_Call'), 'Take': cue('Usurper_Take')})


def shells():
    proj('CHNail', 'Nail', {'trail': [], 'tail': 'lance', 'impact': ['gore_drops', 'rock', 'spit_dust'], 'scale': .9}, 'Lance_Hit', BASE='arsenal.lua', MESH=('CHX0009', .62), PHYS={'Lifetime': 3})
    proj('CHBile', 'Bile', {'trail': ['acid_ball'], 'impact': ['acid_drops', 'acid_splash', 'acid_flash'], 'scale': .6}, 'Acid_Hit')
    proj('CHMire', 'Acid', {'trail': ['acid_ball', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash', 'acid_flash', 'acid_ring'], 'scale': 2.0}, 'Bladder_Hit', NPGround={'kind': 'mire', 'radius': 4, 'seconds': 20, 'damage': 70, 'grow': 1.6, 'most': 8}, NPShake=[24, .7, .3], PHYS={'Lifetime': 20})
    proj('CHSowing', 'Sowing', {'trail': ['acid_ball', 'acid_trail', 'spores'], 'impact': ['acid_flash', 'hatch'], 'scale': 2.4}, 'Sower_Split', BASE='arsenal.lua', MESH=('CHX0004', .45), PHYS={'Lifetime': 60, 'DestroyOnWater': False})
    proj('CHSeedling', 'Seedling', {'trail': ['acid_ball'], 'impact': ['acid_drops', 'acid_splash', 'rock'], 'scale': 1.0}, 'Acid_Hit', NPGround={'kind': 'mire', 'radius': 2.4, 'seconds': 6, 'damage': 25, 'chance': .25}, PHYS={'Lifetime': 12})
    proj('CHPuff', 'Dust', {'trail': ['dustball'], 'impact': ['choke_burst'], 'scale': 1.0}, None, BASE='arsenal.lua', PHYS={'Lifetime': 4})
    proj('CHLeech', 'Leech', {'trail': [], 'tail': 'vent', 'impact': ['gore_drops'], 'scale': .6}, 'Vaulter_Bite', BASE='arsenal.lua', MESH=('CHX0005', .42), PHYS={'Lifetime': 5})
    proj('CHWorm', 'Worm', {'trail': ['rock'], 'impact': ['slag_flash', 'gore', 'gore_drops', 'rock', 'quake', 'spit_dust'], 'scale': 2.4}, 'Worm_Burst', BASE='arsenal.lua', CATS=MISSILE, MESH=('CHX0006', .62), PHYS={'Lifetime': 60, 'DestroyOnWater': False},
         NPShake=[36, 2, .6], MORE={'Defense': {'Health': 2, 'MaxHealth': 2}, 'Economy': {'BuildCostEnergy': 3600, 'BuildCostMass': 240, 'BuildTime': 2400}, 'Interface': {'HelpText': 'Tunnelling worm'}})
    proj('CHBiter', 'Biter', {'trail': ['slag_trail'], 'tail': 'vent', 'impact': ['slag_flash', 'gore', 'gore_drops', 'slag_drops', 'spark'], 'scale': 2.2}, 'Biter_Bite', BASE='arsenal.lua', CATS=['ANTIMISSILE', 'NOSPLASHDAMAGE', 'TECH3'], MESH=('CHX0003', 1.0), ICON='/textures/ui/common/game/strategicicons/the_chthon/icon_chthon_biter.dds',
         PHYS={'InitialSpeed': 0, 'MaxSpeed': 60, 'Acceleration': 26, 'TrackTarget': True, 'TurnRate': 220, 'HitAssignedTarget': True, 'LeadTarget': True, 'DestroyOnWater': False, 'UseGravity': False, 'Lifetime': 20},
         MORE={'Economy': {'BuildCostEnergy': 360000, 'BuildCostMass': 3600, 'BuildTime': 259200}, 'Interface': {'HelpText': 'Biter: it is thrown at nuclear missiles'}})
    proj('CHSpore', 'Great Spore', {'trail': [], 'impact': [], 'scale': 1}, None, BASE='greatspore.lua', CATS=['INDIRECTFIRE', 'MISSILE', 'NOSPLASHDAMAGE', 'STRATEGIC'], MESH=('CHX0004', 1.25), ICON='/textures/ui/common/game/unit-over/icon-nuke_bmp.dds',
         PHYS={'Acceleration': 3, 'CollideEntity': False, 'CollideSurface': False, 'DestroyOnWater': False, 'InitialSpeed': 0, 'Lifetime': 600, 'MaxSpeed': 40, 'RotationalVelocity': 0, 'RotationalVelocityRange': 0, 'TrackTarget': True, 'TrackTargetGround': True, 'TurnRate': 0, 'UseGravity': False},
         MORE={'Defense': {'Health': 25000, 'MaxHealth': 25000}, 'DesiredShooterCap': 1, 'Economy': {'BuildCostEnergy': 1500000, 'BuildCostMass': 12000, 'BuildTime': 450000}, 'Interface': {'HelpText': 'Great Spore'}})
    proj('CHBrood', 'Brood Pod', {'trail': ['slag_ball', 'slag_trail', 'spores'], 'impact': ['slag_flash', 'slag_splash', 'gore', 'gore_drops', 'hatch', 'rock', 'quake'], 'scale': 2.4}, 'Hurl_Hit', BASE='arsenal.lua', MESH=('CHX0007', .95), PHYS={'Lifetime': 60, 'DestroyOnWater': False}, NPShake=[36, 1.6, .5])


def held():
    # what is seen of them once they hold on to somebody
    for i, size in (('CHX0005', .34), ('CHX0008', .34)):
        os.makedirs(f'{M}/units/{i}', exist_ok=True)
        open(f'{M}/units/{i}/{i}_mesh.bp', 'w').write('MeshBlueprint ' + lua({'IconFadeInZoom': 130, 'LODs': lods(i, 90, 180, i), 'UniformScale': size}, 0) + '\n')


if __name__ == '__main__':
    held(); pd(); far(); sky(); economy(); senses(); royal(); enders(); shells()
    print('arsenal ready')
