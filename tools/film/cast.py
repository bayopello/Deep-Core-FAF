"""The cast: each creature with its clips, saved to a .blend of its own.

    python cast.py <folder of the models> <folder for the .blend files> names...
"""
import os, runpy, sys
import bpy
H = sys.argv[1]
OLD = {'Skitter': ('skitter.py', 'make'), 'Lurcher': ('brood.py', 'lurcher'), 'Ramback': ('brood.py', 'ramback'), 'Basilisk': ('brood.py', 'basilisk')}
for n in sys.argv[3:]:
    ns = runpy.run_path(os.path.join(H, OLD.get(n, ('faction.py',))[0]))
    ns['LOOK']['team'] = ((.62, .032, .026), (.34, .012, .012), (.85, .28, .22), .35, .55)
    if n in OLD:
        if n != 'Skitter': ns['stage'](n)
        ns[OLD[n][1]]()
    else:
        f, move, _, _ = ns['GAME'][n]
        ns['stage'](n)
        f()
        if move: move(ns['Beast'].last)
    sc = bpy.context.scene
    ob = next(o for o in sc.collection.all_objects if o.type == 'MESH'); rig = next(o for o in sc.collection.all_objects if o.type == 'ARMATURE')
    acts = {a for a in bpy.data.actions if a.name.startswith((n + '_', 'Regent_')) and '.' not in a.name}
    for a in acts: a.name = f'{n}_' + a.name.split('_')[-1]
    ob.name, rig.name = n, n + '_rig'
    bpy.data.libraries.write(os.path.join(sys.argv[2], n + '.blend'), {ob, rig, *acts}, fake_user=True)
    print('cast', n, sorted(a.name for a in acts), len(ob.data.polygons), flush=True)
