"""Blueprints of what only the playable faction has: the queen, the buildings, the litters,
and what they throw. The creatures are in chthon_units.py."""
import os
from chthon_units import M, P, U, cue, lua, melee, lob, pounce, proj, LAND, SOFT, HARD, PLANES

AIR = {'Land': 'Air', 'Water': 'Air', 'Seabed': 'Air'}
PLANTED = ['BUILTBYTIER1ENGINEER', 'BUILTBYTIER2ENGINEER', 'BUILTBYTIER3ENGINEER']
QUEEN = ['BUILTBYCOMMANDER']
LATER = ['BUILTBYTIER2COMMANDER', 'BUILTBYTIER3COMMANDER']
PLANTED2, PLANTED3 = PLANTED[1:] + LATER, PLANTED[2:] + LATER[1:]


def lods(i, near, far, mesh=None):
    d = f'{P}/units/{mesh or i}/{mesh or i}'
    one = lambda lod, cut: {'LODCutoff': cut, 'ShaderName': 'Unit', **({'MeshName': f'{d}_lod{lod}.scm'} if lod or mesh else {}),
                            'AlbedoName': f'{d}_albedo.dds', 'NormalsName': f'{d}_normalsts.dds', 'SpecularName': f'{d}_specteam.dds'}
    return [one(0, near), one(1, far)]


def write(i, head, bp):
    os.makedirs(f'{M}/units/{i}', exist_ok=True)
    open(f'{M}/units/{i}/{i}_unit.bp', 'w').write(f'-- {head}\nUnitBlueprint ' + lua(bp, 0) + '\n')


def wreck(mult=.9):
    return {'Blueprint': '/props/DefaultWreckage/DefaultWreckage_prop.bp', 'EnergyMult': 0, 'HealthMult': .9, 'MassMult': mult, 'ReclaimTimeMultiplier': 1, 'WreckageLayers': {'Land': True}}


# -- the queen ------------------------------------------------------------------------

def aim(w, prio, cat='Direct Fire', caps=LAND, rng='UWRC_DirectFire'):
    w = {k: v for k, v in w.items() if v is not None and k not in ('prio', 'cat', 'caps') and not k.endswith('_')}
    w.update(AboveWaterTargetsOnly=cat not in ('Anti Air', 'Anti Navy', 'Defense'), DamageType='Normal', FireTargetLayerCapsTable=caps, RangeCategory=rng, BallisticArc='RULEUBA_None', TargetPriorities=prio,
             TargetRestrictDisallow=w.get('TargetRestrictDisallow', 'UNTARGETABLE'), TargetCheckInterval=.3, WeaponCategory=cat)
    return dict(sorted((a, b) for a, b in w.items() if b is not None))


DEATH = dict(AboveWaterTargetsOnly=True, CollideFriendly=False, Damage=0, DamageFriendly=True, DamageRadius=0, DamageType='Deathnuke', DisplayName='Death Nuke', FireOnDeath=True, FiringTolerance=2, Label='DeathWeapon',
             MaxRadius=1, MuzzleSalvoDelay=0, MuzzleSalvoSize=1, MuzzleVelocity=0, NukeInnerRingDamage=2000, NukeInnerRingRadius=30, NukeOuterRingDamage=500, NukeOuterRingRadius=40,
             ProjectileId='/projectiles/CIFEMPFluxWarhead02/CIFEMPFluxWarhead02_proj.bp', RackBones=[{'MuzzleBones': [0], 'RackBone': 0}], RackFireTogether=False, RackRecoilDistance=0, RackReloadTimeout=10,
             RackSalvoChargeTime=0, RackSalvoReloadTime=0, RackSalvoSize=1, RackSlavedToTurret=False, RangeCategory='UWRC_DirectFire', RateOfFire=.1, TargetRestrictDisallow='UNTARGETABLE', TurretDualManipulators=False,
             Turreted=False, WeaponCategory='Death')


def thorns(dmg, rng, rof):
    return aim(lob('Thorns', 'CHThorn', dmg, 0, rng, rof, ['Head'], 34, 0, 'Spine_Shot', name='Crown thorns', NPMuzzle='gore', NPMuzzleScale=.25, FiringTolerance=180, min=None), SOFT)


def leap(dmg, rng, mn, every, sound, **k):
    w = pounce(dmg, rng, mn, every, 'slash', .05, sound, **k)
    return aim({**w, 'MinRadius': w['min'], 'min': None}, SOFT)


def up(slot, icon, mass, energy, time, after=None, **k):
    """An improvement of the commander. What it is called and what it does: Upgrades, in lua/chdata.lua."""
    return dict(BuildCostEnergy=energy, BuildCostMass=mass, BuildTime=time, Icon=icon, Slot=slot, **({'Prerequisite': after} if after else {}), **k)


SLOTS = {'Back': {'name': '<LOC _Back>', 'x': 0, 'y': -10}, 'LCH': {'name': '<LOC _LCH>', 'x': 60, 'y': 2}, 'RCH': {'name': '<LOC _RCH>', 'x': -16, 'y': 0}}
ELDER = dict(slot='LCH', icon='elder', mass=2000, energy=46000, time=2600)

QUEENS = {
    'CHL0001': dict(name='The Regent', desc='Queen of the Hive', head='the queen of the hive, and its commander.', hp=10000, regen=18, speed=1.8, turn=110, accel=1.9, walk=1.15, rate=10, rng=26, builds=['BUILTBYCOMMANDER CHTHON'],
        abilities=['Engineering Suite', 'Not Capturable', 'Omni Sensor', 'Spore rain', 'Chrysalis', 'Volatile', 'Amphibious'],
        weapons=lambda: [aim(melee('Scythes', 290, 5, .8, 'slash', .37, 'Regent_Slash', radius=1.8, name='Scythes', NPClipTime=.8, NPSparks=.8, SlavedToBodyArcRange=75), SOFT), thorns(60, 22, 1.4)],
        ups={'Hunter': up('Back', 'hunter', 900, 24000, 1000), 'Mother': up('Back', 'mother', 900, 24000, 1000), 'Plague': up('Back', 'plague', 900, 24000, 1000)}),
    'CHL0002': dict(name='The Hunter', desc='Queen, after the Chrysalis', head='the queen that chose to hunt.', hp=16000, regen=35, speed=2.7, turn=150, accel=4, walk=1.05, rate=20, rng=30, hands=['Low_L', 'Low_R'],
        abilities=['Engineering Suite T2', 'Leap', 'Four scythes', 'Not Capturable', 'Omni Sensor', 'Volatile', 'Amphibious'],
        weapons=lambda: [aim(melee('Scythes', 460, 5.4, 1.0, 'slash', .30, 'Regent_Slash', radius=2.3, name='Four scythes', NPClipTime=.72, NPSparks=.9, SlavedToBodyArcRange=80), SOFT), thorns(80, 24, 1.4)],
        ups={'Elder': up(**ELDER, NewBuildRate=45), 'Blades': up('RCH', 'blades', 1000, 36000, 1100, NPDamage=1.6, NPReach=1.4), 'Bloodlust': up('RCH', 'bloodlust', 1500, 62000, 1500, 'Blades', NPHeal=4, NPSpeed=25, NPSeconds=8),
             'Plates': up('Back', 'plates', 1000, 32000, 1100, NewHealth=8000, NewRegenRate=30), 'Tendons': up('Back', 'tendons', 1300, 48000, 1300, 'Plates', NPRange=42, NPCooldown=9, NPDamage=1.7)}),
    'CHL0003': dict(name='The Mother', desc='Queen, after the Chrysalis', head='the queen that chose to breed.', hp=13000, regen=30, speed=1.7, turn=90, accel=1.8, walk=1.1, rate=36, rng=30,
        abilities=['Engineering Suite T2', 'Gives birth', 'Reinforces the hive', 'Not Capturable', 'Omni Sensor', 'Volatile', 'Amphibious'],
        weapons=lambda: [aim(melee('Scythes', 290, 5, .8, 'slash', .37, 'Regent_Slash', radius=1.8, name='Scythes', NPClipTime=.8, NPSparks=.8, SlavedToBodyArcRange=75), SOFT), thorns(80, 24, 1.4)],
        ups={'Elder': up(**ELDER, NewBuildRate=80), 'Soil': up('RCH', 'soil', 3000, 100000, 2000, ProductionPerSecondMass=9, ProductionPerSecondEnergy=1500),
             'Jelly': up('Back', 'jelly', 1000, 36000, 1100, NPRadius=30, NPDamage=30, NPHeal=1.6), 'Brood': up('Back', 'brood', 1500, 60000, 1500, 'Jelly', NPYoung=['chl0201', 'chl0202'])}),
    'CHL0004': dict(name='The Plague', desc='Queen, after the Chrysalis', head='the queen that chose to spread.', hp=12500, regen=30, speed=1.75, turn=100, accel=1.9, walk=1.15, rate=20, rng=34,
        abilities=['Engineering Suite T2', 'Infects from afar', 'Spreads mycelium', 'Not Capturable', 'Omni Sensor', 'Volatile', 'Amphibious'],
        weapons=lambda: [aim(lob('Cannons', 'CHBlight', 210, 2.6, 34, .5, ['Muzzle_L', 'Muzzle_R'], 27, 7, 'Plague_Shot', name='Spore cannons', NPClip='fire', NPHit=.34, NPClipTime=1.0, NPShots=2, NPGap=.33, NPSpread=.8, NPMuzzle='acid_flash', NPMuzzleScale=.7, SlavedToBody=True, SlavedToBodyArcRange=60, min=None), SOFT)],
        ups={'Elder': up(**ELDER, NewBuildRate=45), 'Barrels': up('RCH', 'barrels', 1100, 42000, 1200, NPRange=46, NPDamage=1.4), 'Virulence': up('RCH', 'virulence', 1500, 64000, 1500, 'Barrels', NPHarsh=3, NPLasts=240),
             'Bark': up('Back', 'bark', 1000, 32000, 1100, NewHealth=7000, NewRegenRate=40), 'Miasma': up('Back', 'miasma', 1400, 55000, 1400, 'Bark', NPRadius=11, NPDamage=55, NPInfect=6)}),
}


TITLES = {'Hunter': 'Chrysalis: the Hunter', 'Mother': 'Chrysalis: the Mother', 'Plague': 'Chrysalis: the Plague', 'Elder': 'Elder seeds', 'Blades': 'Long blades', 'Bloodlust': 'Bloodlust', 'Plates': 'Thick plates', 'Tendons': 'Steel tendons',
          'Soil': 'Rich soil', 'Jelly': 'Royal jelly', 'Brood': 'Great brood', 'Barrels': 'Long barrels', 'Virulence': 'Virulence', 'Bark': 'Living bark', 'Miasma': 'Miasma'}      # as in lua/chdata.lua


def queen(i, q):
    d = f'{P}/units/{i}/{i}'
    evolved = i != 'CHL0001'
    ups = {k: {**v, 'Name': TITLES[k]} for k, v in q['ups'].items()}
    used = {v['Slot'] for v in ups.values()}
    write(i, f'{q["name"]}: {q["head"]}', {
        'Description': q['desc'],
        'AI': {'GuardRadius': 10, 'GuardScanRadius': 31.5},
        'Audio': {'UISelection': cue('Regent_Call'), 'Killed': cue('Regent_Death'), 'CommanderArrival': cue('Regent_Cry'), 'Cry': cue('Regent_Cry'), 'Construct': cue('Plant'), 'StartReclaim': cue('Borer_Devour'), 'AmbientMove': cue('Heavy_Loop'),
                  'EnhanceStart': cue('Cocoon'), 'EnhanceEnd': cue('Regent_Cry'), 'Birth': cue('Pit_Birth'), 'Leap': cue('Vaulter_Leap'), 'Impact': cue('Ramback_Gore')},
        'AverageDensity': 10000,
        'Categories': sorted(['AMPHIBIOUS', 'CAPTURE', 'CHTHON', 'COMMAND', 'CONSTRUCTION', 'DIRECTFIRE', 'ECONOMIC', 'ENERGYPRODUCTION', 'ENGINEER', 'LAND', 'MASSPRODUCTION', 'MOBILE', 'OVERLAYDIRECTFIRE', 'OVERLAYOMNI',
                       'PATROLHELPER', 'RECLAIM', 'REPAIR', 'SELECTABLE', 'SHOWQUEUE', 'VISIBLETORECON']),
        'Defense': {'ArmorType': 'Commander', 'Health': q['hp'], 'MaxHealth': q['hp'], 'RegenRate': q['regen'], 'SurfaceThreatLevel': 45},
        'Display': {'Abilities': q['abilities'],
                    'AnimationWalk': f'{d}_awalk.sca', 'AnimationWalkRate': q['walk'],
                    'AnimationDeath': [{'Animation': f'{d}_adeath.sca', 'AnimationRateMax': 1, 'AnimationRateMin': .9, 'Weight': 100}],
                    'Mesh': {'IconFadeInZoom': 130, 'LODs': lods(i, 150, 320)},
                    'MovementEffects': {'Land': {'Effects': [{'Bones': ['Front_L_Claw', 'Front_R_Claw', 'Rear_L_Claw', 'Rear_R_Claw'], 'Type': 'GroundKickup01'}]}},
                    'UniformScale': .46 if not evolved else .50, 'WarpInEffect': {'HideBones': []}},
        'Economy': {'BuildCostEnergy': 5000000, 'BuildCostMass': 2000, 'BuildRate': q['rate'], 'BuildTime': 6000000, 'BuildableCategory': q.get('builds', ['BUILTBYCOMMANDER CHTHON', 'BUILTBYTIER2COMMANDER CHTHON', 'BUILTBYTIER3COMMANDER CHTHON']),
                    'MaintenanceConsumptionPerSecondEnergy': 0, 'MaxBuildDistance': 10,
                    'NaturalProducer': True, 'ProductionPerSecondEnergy': 20, 'ProductionPerSecondMass': 1, 'StorageEnergy': 3900, 'StorageMass': 650, 'TeleportEnergyMod': .03, 'TeleportMassMod': 0, 'TeleportTimeMod': .0001},
        'Enhancements': {**ups, 'Slots': {k: v for k, v in SLOTS.items() if k in used}},
        'General': {'BuildBones': {'BuildEffectBones': q.get('hands', ['Hand_L', 'Hand_R'])},
                    'CommandCaps': {f'RULEUCC_{c}': True for c in ('Attack', 'CallTransport', 'Capture', 'Guard', 'Move', 'Patrol', 'Pause', 'Reclaim', 'Repair', 'RetaliateToggle', 'Stop')},
                    'ConstructionBar': True, 'FactionName': 'Chthon', 'Icon': 'amph', 'QuickSelectPriority': 1, 'SelectionPriority': 3, 'UnitName': q['name']},
        'Intel': {'ActiveIntel': {'Omni': True}, 'FreeIntel': False, 'OmniRadius': 24, 'ReactivateTime': 2, 'VisionRadius': q['rng'], 'WaterVisionRadius': 24},
        'LifeBarHeight': .15, 'LifeBarOffset': .5, 'LifeBarSize': 1.25,
        'Physics': {'DragCoefficient': .2, 'LayerChangeOffsetHeight': -.95, 'MaxAcceleration': q['accel'], 'MaxBrake': q['accel'], 'MaxSpeed': q['speed'], 'MaxSpeedReverse': 0, 'MaxSteerForce': 12, 'MotionType': 'RULEUMT_Amphibious', 'StandUpright': True, 'TurnRadius': 0, 'TurnRate': q['turn']},
        'SelectionSizeX': .8, 'SelectionSizeZ': .9, 'SelectionThickness': .5, 'SizeX': 1.3, 'SizeY': 2.4, 'SizeZ': 1.5,
        'StrategicIconName': 'icon_commander_generic', 'StrategicIconSortPriority': 0,
        'Transport': {'CanFireFromTransport': False, 'ClassSAttachSize': 0, 'TransportClass': 3},
        'VeteranHealingMult': [.1, .2, .3, .4, .5], 'VeteranMass': [1000, 1250, 1750, 2500, 3500], 'VeteranMassMult': .5,
        'Weapon': q['weapons']() + [DEATH], 'Wreckage': wreck()})


# -- the buildings ----------------------------------------------------------------------

def building(i, name, desc, icon, hp, mass, energy, time, scale, skirt=2, foot=None, size=(.8, 1.2, .8), cats=(), by=PLANTED, eco=None, general=None, caps=None, voice='Building_Call', sort=100, regen=0, head='', weapons=(), intel=None,
             mycelium=6, clip=None, physics=None, abilities=(), adjacency=None, extra=None, bar=1.0, threat=0, air=0, blow=None, audio=None, cap=None, near=140, far=300, fed=None, tier=1, root=None, up=(None, None), shield=False):
    ws = list(weapons)
    if blow:
        ws.append({'Damage': blow[0], 'DamageFriendly': True, 'DamageRadius': blow[1], 'DamageType': 'DeathExplosion', 'DisplayName': 'Death Weapon', 'DummyWeapon': True, 'Label': 'DeathWeapon', 'WeaponCategory': 'Death'})
    f = foot or max(1, skirt - 1)
    skirts = {} if skirt == 1 else {'SkirtOffsetX': -(skirt - f) / 2, 'SkirtOffsetZ': -(skirt - f) / 2}
    write(i, f'{name}: {head}', {
        'Description': desc, **({'Adjacency': adjacency} if adjacency else {}),
        'Audio': {'UISelection': cue(voice), 'Killed': cue('Building_Death'), 'Rooted': cue('Rooted'), **(audio or {})},
        'AverageDensity': hp, 'BuildIconSortPriority': sort,
        'Categories': sorted({'CHTHON', 'RECLAIMABLE', 'SELECTABLE', 'STRUCTURE', f'TECH{tier}' if tier < 4 else 'EXPERIMENTAL', 'VISIBLETORECON', 'DRAGBUILD', *by, *cats}),
        'Defense': {'ArmorType': 'Structure', 'Health': hp, 'MaxHealth': hp, 'RegenRate': regen, 'SurfaceThreatLevel': threat, 'AirThreatLevel': air},
        'Display': {'Abilities': list(abilities), 'Mesh': {'IconFadeInZoom': 130, 'LODs': lods(i, near, far)}, 'UniformScale': scale, **({'NPClip': clip} if clip else {}), **(extra or {})},
        'Economy': {'BuildCostEnergy': energy, 'BuildCostMass': mass, 'BuildTime': time, 'RebuildBonusIds': [i.lower()], **(eco or {})},
        'Footprint': {'SizeX': f, 'SizeZ': f},
        'General': {'FactionName': 'Chthon', 'Icon': 'land', 'SelectionPriority': 5, 'UnitName': name, **({'CapCost': cap} if cap is not None else {}), **({'CommandCaps': {f'RULEUCC_{c}': True for c in caps}} if caps else {}), **({'UpgradesFrom': up[0]} if up[0] else {}), **({'UpgradesTo': up[1]} if up[1] else {}), **(general or {})},
        'Intel': {'VisionRadius': 20, **(intel or {})},
        'LifeBarHeight': .075, 'LifeBarOffset': .35 * size[1] + .1, 'LifeBarSize': bar,
        'NPMycelium': mycelium, 'NPRoot': root or (0, 2.5, 6, 14, 24)[tier],
        'Physics': {'BuildOnLayerCaps': {'LAYER_Air': False, 'LAYER_Land': True, 'LAYER_Orbit': False, 'LAYER_Seabed': False, 'LAYER_Sub': False, 'LAYER_Water': False}, 'DragCoefficient': .2, 'FlattenSkirt': True,
                    'MotionType': 'RULEUMT_None', **skirts, 'SkirtSizeX': skirt, 'SkirtSizeZ': skirt, **(physics or {})},
        'SelectionSizeX': round(size[0] * .85, 2), 'SelectionSizeZ': round(size[2] * .85, 2), 'SelectionThickness': .5, 'SizeX': size[0], 'SizeY': size[1], 'SizeZ': size[2],
        'StrategicIconName': icon, 'StrategicIconSortPriority': 200,
        **({'Weapon': ws} if ws else {}), **({'VeteranMass': [fed[0], fed[1] - fed[0], 1e6, 1e6, 1e6]} if fed else {}), 'Wreckage': wreck()})


ECO = ['ECONOMIC', 'SIZE4', 'SORTECONOMY']
RING = [{'UnitSpin': 45 * k, 'X': round(3.4 * __import__('math').sin(k * .785398), 2), 'Y': 0, 'Z': round(3.4 * __import__('math').cos(k * .785398), 2)} for k in range(8)]


def buildings():
    pit = lambda i, name, hp, mass, energy, time, scale, size, regen, tier, rate, store, by, up, **k: building(
        i, name, 'Land Factory', f'icon_factory{tier}_land', hp, mass, energy, time, scale, skirt=8, foot=5, size=(size, 1.6, size), regen=regen, sort=10, bar=4.5, mycelium=10 + tier, clip='idle', voice='Pit_Call', tier=tier, up=up,
        head='the factory. What it breeds comes out in litters.' if tier == 1 else 'the pit, grown and open.',
        cats=['CONSTRUCTION', 'FACTORY', 'LAND', 'RALLYPOINT', 'SHOWQUEUE', 'SIZE16', 'SORTCONSTRUCTION'], by=by,
        eco={'BuildRate': rate, 'BuildableCategory': [f'BUILTBYTIER{tier}FACTORY CHTHON MOBILE LAND'] + ([f'BUILTBYTIER{tier}FACTORY CHTHON STRUCTURE LAND'] if tier < 3 else []), 'StorageMass': store, 'StorageEnergy': 0, 'InitialRallyX': 0, 'InitialRallyZ': 6},
        caps=['Guard', 'Move', 'Patrol', 'Pause', 'RetaliateToggle', 'Stop'],
        general={'ConstructionBar': True, 'BuildBones': {'BuildEffectBones': ['Nest']}, **({'UpgradesFromBase': 'chb0101'} if tier > 1 else {})}, extra={'BuildAttachBone': 'Nest'}, physics={'MaxGroundVariation': 1.1, 'RollOffPoints': RING},
        abilities=['Breeds in litters'], audio={'Birth': cue('Pit_Birth')}, near=200, far=420, **k)
    pit('CHB0101', 'Brood Pit', 2600, 240, 2100, 300, .95, 5, 9, 1, 20, 80, PLANTED + QUEEN, (None, 'chb0201'))
    pit('CHB0201', 'Deep Brood Pit', 6500, 1100, 9500, 1900, .95, 5.4, 18, 2, 40, 160, ['BUILTBYTIER1FACTORY'], ('chb0101', 'chb0301'))
    pit('CHB0301', 'Open Brood Pit', 12000, 4200, 40000, 8500, .92, 5.8, 30, 3, 90, 320, ['BUILTBYTIER2FACTORY'], ('chb0201', None))
    def tap(i, name, hp, mass, energy, time, scale, tier, make, uses, by, up, rate, builds, **k):
        building(i, name, 'Mass Extractor', f'icon_structure{tier}_mass', hp, mass, energy, time, scale, size=(.9 + .15 * (tier - 1), 1.5, .9 + .15 * (tier - 1)), regen=2 * tier, sort=40, mycelium=4 + tier, clip='pump', voice='Drink', tier=tier, up=up,
            head='a root that drinks the ore.' if tier == 1 else 'the same root, with more hearts.', cats=ECO + ['MASSEXTRACTION', 'MASSPRODUCTION'] + (['SHOWQUEUE'] if builds else []), by=by, adjacency=f'T{tier}MassExtractorAdjacencyBuffs',
            eco={'ProductionPerSecondMass': make, 'MaintenanceConsumptionPerSecondEnergy': uses, **({'BuildRate': rate, 'BuildableCategory': builds} if builds else {})}, caps=['Pause'],
            general={'ToggleCaps': {'RULEUTC_ProductionToggle': True}, **({'ConstructionBar': True} if builds else {}), **({'UpgradesFromBase': 'chb1103'} if tier > 1 else {})},
            physics={'BuildOnLayerCaps': {'LAYER_Air': False, 'LAYER_Land': True, 'LAYER_Orbit': False, 'LAYER_Seabed': True, 'LAYER_Sub': False, 'LAYER_Water': False}, 'BuildRestriction': 'RULEUBR_OnMassDeposit', 'FlattenSkirt': False, 'AlwaysAlignToTerrain': True, 'MaxGroundVariation': 512}, **k)
    tap('CHB1103', 'Taproot', 360, 36, 360, 60, .60, 1, 2, 2, PLANTED + QUEEN, (None, 'chb1202'), 10, ['chb1202'])
    tap('CHB1202', 'Old Taproot', 2000, 900, 5400, 900, .56, 2, 6, 9, PLANTED2, ('chb1103', 'chb1302'), 15, ['chb1302'])
    tap('CHB1302', 'Great Taproot', 7000, 4600, 31625, 2875, .60, 3, 18, 54, PLANTED3, ('chb1202', None), 0, None)
    def gland(i, name, hp, mass, energy, time, scale, tier, make, by, blow, **k):
        building(i, name, 'Power Generator', f'icon_structure{tier}_energy', hp, mass, energy, time, scale, regen=2 * tier, sort=70, mycelium=4 + 2 * (tier - 1), voice='Ember_Call', tier=tier,
            head='a gland full of fire.' if tier == 1 else 'a cluster of glands.', cats=(ECO if tier == 1 else ['ECONOMIC', 'SIZE12' if tier == 2 else 'SIZE16', 'SORTECONOMY']) + ['ENERGYPRODUCTION', 'VOLATILE'], by=by, adjacency=f'T{tier}PowerGeneratorAdjacencyBuffs',
            eco={'ProductionPerSecondEnergy': make}, abilities=['Volatile'], blow=blow, **k)
    gland('CHB1101', 'Ember Gland', 500, 75, 750, 125, .60, 1, 20, PLANTED + QUEEN, (250, 2), size=(.9, 1.3, .9))
    gland('CHB1201', 'Ember Cluster', 2500, 1200, 12000, 2200, .98, 2, 500, PLANTED2, (2500, 7), size=(2.6, 2.2, 2.6), skirt=6, foot=3, bar=2)
    gland('CHB1301', 'Ember Heart', 9000, 3240, 57600, 6800, 1.40, 3, 2500, PLANTED3, (8000, 13), size=(4, 3.4, 4), skirt=8, foot=5, bar=3)
    building('CHB1106', 'Crop', 'Mass Storage', 'icon_structure_mass', 600, 200, 1500, 250, .64, size=(1, 1, 1), regen=3, sort=60, mycelium=4,
             head='keeps the mass, and swells with it.', cats=ECO + ['MASSSTORAGE'], by=PLANTED + LATER, adjacency='T1MassStorageAdjacencyBuffs', eco={'StorageMass': 500})
    building('CHB1105', 'Hearth', 'Energy Storage', 'icon_structure_energy_storage', 500, 250, 1200, 200, .64, size=(1, 1.3, 1), sort=90, mycelium=4, voice='Ember_Call',
             head='embers kept between ribs.', cats=ECO + ['ENERGYSTORAGE', 'VOLATILE'], by=PLANTED + LATER, adjacency='T1EnergyStorageAdjacencyBuffs', eco={'StorageEnergy': 10000}, abilities=['Volatile'], blow=(1000, 5))
    building('CHB3101', 'Listener', 'Radar System', 'icon_structure1_intel', 40, 80, 720, 80, .60, size=(.7, 1.9, .7), sort=180, mycelium=4, up=(None, 'chb3201'),
             head='an ear.', cats=['INTELLIGENCE', 'OVERLAYRADAR', 'RADAR', 'SHOWQUEUE', 'SIZE4', 'SORTINTEL'], by=PLANTED + LATER[:1], eco={'MaintenanceConsumptionPerSecondEnergy': 20, 'BuildRate': 13, 'BuildableCategory': ['chb3201']}, caps=['Pause'],
             general={'ConstructionBar': True, 'ToggleCaps': {'RULEUTC_IntelToggle': True}, 'OrderOverrides': {'RULEUTC_IntelToggle': {'bitmapId': 'radar', 'helpText': 'toggle_radar'}}}, intel={'RadarRadius': 116, 'ReactivateTime': 2, 'ShowIntelOnSelect': True}, abilities=['Radar'])
    building('CHB5101', 'Rib Wall', 'Wall Section', 'icon_structure_wall', 520, 3, 20, 15, .80, skirt=1, size=(1, .8, 1), sort=200, regen=3, mycelium=0, cap=.1, bar=.8,
             head='ribs joined by a root; it heals.', cats=['BENIGN', 'DEFENSE', 'SORTDEFENSE', 'WALL'], by=PLANTED + QUEEN, intel={'VisionRadius': 0}, abilities=['Regenerates'], physics={'AlwaysAlignToTerrain': True, 'MaxGroundVariation': 50, 'FlattenSkirt': False}, near=110, far=200)
    turret = dict(Turreted=True, TurretBoneYaw='Yaw', TurretBonePitch='Pitch', TurretBoneMuzzle='Pitch', TurretDualManipulators=False, TurretPitch=10, TurretPitchRange=60, TurretPitchSpeed=70, TurretYaw=0, TurretYawRange=180, TurretYawSpeed=150)
    w = lob('Thorns', 'CHLance', 117, .7, 21, 10 / 14, ['Thorn5'], 34, 0, 'Spine_Heavy', name='Great thorn', NPSpread=.06, NPMuzzle='spit_dust', NPMuzzleScale=.8)
    w.update(turret, FiringTolerance=8)
    stop = ['Attack', 'RetaliateToggle', 'Stop']
    building('CHB2101', 'Spine', 'Point Defense', 'icon_structure1_directfire', 950, 180, 1500, 190, .52, skirt=1, size=(.7, 1.1, .7), sort=110, mycelium=5, bar=.8, threat=12, voice='Spine_Call',
             head='a turret that grows with what it kills.', cats=['DEFENSE', 'DIRECTFIRE', 'OVERLAYDIRECTFIRE', 'SIZE4', 'SORTDEFENSE', 'SNIPEMODE'], by=PLANTED + QUEEN, caps=stop, abilities=['Grows with what it kills'],
             physics={'AlwaysAlignToTerrain': True, 'FlattenSkirt': False}, intel={'VisionRadius': 24}, weapons=[aim(w, ['MOBILE EXPERIMENTAL', 'MOBILE TECH3', 'MOBILE TECH2', '(STRUCTURE * DEFENSE - ANTIMISSILE)', 'MOBILE TECH1', 'ALLUNITS'])], audio={'Grow': cue('Grow')}, fed=(150, 500))      # as in lua/chdata.lua
    a = lob('Thorns', 'CHBarb', 13, 1.4, 36, 1.25, ['Thorn1', 'Thorn3', 'Thorn5'], 52, 0, 'Barb_Shot', name='Barbs', NPShots=3, NPGap=.1, NPSpread=.3, NPHoming=260, CannotAttackGround=True)
    building('CHB2104', 'Barb', 'Anti-Air Turret', 'icon_structure1_antiair', 700, 120, 1200, 150, .52, skirt=1, size=(.7, 1.4, .7), sort=120, mycelium=5, bar=.8, air=6, voice='Spine_Call',
             head='the same plant, looking up.', cats=['ANTIAIR', 'DEFENSE', 'OVERLAYANTIAIR', 'SIZE4', 'SORTDEFENSE'], by=PLANTED + QUEEN, caps=stop, abilities=['Grows with what it kills', 'Anti-Air'],
             physics={'AlwaysAlignToTerrain': True, 'FlattenSkirt': False}, intel={'VisionRadius': 24}, weapons=[aim(a, PLANES, 'Anti Air', AIR, 'UWRC_AntiAir')], audio={'Grow': cue('Grow')}, fed=(120, 400))


def grove():
    """The defences of T2: a cloud that takes the blows, and an arm that catches missiles."""
    building('CHB4202', 'Spore Canopy', 'Living Shield', 'icon_structure2_shield', 1500, 540, 6000, 1100, .62, skirt=6, foot=3, size=(1.8, 3.2, 1.8), sort=150, regen=6, mycelium=9, clip='idle', tier=2, voice='Veilcap_Call', bar=2,
             head='what is under its cloud is not hurt: the cloud is.', cats=['DEFENSE', 'SHIELD', 'SHOWQUEUE', 'SIZE12', 'SORTDEFENSE', 'OVERLAYDEFENSE'], by=PLANTED2, abilities=['Its cloud takes the damage'],
             up=(None, 'chb4301'), general={'ConstructionBar': True}, caps=['Pause'],
             eco={'MaintenanceConsumptionPerSecondEnergy': 150, 'BuildRate': 25, 'BuildableCategory': ['chb4301']}, audio={'Puff': cue('Veilcap_Puff'), 'Wilt': cue('Veilcap_Death')}, near=200, far=400)
    w = dict(Label='Lash', DisplayName='Lash', Damage=1, MaxRadius=34, MinRadius=0, RateOfFire=10 / 16, FiringTolerance=180, Turreted=False, DamageType='Normal', FireTargetLayerCapsTable=AIR, BallisticArc='RULEUBA_None', RangeCategory='UWRC_Countermeasure',
             TargetRestrictDisallow='UNTARGETABLE', TargetRestrictOnlyAllow='TACTICAL MISSILE', TargetType='RULEWTT_Projectile', WeaponCategory='Defense', TargetCheckInterval=.2, Audio={'Fire': cue('Swatter_Lash', 'Weapon_LodCutoff')})
    building('CHB4201', 'Swatter', 'Tactical Missile Defense', 'icon_structure2_antimissile', 800, 280, 2400, 420, .46, size=(1, 1.8, 1), sort=160, regen=4, mycelium=4, clip='idle', tier=2, voice='Spine_Call',
             head='it catches missiles in flight, and eats them.', cats=['ANTIMISSILE', 'DEFENSE', 'SIZE4', 'SORTDEFENSE', 'OVERLAYDEFENSE'], by=PLANTED2, abilities=['Catches tactical missiles', 'Eats them'], weapons=[dict(sorted(w.items()))])


# -- the litters: what a pit is asked for. When it is ready, the creatures come out -------

LITTERS = {'CHQ0101': ('CHL0101', 3, 20, ['BOT', 'DIRECTFIRE']), 'CHQ0102': ('CHL0102', 3, 15, ['SCOUT', 'INTELLIGENCE']), 'CHQ0103': ('CHL0103', 3, 30, ['INDIRECTFIRE', 'ARTILLERY']),
           'CHQ0104': ('CHL0104', 6, 40, ['ANTIAIR']), 'CHQ0105': ('CHL0105', 1, 10, ['CONSTRUCTION', 'ENGINEER']),
           'CHQ0201': ('CHL0201', 1, 20, ['DIRECTFIRE', 'BOT']), 'CHQ0202': ('CHL0202', 1, 25, ['DIRECTFIRE', 'TANK']), 'CHQ0203': ('CHL0203', 2, 30, ['BOMB']), 'CHQ0204': ('CHL0204', 1, 40, ['ANTIAIR']),
           'CHQ0206': ('CHL0206', 1, 50, ['SHIELD']), 'CHQ0207': ('CHL0207', 1, 60, ['COUNTERINTELLIGENCE']), 'CHQ0208': ('CHL0208', 1, 10, ['CONSTRUCTION', 'ENGINEER']),
           'CHQ0303': ('CHL0303', 1, 20, ['DIRECTFIRE', 'BOT']), 'CHQ0304': ('CHL0304', 1, 30, ['INDIRECTFIRE', 'ARTILLERY']), 'CHQ0305': ('CHL0305', 1, 25, ['DIRECTFIRE', 'TANK']),
           'CHQ0106': ('CHL0106', 2, 25, ['DIRECTFIRE', 'TANK']), 'CHQ0205': ('CHL0205', 1, 22, ['DIRECTFIRE', 'TANK']), 'CHQ0209': ('CHL0209', 1, 35, ['INDIRECTFIRE', 'MISSILE']), 'CHQ0306': ('CHL0306', 1, 22, ['DIRECTFIRE', 'BOT']),
           'CHQ0307': ('CHL0307', 1, 35, ['DIRECTFIRE', 'SNIPER']), 'CHQ0308': ('CHL0308', 1, 40, ['ANTIAIR']), 'CHQ0310': ('CHL0310', 1, 50, ['SHIELD']), 'CHQ0301': ('CHL0301', 1, 10, ['SUBCOMMANDER', 'ENGINEER']), 'CHQ0309': ('CHL0309', 1, 10, ['CONSTRUCTION', 'ENGINEER'])}
WORDS = {2: 'two', 3: 'three', 4: 'four', 6: 'six'}
KNOWN = {'CHL0301': dict(name='Princess', desc='Royal Heir', mass=2100, energy=26000, time=14400, hp=17000, icon='icon_subcommander', abilities=['Engineering Suite T3', 'Takes root']),
         'CHL0101': dict(name='Skitter', desc='Raider', mass=35, time=175, energy=175, hp=150, icon='icon_bot1_directfire', abilities=['Stronger in a swarm'])}
ICONS = {}


def litters(table=None):
    for i, (child, n, sort, cats) in (table or LITTERS).items():
        u = KNOWN.get(child) or U[child]
        t = int(i[4])
        realm = u.get('realm', 'LAND')
        mass, energy, time = u['mass'], u.get('energy', u['mass'] * (5 if t < 3 else 9)), u.get('time', u['mass'] * (5 if t < 3 else 5.5))
        cap = {'CHL0105': (260, 260)}.get(child)
        if cap: energy, time = cap
        write(i, f'{"A litter of " + WORDS[n] if n > 1 else "One"}: {u["name"]}.', {
            'Description': f'{u["desc"]}, litter of {WORDS[n]}' if n > 1 else u['desc'],
            'Audio': {'Killed': cue('Hatch')}, 'AverageDensity': 90, 'BuildIconSortPriority': sort,
            'Categories': sorted({'CHTHON', 'MOBILE', realm, f'TECH{t}', *((f'BUILTBYTIER{k}FACTORY' for k in range(t, 4)) if child != 'CHL0301' else ['BUILTBYQUANTUMGATE']), 'NPLITTER', 'VISIBLETORECON', *cats}),
            'Defense': {'ArmorType': 'Normal', 'Health': u['hp'], 'MaxHealth': u['hp'], 'RegenRate': 0},
            'Display': {'Abilities': u['abilities'], 'Mesh': {'IconFadeInZoom': 10, 'LODs': lods(i, 120, 260, 'CHQ0101')}, 'UniformScale': (.95 if n > 1 else .8) * (1, 1.15, 1.35)[t - 1]},
            'Economy': {'BuildCostEnergy': energy * n, 'BuildCostMass': mass * n, 'BuildTime': time * n},
            'General': {'CapCost': n, 'CommandCaps': {f'RULEUCC_{c}': True for c in ('Attack', 'Guard', 'Move', 'Patrol', 'Stop')}, 'FactionName': 'Chthon', 'Icon': 'amph' if 'ENGINEER' in cats else {'LAND': 'land', 'AIR': 'air', 'NAVAL': 'sea'}[realm], 'UnitName': u['name'] + (f' x{n}' if n > 1 else '')},
            'Intel': {'VisionRadius': 4}, 'NPLitter': {'bp': child.lower(), 'count': n},
            'Physics': {'MaxAcceleration': 1, 'MaxBrake': 1, 'MaxSpeed': .01, 'MotionType': 'RULEUMT_Water' if realm == 'NAVAL' else 'RULEUMT_Amphibious' if 'ENGINEER' in cats else 'RULEUMT_Land', 'TurnRate': 10},
            'SelectionSizeX': .8, 'SelectionSizeZ': .8, 'SizeX': .8, 'SizeY': .6, 'SizeZ': .8, 'StrategicIconName': u['icon'], 'StrategicIconSortPriority': 250})


def helpers():
    # what makes a seed grow by itself: an engineer nobody can see or touch
    write('CHB9001', 'Root: under every seed, what makes it grow by itself. Nobody sees it.', {
        'Description': 'Root', 'Categories': ['CHTHON', 'REPAIR', 'INSIGNIFICANTUNIT', 'BENIGN', 'UNTARGETABLE', 'NOSPLASHDAMAGE', 'NOFORMATION', 'UNSELECTABLE'],
        'Defense': {'ArmorType': 'Normal', 'Health': 10, 'MaxHealth': 10}, 'Display': {'Mesh': {'IconFadeInZoom': 1, 'LODs': lods('CHB9001', 1, 2, 'CHB9102')}, 'UniformScale': .01},
        'Economy': {'BuildRate': 2.5, 'BuildCostEnergy': 1, 'BuildCostMass': 1, 'BuildTime': 1, 'MaxBuildDistance': 20},
        'Footprint': {'SizeX': 1, 'SizeZ': 1},
        'General': {'CapCost': 0, 'CommandCaps': {'RULEUCC_Repair': True, 'RULEUCC_Guard': True}, 'FactionName': 'Chthon', 'UnitName': 'Root'}, 'Intel': {'VisionRadius': 0},
        'Physics': {'MotionType': 'RULEUMT_Air', 'Elevation': 1, 'MaxSpeed': 2, 'MaxAcceleration': 2, 'TurnRate': 60},      # in the air, because on the ground nobody works from inside a building
        'Air': {'CanFly': True, 'MaxAirspeed': 2, 'TurnSpeed': 1, 'KMove': .5, 'KMoveDamping': 1, 'KLift': 1, 'KLiftDamping': 1},
        'SizeX': .1, 'SizeY': .1, 'SizeZ': .1})
    os.makedirs(f'{M}/units/CHB9102', exist_ok=True)
    os.makedirs(f'{M}/units/CHL0009', exist_ok=True)
    open(f'{M}/units/CHL0009/CHL0009_mesh.bp', 'w').write('-- the chrysalis: what the queen shuts herself in to change\nMeshBlueprint ' + lua({'IconFadeInZoom': 130, 'LODs': lods('CHL0009', 160, 340, 'CHL0009'), 'UniformScale': .46}, 0) + '\n')
    open(f'{M}/units/CHB9102/CHB9102_mesh.bp', 'w').write('-- the little eye a Mote leaves behind\nMeshBlueprint ' + lua({'IconFadeInZoom': 130, 'LODs': lods('CHB9102', 80, 150, 'CHB9102'), 'UniformScale': .22}, 0) + '\n')


proj('CHThorn', 'Thorn', {'trail': [], 'tail': 'quill', 'impact': ['gore_drops'], 'scale': .5}, 'Thorn_Hit')
proj('CHLance', 'Great Thorn', {'trail': [], 'tail': 'lance', 'impact': ['gore_drops', 'rock', 'quake', 'spit_dust'], 'scale': .8}, 'Lance_Hit', NPPush=True, MESH=('CHX0001', .30))
proj('CHBarb', 'Barb', {'trail': [], 'tail': 'quill', 'impact': ['gore_drops'], 'scale': .5}, 'Thorn_Hit')
proj('CHPod', 'Spore Pod', {'trail': ['acid_ball', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash', 'hatch', 'acid_ring'], 'scale': 1.2}, 'Kiln_Hit')

if __name__ == '__main__':
    for i, q in QUEENS.items(): queen(i, q)
    buildings(); grove(); litters(); helpers()
    s = open(f'{M}/units/CHL0101/CHL0101_unit.bp').read()        # the first one was written by hand
    s = s.replace("Bank = 'Chthon',", "Bank = 'ChthonHive',").replace('"CHTHON", "CYBRAN", ', '"CHTHON", ').replace('FactionName = "Cybran"', 'FactionName = "Chthon"')
    s = s.replace('BuildCostEnergy = 140, BuildCostMass = 35, BuildTime = 140', 'BuildCostEnergy = 175, BuildCostMass = 35, BuildTime = 175')
    if 'Pounce' not in s:           # and it learnt to jump on what it is going to bite
        s = s.replace('Damage = 22,', 'Damage = 24,')
        i = s.index('    Weapon = {') + len('    Weapon = {\n')
        j = s.index('\n    },\n    Wreckage = {')
        w = aim({k: v for k, v in {**pounce(30, 8, 3, 6, 'bite', .1, 'Skitter_Bite', NPHeight=1.1, NPClipTime=.5), 'MinRadius': 3}.items() if k != 'min'}, SOFT)
        s = s[:j] + '\n        ' + lua(w, 2) + ',' + s[j:]
    open(f'{M}/units/CHL0101/CHL0101_unit.bp', 'w').write(s)
    print('faction ready')
