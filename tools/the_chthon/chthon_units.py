"""Blueprints and scripts of the Chthon, from one table."""
import os, json
M = os.environ.get('CHTHON_MOD') or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'the_chthon'))
P = '/mods/the_chthon'


def lua(v, ind=1):
    t = '    ' * ind
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return '%.10g' % v
    if isinstance(v, str): return v[1:] if v.startswith('=') else '"' + v + '"'
    if isinstance(v, (list, tuple)):
        if all(not isinstance(x, (dict, list, tuple)) for x in v): return '{ ' + ', '.join(lua(x) for x in v) + ' }'
        return '{\n' + ''.join(t + '    ' + lua(x, ind + 1) + ',\n' for x in v) + t + '}'
    body = [(k if k.replace('_', 'a').isalnum() else f'["{k}"]') + ' = ' + lua(x, ind + 1) for k, x in v.items()]
    one = '{ ' + ', '.join(body) + ' }'
    if len(one) < 130 and '\n' not in one: return one
    return '{\n' + ''.join(t + '    ' + b + ',\n' for b in body) + t + '}'


def cue(name, cut='UnitMove_LodCutoff'):
    return f"=Sound {{ Bank = 'ChthonHive', Cue = '{name}', LodCutoff = '{cut}' }}"


def melee(label, dmg, rng, rof, clip, hit, sound, radius=0, **k):
    w = dict(Label=label, DisplayName=k.pop('name', label), Damage=dmg, DamageRadius=radius, MaxRadius=rng, RateOfFire=rof, NPClip=clip, NPHit=hit, Audio={'Fire': cue(sound, 'Weapon_LodCutoff')},
             SlavedToBody=True, SlavedToBodyArcRange=55, FiringTolerance=60, Turreted=False)
    w.update(k)
    return w


def lob(label, proj, dmg, radius, rng, rof, bones, speed, drop, sound, **k):
    w = dict(Label=label, DisplayName=k.pop('name', label), Damage=dmg, DamageRadius=radius, MaxRadius=rng, RateOfFire=rof, NPBones=bones, NPSpeed=speed, NPDrop=drop,
             Audio={'Fire': cue(sound, 'Weapon_LodCutoff')}, ProjectileId=f'{P}/projectiles/{proj}/{proj}_proj.bp', MuzzleVelocity=speed, FiringTolerance=180, Turreted=False)
    w.update(k)
    return w


def pounce(dmg, rng, mn, every, clip, hit, sound, **k):
    """Jumps on what is a few steps away and lands biting."""
    w = dict(Label='Pounce', DisplayName=k.pop('name', 'Pounce'), Damage=dmg, DamageRadius=k.pop('radius', 0), MaxRadius=rng, RateOfFire=round(1 / every, 4), NPClip=clip, NPHit=hit, Audio={'Fire': cue(sound, 'Weapon_LodCutoff')},
             FiringTolerance=180, Turreted=False, min=mn, prio=SOFT)
    w.update(k)
    return w


LAND = {'Land': 'Land|Water|Seabed', 'Water': 'Land|Water|Seabed'}
ALLT = {'Land': 'Land|Water|Seabed|Air', 'Water': 'Land|Water|Seabed|Air'}
SOFT = ['MOBILE - COMMAND', 'STRUCTURE * DEFENSE', 'ALLUNITS']
HARD = ['STRUCTURE * DEFENSE', 'MOBILE', 'ALLUNITS']
FAR = ['STRUCTURE * DEFENSE', 'STRUCTURE * SHIELD', 'STRUCTURE - WALL', 'MOBILE * EXPERIMENTAL', 'ALLUNITS']
PLANES = ['AIR MOBILE BOMBER', 'AIR MOBILE GROUNDATTACK', 'AIR MOBILE TRANSPORTATION', 'AIR MOBILE', 'ALLUNITS']

U = {}
U['CHL0103'] = dict(name='Slagtail', desc='Slag Thrower', tier=1, icon='icon_land1_artillery', hp=230, mass=55, speed=3.2, turn=140, accel=5, vision=22, scale=.42, size=(.75, .8, 1.0), walk=3.4, feet=('Front_L_Claw', 'Rear_R_Claw'),
    voice='Slagtail', call='Skitter_Call', death='Skitter_Death', move='Swarm_Loop', cats=['INDIRECTFIRE'], abilities=['Fires over its own', 'Burning ground'],
    weapons=[lob('Slag', 'CHSlag', 46, 1.5, 22, .42, ['Muzzle'], 15, 9, 'Slagtail_Spit', name='Slag', NPClip='spit', NPHit=.42, NPClipTime=.8, NPSpread=.5, NPMuzzle='slag_flash', NPMuzzleScale=.3, prio=SOFT, cat='Artillery')])
BORER = dict(name='Borer', desc='Planter and Devourer', tier=1, icon='icon_land1_engineer', hp=340, mass=60, speed=2.9, turn=120, accel=4, vision=20, scale=.37, size=(.8, .6, 1.3), walk=2.6, feet=('Stub1_L', 'Stub5_R'),
    call='Borer_Call', death='Borer_Death', move='Swarm_Loop', cats=['AMPHIBIOUS', 'CAPTURE', 'CONSTRUCTION', 'ENGINEER', 'PATROLHELPER', 'RECLAIM', 'REPAIR', 'SHOWQUEUE'], builds=['BUILTBYTIER1ENGINEER CHTHON'], power=5, extra={'Devour': 'Borer_Devour'}, abilities=['Plants the hive', 'Devours wrecks', 'Gives birth to Skitters'],
    weapons=[melee('Maw', 24, 2.8, .7, 'bite', .3, 'Borer_Devour', name='Maw', NPClipTime=.75, prio=SOFT)])
U['CHL0105'] = BORER
# the same creature, older: what it plants and how fast is what changes
U['CHL0208'] = dict(BORER, name='Elder Borer', tier=2, icon='icon_land2_engineer', hp=620, mass=130, speed=3.0, vision=22, scale=.47, size=(1.0, .75, 1.6), walk=2.2, builds=['BUILTBYTIER2ENGINEER CHTHON'], power=13, body='CHL0105', time=650, energy=650,
    abilities=['Plants the hive, up to T2', 'Devours wrecks', 'Gives birth to Lurchers'])
U['CHL0309'] = dict(BORER, name='Great Borer', tier=3, icon='icon_land3_engineer', hp=1300, mass=312, speed=2.8, vision=24, scale=.60, size=(1.25, .95, 2.0), walk=1.7, builds=['BUILTBYTIER3ENGINEER CHTHON'], power=32.5, body='CHL0105', time=1560, energy=1560,
    abilities=['Plants the hive, up to T4', 'Devours wrecks', 'Gives birth to Rambacks'])
U['CHL0102'] = dict(name='Mote', desc='Watcher', tier=1, icon='icon_land1_intel', hp=75, mass=12, speed=5.6, turn=240, accel=9, vision=26, scale=.27, size=(.7, .6, .8), walk=3.2, feet=(),
    call='Mote_Call', death='Mote_Death', move='Swarm_Loop', cats=['SCOUT', 'INTELLIGENCE', 'OVERLAYRADAR'], abilities=['Radar', 'Leaves eyes where it passes'], radar=36, weapons=[])
U['CHL0104'] = dict(name='Vaulter', desc='Leaping Jaws', tier=1, icon='icon_land1_antiair', hp=110, mass=24, speed=3.6, turn=200, accel=8, vision=24, scale=.28, size=(.6, .6, .85), walk=2.9, feet=('Front_L_Claw', 'Spring_R_Claw'),
    call='Vaulter_Call', death='Vaulter_Death', move='Swarm_Loop', cats=['ANTIAIR', 'OVERLAYANTIAIR'], extra={'Leap': 'Vaulter_Leap', 'Bite': 'Vaulter_Bite'}, abilities=['Leaps at aircraft', 'One leap, one life'],
    weapons=[dict(Label='Leap', DisplayName='Leaping bite', Damage=180, DamageRadius=0, MaxRadius=28, RateOfFire=1, FiringTolerance=180, Turreted=False, cat='Anti Air', cannot_ground=True, caps={'Land': 'Air', 'Water': 'Air'},
                  prio=['AIR MOBILE BOMBER', 'AIR MOBILE GROUNDATTACK', 'AIR MOBILE TRANSPORTATION', 'AIR MOBILE', 'ALLUNITS'])])
U['CHL0201'] = dict(name='Lurcher', desc='Hunting Beast', tier=2, icon='icon_bot2_directfire', hp=850, mass=255, speed=6.2, turn=220, accel=10, vision=26, scale=.46, size=(.7, .9, 1.4), walk=1.9, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Lurcher_Call', death='Lurcher_Death', move='Swarm_Loop', cats=['DIRECTFIRE', 'ANTIAIR'], abilities=['Shoots on the run', 'Feasts on what it kills'],
    weapons=[lob('Quills', 'CHQuill', 13, 0, 14, 1.25, ['Quill_L', 'Quill_R'], 38, 0, 'Lurcher_Quill', name='Quills', NPShots=4, NPGap=.1, NPSpread=.35, prio=SOFT, cat='Direct Fire', caps=ALLT),
             melee('Jaws', 130, 3, .9, 'bite', .24, 'Lurcher_Bite', name='Jaws', NPClipTime=.45, SlavedToBody=False, prio=SOFT),
             pounce(140, 10, 3.6, 6, 'bite', .1, 'Lurcher_Bite', NPHeight=1.6)])
U['CHL0202'] = dict(name='Ramback', desc='Ram', tier=2, icon='icon_land2_directfire', hp=2500, mass=430, speed=2.9, turn=80, accel=3, vision=24, scale=.52, size=(1.2, 1.1, 1.8), walk=2.3, feet=('Front_L_Claw', 'Front_R_Claw', 'Rear_L_Claw', 'Rear_R_Claw'),
    call='Ramback_Call', death='Ramback_Death', move='Heavy_Loop', cats=['DIRECTFIRE'], extra={'Charge': 'Ramback_Charge', 'Impact': 'Ramback_Gore'}, abilities=['Charges and throws units aside', 'Armoured front'],
    weapons=[melee('Horns', 230, 3.6, .62, 'gore', .42, 'Ramback_Gore', radius=1.6, name='Horns', NPClipTime=.8, NPSparks=.7, prio=HARD),
             lob('Vents', 'CHVent', 32, .8, 18, .7, ['Muzzle_L', 'Muzzle_R'], 22, 2.5, 'Ramback_Vent', name='Vents', NPShots=2, NPGap=.25, NPSpread=.5, NPMuzzle='slag_flash', NPMuzzleScale=.22, prio=SOFT, cat='Direct Fire')])
U['CHL0203'] = dict(name='Cinder Tick', desc='Living Bomb', tier=2, icon='icon_land2_bomb', hp=950, mass=150, speed=4.3, turn=170, accel=7, vision=22, scale=.46, size=(.9, .9, 1.1), walk=2.0, feet=('Front_L_Claw', 'Rear_L_Claw'),
    call='Tick_Call', death=None, move='Swarm_Loop', cats=['DIRECTFIRE', 'BOMB'], extra={'Fuse': 'Tick_Fuse', 'Burst': 'Tick_Burst'}, abilities=['Bursts', 'Leaves fungus that infects'],
    weapons=[melee('Fuse', 1000, 3.4, .5, None, 0, 'Tick_Fuse', radius=3.6, name='Burst', SlavedToBody=False, prio=HARD)])
U['CHL0206'] = dict(name='Shepherd', desc='Mender', tier=2, icon='icon_land2_shield', hp=750, mass=260, speed=3.6, turn=140, accel=5, vision=26, scale=.55, size=(1.1, 1.5, 1.1), walk=1.0, feet=(), hover=True,
    call='Shepherd_Call', death='Shepherd_Death', move='Float_Loop', cats=['SUPPORT'], extra={'Mend': 'Shepherd_Mend'}, abilities=['Regeneration field, allies too'], weapons=[])
U['CHL0207'] = dict(name='Veilcap', desc='Walking Grove', tier=2, icon='icon_land2_counterintel', hp=1200, mass=260, speed=3.0, turn=110, accel=4, vision=22, scale=.52, size=(1.0, 1.4, 1.2), walk=3.0, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Veilcap_Call', death='Veilcap_Death', move='Heavy_Loop', cats=['SUPPORT', 'COUNTERINTELLIGENCE'], extra={'Puff': 'Veilcap_Puff'}, abilities=['Hides its herd until it fights, allies too'], weapons=[])
U['CHL0303'] = dict(name='Mantle', desc='Elite Ambusher', tier=3, icon='icon_bot3_directfire', hp=3200, mass=880, speed=4.4, turn=200, accel=9, vision=26, scale=.56, size=(1.2, 1.7, 1.4), walk=2.5, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Mantle_Call', death='Mantle_Death', move='Swarm_Loop', cats=['DIRECTFIRE'], extra={'Hide': 'Mantle_Hide', 'Emerge': 'Mantle_Emerge'}, abilities=['Hides when it stands still', 'First strike'],
    weapons=[melee('Scythes', 380, 4.2, 1.0, 'slash', .27, 'Mantle_Slash', radius=1.7, name='Scythes', NPClipTime=.6, NPSparks=.8, prio=SOFT),
             pounce(300, 13, 5, 7, 'slash', .05, 'Mantle_Slash', radius=1.7, NPHeight=2.2, NPSparks=.8)])
U['CHL0304'] = dict(name='Kiln Weaver', desc='Spore Mortar', tier=3, icon='icon_land3_artillery', hp=2300, mass=640, speed=2.3, turn=90, accel=3, vision=26, scale=.60, size=(1.4, 1.9, 1.5), walk=2.0, feet=('First_L_Claw', 'Third_R_Claw'),
    call='Kiln_Call', death='Kiln_Death', move='Heavy_Loop', cats=['INDIRECTFIRE', 'ARTILLERY'], abilities=['Seeds fungal ground', 'Heals its own on it'],
    weapons=[lob('Kilns', 'CHKiln', 190, 2.6, 42, .14, ['Muzzle1', 'Muzzle2', 'Muzzle3'], 13, 11, 'Kiln_Launch', name='Kilns', NPClip='fire', NPHit=.2, NPClipTime=1.3, NPShots=3, NPGap=.17, NPSpread=2.6, NPMuzzle='kiln', NPMuzzleScale=.8, min=10, prio=HARD, cat='Artillery')])
U['CHL0305'] = dict(name='Basilisk', desc='Elite Spitter', tier=3, icon='icon_land3_directfire', hp=7800, mass=1650, speed=2.6, turn=80, accel=3, vision=30, scale=.64, size=(1.6, 2.0, 2.6), walk=2.6, feet=('Front_L_Claw', 'Mid_R_Claw', 'Rear_L_Claw'),
    call='Basilisk_Call', death='Basilisk_Death', move='Heavy_Loop', cats=['DIRECTFIRE'], abilities=['Acid turns units to stone', 'Infects', 'Bites up close'],
    weapons=[lob('Acid', 'CHAcid', 400, 2.0, 29, .42, ['Muzzle'], 21, 7, 'Basilisk_Spit', name='Acid', NPClip='spit', NPHit=.44, NPClipTime=.92, NPSpread=.4, NPMuzzle='acid_flash', NPMuzzleScale=.6, SlavedToBody=True, SlavedToBodyArcRange=70, prio=HARD, cat='Direct Fire'),
             melee('Jaws', 520, 4.6, .5, 'bite', .27, 'Lurcher_Bite', radius=1.2, name='Jaws', NPClipTime=.6, NPSparks=.9, prio=SOFT)])
U['CHL0401'] = dict(name='The Warden', desc='Experimental Guardian', tier=4, icon='icon_experimental_generic', hp=95000, mass=23000, time=27500, energy=290000, root=16, regen=60, scan=[60, 90], builders=['BUILTBYTIER3ENGINEER', 'BUILTBYTIER3COMMANDER', 'NEEDMOBILEBUILD', 'DRAGBUILD', 'LOWSELECTPRIO', 'SNIPEMODE'], speed=2.2, turn=50, accel=2, vision=44, scale=1.25, size=(3.4, 4.0, 6.5), walk=1.35, feet=('First_L_Claw', 'Second_R_Claw', 'L4_L_Claw', 'L6_R_Claw'),
    call='Warden_Roar', death='Warden_Death', move='Heavy_Loop', cats=['DIRECTFIRE', 'EXPERIMENTAL'], extra={'Roar': 'Warden_Roar', 'Step': 'Warden_Step'}, abilities=['Armoured front', 'Throws burning rock far away', 'Its roar drives the hive'],
    weapons=[melee('Drills', 2800, 13, .75, 'strike', .42, 'Warden_Strike', radius=3.4, name='Drills', NPClipTime=1.0, NPSparks=2, prio=HARD, SlavedToBodyArcRange=70),
             lob('Furnace', 'CHSpew', 760, 2.6, 38, .4, ['Muzzle'], 26, 8, 'Warden_Spew', name='Furnace', NPShots=3, NPGap=.3, NPSpread=1.4, NPMuzzle='slag_flash', NPMuzzleScale=1.3, prio=HARD, cat='Direct Fire'),
             lob('Meteor', 'CHMeteor', 950, 4.5, 72, .125, ['Seg2', 'Seg3', 'Seg4'], 17, 12, 'Kiln_Launch', name='Meteors', NPShots=3, NPGap=.45, NPSpread=2.4, NPMuzzle='kiln', NPMuzzleScale=2.2, min=20, prio=FAR, cat='Artillery')])
U['CHL0402'] = dict(name='Broodmother', desc='Experimental Nursery', tier=4, icon='icon_experimental_generic', hp=80000, mass=23000, time=26500, energy=275000, root=16, regen=60, builders=['BUILTBYTIER3ENGINEER', 'BUILTBYTIER3COMMANDER', 'NEEDMOBILEBUILD', 'DRAGBUILD', 'LOWSELECTPRIO', 'SNIPEMODE'], speed=1.9, turn=45, accel=2, vision=44, scale=.80, size=(3.6, 4.2, 6.4), walk=1.25, feet=('Front_L_Claw', 'Mid_R_Claw', 'Rear_L_Claw'),
    call='Broodmother_Call', death='Broodmother_Death', move='Heavy_Loop', cats=['INDIRECTFIRE', 'ARTILLERY', 'EXPERIMENTAL', 'SUPPORT'], extra={'Birth': 'Pit_Birth', 'Mend': 'Shepherd_Mend', 'Step': 'Warden_Step', 'Devour': 'Borer_Devour'},
    abilities=['Gives birth as it fights', 'Throws sacs that hatch', 'Heals the hive around it', 'Eats wrecks'],
    weapons=[lob('Sacs', 'CHSac', 800, 4.2, 64, .2, ['Vent'], 16, 12, 'Kiln_Launch', name='Birth sacs', NPClip='throw', NPHit=.62, NPClipTime=1.2, NPShots=3, NPGap=.3, NPSpread=2.2, NPMuzzle='kiln', NPMuzzleScale=2, min=14, prio=HARD, cat='Artillery'),
             lob('Bile', 'CHAcid', 320, 2.2, 34, .6, ['Mouth'], 25, 7, 'Basilisk_Spit', name='Bile', NPShots=3, NPGap=.22, NPSpread=1.0, NPMuzzle='acid_flash', NPMuzzleScale=.9, prio=SOFT, cat='Direct Fire'),
             melee('Mill', 1900, 8, .6, 'bite', .56, 'Warden_Strike', radius=2.8, name='Mill', NPClipTime=1.1, NPSparks=1.6, prio=HARD, SlavedToBodyArcRange=70)])
U['CHL0204'] = dict(name='Droner', desc='Gnat Cloud', tier=2, icon='icon_land2_antiair', hp=1050, mass=170, speed=2.9, turn=100, accel=4, vision=26, scale=.42, size=(1.0, 1.4, 1.5), walk=2.1, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Droner_Call', death='Droner_Death', move='Drone_Loop', cats=['ANTIAIR', 'OVERLAYANTIAIR'], abilities=['Its gnats hurt whatever flies through them'],
    weapons=[dict(lob('Gnats', 'CHGnats', 60, 3.6, 40, .45, ['Swarm'], 40, 0, 'Droner_Swarm', name='Gnats', NPClip='swarm', NPHit=.25, NPClipTime=.8, NPHoming=200, NPSpread=.8, CannotAttackGround=True, prio=PLANES, cat='Anti Air', caps={'Land': 'Air', 'Water': 'Air'}))])

# -- v3: in every tier, something that shoots from afar -------------------------------
U['CHL0106'] = dict(name='Bristle', desc='Quill Thrower', tier=1, icon='icon_land1_directfire', hp=315, mass=56, speed=3.3, turn=150, accel=5, vision=20, scale=.42, size=(.7, .75, 1.0), walk=2.6, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Bristle_Call', death='Skitter_Death', move='Swarm_Loop', cats=['DIRECTFIRE'], extra={'Burst': 'Bristle_Burst'}, abilities=['Shoots from afar', 'Bristles when it is cornered'],
    weapons=[lob('Quills', 'CHQuill', 9, 0, 18, 1.0, ['Muzzle'], 34, 0, 'Lurcher_Quill', name='Quills', NPClip='spit', NPHit=.15, NPClipTime=.5, NPShots=3, NPGap=.1, NPSpread=.30, prio=SOFT, cat='Direct Fire')])
U['CHL0205'] = dict(name='Brazier', desc='Furnace Tank', tier=2, icon='icon_land2_directfire', hp=1850, mass=260, speed=2.9, turn=100, accel=4, vision=24, scale=.44, size=(1.0, 1.0, 1.4), walk=2.4, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Brazier_Call', death='Ramback_Death', move='Heavy_Loop', cats=['DIRECTFIRE'], abilities=['Shoots from afar', 'Fires faster as it heats up'],
    weapons=[dict(lob('Furnace', 'CHEmber', 60, .9, 23, 10 / 12, ['Muzzle'], 30, 3, 'Brazier_Shot', name='Furnace', NPClip='fire', NPHit=.05, NPClipTime=.42, NPSpread=.25, NPMuzzle='slag_flash', NPMuzzleScale=.35, prio=SOFT, cat='Direct Fire'),
                  Turreted=True, TurretBoneYaw='Yaw', TurretBonePitch='Pitch', TurretBoneMuzzle='Muzzle', TurretDualManipulators=False, TurretPitch=0, TurretPitchRange=35, TurretPitchSpeed=70, TurretYaw=0, TurretYawRange=180, TurretYawSpeed=110, FiringTolerance=6)])
U['CHL0209'] = dict(name='Stinger', desc='Hornet Carrier', tier=2, icon='icon_land2_missile', hp=780, mass=190, energy=1350, time=880, speed=2.9, turn=120, accel=4, vision=20, scale=.46, size=(.9, 1.3, 1.3), walk=2.8, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Stinger_Call', death='Droner_Death', move='Drone_Loop', cats=['INDIRECTFIRE', 'SHOWATTACKRETICLE'], abilities=['Homing hornets', 'What is left of a swarm goes for the next one'],
    weapons=[lob('Hornets', 'CHHornet', 140, 0, 65, 1 / 7, ['Muzzle1', 'Muzzle2', 'Muzzle3'], 15, 0, 'Hornet_Launch', name='Hornets', NPClip='fire', NPHit=.28, NPClipTime=.8, NPShots=3, NPGap=.2, NPSpread=.4, min=12, prio=FAR, cat='Missile')])
U['CHL0306'] = dict(name='Impaler', desc='Bone Thrower', tier=3, icon='icon_bot3_armored', hp=6700, mass=1200, energy=12800, time=4600, speed=2.3, turn=100, accel=3, vision=28, scale=.50, size=(1.5, 1.9, 1.8), walk=2.3, feet=('Front_L_Claw', 'Mid_R_Claw', 'Rear_L_Claw'),
    call='Impaler_Call', death='Kiln_Death', move='Heavy_Loop', cats=['DIRECTFIRE', 'BOT'], abilities=['Its bones go through one and into the next', 'Bone collar'],
    weapons=[lob('Bones', 'CHPike', 560, 0, 34, 1 / 1.8, ['Muzzle_L', 'Muzzle_R'], 55, 0, 'Impaler_Shot', name='Bones', NPSides=True, NPClip='fire', NPHit=.24, NPClipTime=1.2, NPMuzzle='spit_dust', NPMuzzleScale=.7, SlavedToBody=True, SlavedToBodyArcRange=70, prio=HARD, cat='Direct Fire')])
U['CHL0307'] = dict(name='Lancet', desc='Sniper', tier=3, icon='icon_bot3_sniper', hp=620, mass=760, energy=26000, time=5200, speed=2.3, turn=130, accel=4, vision=28, scale=.46, size=(.9, 1.1, 1.4), walk=2.7, feet=(),
    call='Lancet_Call', death='Mote_Death', move='Swarm_Loop', cats=['DIRECTFIRE', 'SNIPER', 'BOT'], extra={'Hide': 'Mantle_Hide'}, abilities=['Sniper', 'Marks its prey', 'Hides when it stands still'],
    weapons=[lob('Needle', 'CHNeedle', 760, 0, 62, 1 / 5.5, ['Muzzle'], 95, 0, 'Lancet_Shot', name='Needle', NPClip='fire', NPHit=.15, NPClipTime=.85, NPMuzzle='acid_flash', NPMuzzleScale=.35, SlavedToBody=True, SlavedToBodyArcRange=20, prio=['MOBILE EXPERIMENTAL', 'MOBILE TECH3', 'STRUCTURE DEFENSE', 'MOBILE TECH2', 'MOBILE', 'ALLUNITS'], cat='Direct Fire')])
U['CHL0308'] = dict(name='Stormcoil', desc='Living Lightning', tier=3, icon='icon_land3_antiair', hp=1950, mass=640, energy=8000, time=3200, speed=3.5, turn=130, accel=5, vision=28, scale=.46, size=(1.2, 1.3, 1.6), walk=2.7, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Storm_Call', death='Basilisk_Death', move='Swarm_Loop', cats=['ANTIAIR', 'OVERLAYANTIAIR', 'OVERLAYDIRECTFIRE', 'WEAKDIRECTFIRE'], extra={'Bolt': 'Storm_Bolt'}, abilities=['Its rods stick to aircraft', 'Its lightning jumps from one to the next'],
    weapons=[dict(lob('Rods', 'CHRod', 70, 0, 62, .3125, ['Quiver'], 46, 0, 'Barb_Shot', name='Rods', NPShots=3, NPGap=.12, NPHoming=260, NPSpread=.4, CannotAttackGround=True, prio=PLANES, cat='Anti Air', caps={'Land': 'Air', 'Water': 'Air'})),
             dict(Label='Storm', DisplayName='Lightning', Damage=165, DamageRadius=0, MaxRadius=60, RateOfFire=1, FiringTolerance=180, Turreted=False, cat='Anti Air', cannot_ground=True, caps={'Land': 'Air', 'Water': 'Air'}, prio=PLANES),
             dict(Label='Arc', DisplayName='Arc', Damage=75, DamageRadius=0, MaxRadius=27, RateOfFire=.5, FiringTolerance=180, Turreted=False, prio=SOFT)])
U['CHL0310'] = dict(name='Parasol', desc='Walking Shield', tier=3, icon='icon_land3_shield', hp=900, mass=720, energy=6600, time=3600, speed=3.4, turn=120, accel=4, vision=22, scale=.48, size=(1.3, 1.9, 1.3), walk=3.0, feet=('Front_L_Claw', 'Rear_R_Claw'),
    call='Veilcap_Call', death='Veilcap_Death', move='Heavy_Loop', cats=['SUPPORT', 'SHIELD', 'DEFENSE', 'OVERLAYDEFENSE'], extra={'Puff': 'Veilcap_Puff', 'Wilt': 'Veilcap_Death'}, abilities=['Its cloud takes the damage, and walks with it'], upkeep=175, weapons=[])
U['CHL0403'] = dict(name='Siegemaw', desc='Experimental Siege Beast', tier=4, icon='icon_experimental_generic', hp=56000, mass=24000, time=29000, energy=310000, root=16, regen=45, scan=[60, 90], builders=['BUILTBYTIER3ENGINEER', 'BUILTBYTIER3COMMANDER', 'NEEDMOBILEBUILD', 'DRAGBUILD', 'LOWSELECTPRIO', 'SNIPEMODE', 'SHOWATTACKRETICLE'], speed=1.9, turn=45, accel=2, vision=44, scale=.86, size=(3.6, 3.6, 5.0), walk=1.3, feet=('Front_L_Claw', 'Mid_R_Claw', 'Rear_L_Claw'),
    call='Siege_Call', death='Warden_Death', move='Heavy_Loop', cats=['INDIRECTFIRE', 'ARTILLERY', 'EXPERIMENTAL'], extra={'Plant': 'Siege_Plant', 'Step': 'Warden_Step'}, abilities=['Plants itself to shoot', 'Harder while it is planted', 'Cannot walk and shoot far'],
    weapons=[lob('Mortar', 'CHMaw', 2700, 5, 120, 1 / 5.6, ['Muzzle'], 24, 12, 'Siege_Shot', name='Mortar', NPShots=3, NPGap=.45, NPSpread=4.5, NPMuzzle='kiln', NPMuzzleScale=3, min=26, prio=FAR, cat='Artillery'),
             lob('Spit', 'CHSpew', 420, 2.4, 34, .7, ['Mouth'], 24, 8, 'Warden_Spew', name='Slag', NPClip='spew', NPHit=.36, NPClipTime=.8, NPSpread=.8, NPMuzzle='slag_flash', NPMuzzleScale=1, prio=SOFT, cat='Direct Fire')])

EXPFX = {1: .9, 2: 1.3, 3: 1.8, 4: 4.5}
LODS = {1: (110, 215), 2: (130, 240), 3: (150, 270), 4: (260, 500)}
HEAD = {
    'CHL0103': 'throws molten slag over the heads of the others. What it becomes is the Basilisk.',
    'CHL0105': 'eats wrecks, and what it eats comes out alive.',
    'CHL0102': 'an eye on legs. Where it passes it leaves small eyes that go on watching for a moment.',
    'CHL0104': 'a flea with a trap for a mouth: it jumps on the planes.',
    'CHL0201': 'the hound: very fast, shoots quills on the run and bites.',
    'CHL0202': 'the tank. It charges, and throws aside what it hits.',
    'CHL0203': 'runs up and bursts, and leaves infectious fungus where it did.',
    'CHL0206': 'floats behind the others and mends them: a field instead of a shield.',
    'CHL0207': 'a grove on legs. Its spores hide everything around it until it fights.',
    'CHL0303': 'folds up under its cloak and waits. The first cut is the worst.',
    'CHL0304': 'a walking kiln: three mortars whose shells seed the ground with fungus.',
    'CHL0305': 'the Slagtail, grown up: its acid slows, turns to stone and infects.',
    'CHL0401': 'the guardian of the Core, and the ram of the hive.',
    'CHL0402': 'a nursery on legs. She stays behind, and what she throws hatches.',
    'CHL0204': 'an ox that carries a hive. Its gnats fill a piece of sky.',
    'CHL0208': 'a Borer that has eaten well.',
    'CHL0309': 'the oldest of the Borers: it plants the largest.',
    'CHL0106': 'a porcupine. It keeps its distance, and whoever comes too close is sorry.',
    'CHL0205': 'a tortoise with a furnace on its back. The longer it burns, the faster it shoots.',
    'CHL0209': 'carries a nest of hornets. None of them is wasted: they go from the dead to the living.',
    'CHL0306': 'a mantis with guts for arms. It grows bones on its back, and throws them.',
    'CHL0307': 'a needle on stilts. What it marks, all of them see, and every needle hurts more.',
    'CHL0308': 'an electric ray. First it plants rods on the planes, and then the lightning knows the way.',
    'CHL0310': 'a mushroom that got up. What walks under it is not hurt: its cloud is.',
    'CHL0403': 'a mortar with legs. It digs its claws in, and there is no safe place in a hundred steps.',
}


def unit(i, u):
    b_ = u.get('body', i)
    d = f'{P}/units/{b_}/{b_}'
    t = u['tier']
    A = {'UISelection': cue(u['call']), 'Born': cue('Hatch'), 'AmbientMove': cue(u['move'])}
    if u['death']: A['Killed'] = cue(u['death'])
    for k, v in u.get('extra', {}).items(): A[k] = cue(v)
    ws = []
    for w in u['weapons']:
        w = dict(w)
        prio, cat, caps, mn = w.pop('prio'), w.pop('cat', 'Direct Fire'), w.pop('caps', LAND), w.pop('min', 0)
        w = {k: v for k, v in w.items() if v is not None}
        ind = cat in ('Artillery', 'Missile')
        if w.pop('cannot_ground', False): w['CannotAttackGround'] = True
        w.update(AboveWaterTargetsOnly=cat not in ('Anti Air', 'Anti Navy', 'Defense'), DamageType='Normal', FireTargetLayerCapsTable=caps, MinRadius=mn, RangeCategory='UWRC_IndirectFire' if ind else 'UWRC_AntiAir' if cat == 'Anti Air' else 'UWRC_AntiNavy' if cat == 'Anti Navy' else 'UWRC_Countermeasure' if cat == 'Defense' else 'UWRC_DirectFire',
                 BallisticArc='RULEUBA_None', TargetPriorities=prio, TargetRestrictDisallow=w.get('TargetRestrictDisallow', 'UNTARGETABLE'), TargetCheckInterval=.4, WeaponCategory=cat)
        ws.append(dict(sorted((a, b) for a, b in w.items() if b is not None)))
    ws += u.get('raw', [])
    cats = sorted(set(['CHTHON', u.get('realm', 'LAND'), 'MOBILE', 'RECLAIMABLE', 'SELECTABLE', 'VISIBLETORECON'] + (['EXPERIMENTAL'] if t == 4 else [f'TECH{t}'])
                      + (['OVERLAYDIRECTFIRE'] if 'DIRECTFIRE' in u['cats'] else []) + (['OVERLAYINDIRECTFIRE'] if 'INDIRECTFIRE' in u['cats'] else []) + (['HOVER'] if u.get('hover') else []) + u['cats'] + u.get('builders', [])))
    mesh = lambda lod, cut: {'LODCutoff': cut, 'ShaderName': 'Unit', **({'MeshName': f'{d}_lod{lod}.scm'} if lod or b_ != i else {}), 'AlbedoName': f'{d}_albedo.dds', 'NormalsName': f'{d}_normalsts.dds', 'SpecularName': f'{d}_specteam.dds'}
    near, far = LODS[t]
    disp = {'Abilities': u['abilities'],
            'AnimationWalk': f'{d}_awalk.sca', 'AnimationWalkRate': u['walk'],
            'AnimationDeath': [{'Animation': f'{d}_adeath.sca', 'AnimationRateMax': 1.4 if t < 3 else 1.1, 'AnimationRateMin': 1 if t < 3 else .9, 'Weight': 100}],
            'Mesh': {'IconFadeInZoom': 130 if t < 4 else 300, 'LODs': [mesh(0, near), mesh(1, far)]},
            'UniformScale': u['scale'], **({'NPBody': b_} if b_ != i else {})}
    if u['feet']:
        disp['MovementEffects'] = {'Land': {'Effects': [{'Bones': list(u['feet']), 'Type': 'GroundKickup01' if t < 4 else 'GroundKickup03'}]}}
    sx, sy, sz = u['size']
    m = u['mass']
    walks = 'RULEUMT_Hover' if u.get('hover') else 'RULEUMT_Amphibious' if 'AMPHIBIOUS' in u['cats'] else 'RULEUMT_Land'
    caps = ['Attack', 'Guard', 'Move', 'Patrol', 'RetaliateToggle', 'Stop'] + (['CallTransport'] if u['tier'] < 4 else []) + (['Capture', 'Pause', 'Reclaim', 'Repair'] if u.get('builds') else [])
    eco = {'BuildRate': u['power'], 'BuildableCategory': u['builds'], 'MaxBuildDistance': 5, 'StorageMass': 10, 'StorageEnergy': 0} if u.get('builds') else {}
    phys = {'MaxAcceleration': u['accel'], 'MaxBrake': u['accel'], 'MaxSpeed': u['speed'], 'MaxSpeedReverse': 0, 'MaxSteerForce': 10, 'MotionType': walks, 'TurnRadius': 0, 'TurnRate': u['turn']}
    if u.get('hover'): phys['Elevation'] = .25
    if u.get('builders'):
        phys.update({'BuildOnLayerCaps': {'LAYER_Air': False, 'LAYER_Land': True, 'LAYER_Orbit': False, 'LAYER_Seabed': False, 'LAYER_Sub': False, 'LAYER_Water': False}, 'SkirtOffsetX': -1.5, 'SkirtOffsetZ': -1.5, 'SkirtSizeX': 6, 'SkirtSizeZ': 6})
    bp = {
        'Description': u['desc'], 'Audio': A, **({'AI': {'GuardScanRadius': u['scan'][0], 'GuardReturnRadius': u['scan'][1]}} if u.get('scan') else {}), 'AverageDensity': 90 if t < 3 else 160, 'Categories': cats,
        'Defense': {'ArmorType': 'Experimental' if t == 4 else 'Normal', 'Health': u['hp'], 'MaxHealth': u['hp'], 'SurfaceThreatLevel': round(m / 12), 'RegenRate': u.get('regen', [0, 0, 2, 6, 40][t])},
        'Display': disp,
        'Economy': {**({'MaintenanceConsumptionPerSecondEnergy': u['upkeep']} if u.get('upkeep') else {}), 'BuildCostEnergy': u.get('energy', m * (5 if t < 3 else 9)), 'BuildCostMass': m, 'BuildTime': u.get('time', m * (5 if t < 3 else 5.5)), **eco},
        'General': {'CommandCaps': {f'RULEUCC_{c}': True for c in sorted(caps)}, 'FactionName': 'Chthon', 'Icon': 'amph' if u.get('builds') else 'land', 'UnitName': u['name'], **({'ConstructionBar': True, 'BuildBones': {'BuildEffectBones': ['Drill']}} if u.get('builds') else {}), **({'FractionThreshold': .4} if t == 4 else {})},
        'Intel': {'VisionRadius': u['vision'], **({'RadarRadius': u['radar']} if u.get('radar') else {})},
        **({'NPRoot': u['root'], 'BuildIconSortPriority': 20} if u.get('root') else {}),
        'LifeBarHeight': .075 if t < 4 else .2, 'LifeBarOffset': [0, .35, .6, .85, 2.6][t], 'LifeBarSize': [0, .8, 1.2, 1.6, 5][t],
        'Physics': phys,
        'SelectionSizeX': round(sx * .8, 2), 'SelectionSizeZ': round(sz * .7, 2), 'SelectionThickness': [0, .6, .5, .45, .2][t],
        'SizeX': sx, 'SizeY': sy, 'SizeZ': sz,
        'StrategicIconName': u['icon'], 'StrategicIconSortPriority': 200 - t * 25,
        'Weapon': ws,
        'Wreckage': {'Blueprint': '/props/DefaultWreckage/DefaultWreckage_prop.bp', 'EnergyMult': 0, 'HealthMult': .9, 'MassMult': .6 if t < 4 else .5, 'ReclaimTimeMultiplier': 1, 'WreckageLayers': {'Land': True}},
    }
    if u.get('shape'): u['shape'](bp, u)          # what flies and what swims: chthon_sky.py, chthon_sea.py
    os.makedirs(f'{M}/units/{i}', exist_ok=True)
    open(f'{M}/units/{i}/{i}_unit.bp', 'w').write(f'-- {u["name"]}: {u.get("head") or HEAD[i]}\nUnitBlueprint ' + lua(bp, 0) + '\n')


def proj(i, title, dmgfx, sound=None, **k):
    """More of what a blueprint can have: CATS (added), PHYS and MORE (merged), BASE (the class it comes from), ICON."""
    d = f'{M}/projectiles/{i}'
    os.makedirs(d, exist_ok=True)
    cats, phys, more, base, icon = ['CHTHON', 'PROJECTILE'] + k.pop('CATS', ['DIRECTFIRE']), k.pop('PHYS', {}), k.pop('MORE', {}), k.pop('BASE', None), k.pop('ICON', None)
    body, size = k.pop('MESH', (None, .1))
    b = f'{P}/units/{body}/{body}'
    mesh = {'Mesh': {'LODs': [{'LODCutoff': 260, 'ShaderName': 'Unit', 'MeshName': f'{b}_lod0.scm', 'AlbedoName': f'{b}_albedo.dds', 'NormalsName': f'{b}_normalsts.dds', 'SpecularName': f'{b}_specteam.dds'}]}} if body else {}
    bp = {'Audio': {'Impact': cue(sound, 'Weapon_LodCutoff')} if sound else {},
          'Categories': cats,
          'Display': {'NoGenericScorchSplats': True, 'StrategicIconSize': 1, **mesh, 'UniformScale': size},
          'General': {'Category': 'Direct Fire', 'EntityCategory': cats, 'Weapon': title},
          'NPFx': dmgfx, **k,
          'Physics': {'DestroyOnWater': True, 'InitialSpeed': 20, 'Lifetime': 8, 'VelocityAlign': True, **phys}, **more, **({'StrategicIconName': icon} if icon else {})}
    open(f'{d}/{i}_proj.bp', 'w').write('ProjectileBlueprint ' + lua(bp, 0) + '\n')
    open(f'{d}/{i}_script.lua', 'w').write(f"{i} = ClassProjectile(import('{P}/lua/{base or 'chspit.lua'}').{'Spit' if not base else i[2:]}) {{}}\n\nTypeClass = {i}\n")


proj('CHSlag', 'Slag', {'trail': ['slag_ball', 'slag_trail'], 'impact': ['slag_drops', 'slag_splash', 'slag_flash'], 'scale': .55}, 'Slag_Hit', NPGround={'kind': 'slag', 'radius': 1.4, 'seconds': 3, 'damage': 7})
proj('CHMeteor', 'Meteor', {'trail': ['slag_ball', 'slag_trail'], 'impact': ['slag_drops', 'slag_splash', 'slag_flash', 'slag_ring', 'rock', 'quake'], 'scale': 2.2}, 'Kiln_Hit', NPGround={'kind': 'slag', 'radius': 4, 'seconds': 6, 'damage': 60}, NPShake=[34, 1.4, .5], MESH=('CHX0002', .85))
proj('CHSac', 'Birth Sac', {'trail': ['acid_trail', 'slag_ball'], 'impact': ['acid_drops', 'acid_splash', 'hatch', 'acid_ring', 'gore', 'quake'], 'scale': 1.9}, 'Kiln_Hit', NPGround={'kind': 'fungus', 'radius': 4, 'seconds': 15, 'damage': 25}, NPInfect=10, NPReach=4, NPShake=[28, 1.0, .4], MESH=('CHX0002', .75))
proj('CHBlight', 'Blight', {'trail': ['acid_ball', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash', 'acid_flash', 'acid_ring', 'hatch'], 'scale': 1.0}, 'Acid_Hit', NPGround={'kind': 'fungus', 'radius': 2.6, 'seconds': 9, 'damage': 14, 'chance': .5}, NPInfect=9, NPReach=2.6)
proj('CHGnats', 'Gnats', {'trail': ['gnats'], 'impact': ['gnats_burst'], 'scale': 1.0}, None, NPCloud={'radius': 3.8, 'seconds': 4.5, 'damage': 34})
proj('CHQuill', 'Quill', {'trail': [], 'tail': 'quill', 'impact': ['gore_drops'], 'scale': .35})
proj('CHVent', 'Vent', {'trail': ['slag_ball'], 'tail': 'vent', 'impact': ['slag_drops', 'slag_flash'], 'scale': .32}, 'Slag_Hit')
proj('CHAcid', 'Acid', {'trail': ['acid_ball', 'acid_trail'], 'impact': ['acid_drops', 'acid_splash', 'acid_flash', 'acid_ring'], 'scale': .85}, 'Acid_Hit', NPGround={'kind': 'acid', 'radius': 2.3, 'seconds': 6, 'damage': 24}, NPInfect=8, NPPetrify=2, NPReach=2.2)
proj('CHKiln', 'Spore Shell', {'trail': ['slag_ball', 'slag_trail'], 'impact': ['slag_drops', 'slag_splash', 'slag_flash', 'slag_ring', 'hatch'], 'scale': .9}, 'Kiln_Hit', NPGround={'kind': 'fungus', 'radius': 3.4, 'seconds': 18, 'damage': 12, 'chance': .5}, NPInfect=8, NPReach=2.6)
proj('CHSpew', 'Furnace', {'trail': ['slag_ball', 'slag_trail'], 'impact': ['slag_drops', 'slag_splash', 'slag_flash', 'slag_ring'], 'scale': 1.3}, 'Kiln_Hit', NPGround={'kind': 'slag', 'radius': 2.6, 'seconds': 5, 'damage': 45})

# v3
MISSILE = ['INDIRECTFIRE', 'MISSILE', 'TACTICAL', 'NOSPLASHDAMAGE']
proj('CHEmber', 'Ember', {'trail': ['slag_ball'], 'tail': 'vent', 'impact': ['slag_drops', 'slag_flash', 'slag_splash'], 'scale': .5}, 'Slag_Hit')
proj('CHHornet', 'Hornet', {'trail': ['gnats_few'], 'impact': ['gore_drops', 'slag_flash'], 'scale': .5}, 'Hornet_Hit', BASE='arsenal.lua', CATS=MISSILE, MESH=('CHX0008', .42), PHYS={'TrackTarget': False, 'TurnRate': 0, 'MaxSpeed': 22, 'Lifetime': 12}, MORE={'Defense': {'Health': 1, 'MaxHealth': 1}})
proj('CHPike', 'Lance', {'trail': [], 'tail': 'lance', 'impact': ['gore_drops', 'spit_dust'], 'scale': .6}, 'Lance_Hit', BASE='arsenal.lua', MESH=('CHX0009', .55), PHYS={'Lifetime': 2})
proj('CHNeedle', 'Needle', {'trail': [], 'tail': 'needle', 'impact': ['acid_flash', 'gore_drops', 'acid_drops'], 'scale': .5}, 'Lance_Hit', BASE='arsenal.lua', MESH=('CHX0001', .15), PHYS={'Lifetime': 2})
proj('CHRod', 'Rod', {'trail': [], 'tail': 'quill', 'impact': ['gore_drops', 'spark'], 'scale': .5}, 'Thorn_Hit', BASE='arsenal.lua', MESH=('CHX0001', .13))
proj('CHMaw', 'Maw Shell', {'trail': ['slag_ball', 'slag_trail'], 'impact': ['slag_drops', 'slag_splash', 'slag_flash', 'slag_ring', 'rock', 'quake'], 'scale': 2.4}, 'Siege_Hit', NPGround={'kind': 'slag', 'radius': 4.5, 'seconds': 8, 'damage': 55}, NPShake=[40, 1.6, .5], MESH=('CHX0002', 1.0), PHYS={'Lifetime': 14})

if __name__ == '__main__':
    for i, u in U.items(): unit(i, u)
    print(len(U), 'units')
