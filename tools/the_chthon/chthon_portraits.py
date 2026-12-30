"""chthon_portraits.py <folder> Name ... : a portrait of each, for its icon (icon_<Id>.png)"""
import bpy, runpy, sys, math
import addon_utils; addon_utils.enable('cycles', default_set=True)
from mathutils import Vector as V
ns = runpy.run_path('../blender/faction.py'); g = ns['make'].__globals__; g['BARE'] = True
ns['LOOK']['team'] = ((.62, .032, .026), (.34, .012, .012), (.85, .28, .22), .35, .55)
VIEW = {'Regent': (30, 8, 1.75, .27), 'Mote': (38, 20, 1.15, 0), 'Vaulter': (62, 14, 1.12, 0), 'Pit': (25, 38, 1.05, 0), 'Post': (35, 20, 1, 0), 'Clutch': (30, 25, 1, 0), 'Spine': (50, 14, 1.05, 0)}
for n in sys.argv[2:]:
    f, *_ = ns['GAME'][n]; g['stage'](n); f(); B = g['Beast'].last; s = bpy.context.scene
    P = [v.co for v in B.ob.data.vertices]; lo, hi = [V([fn(q[i] for q in P) for i in range(3)]) for fn in (min, max)]
    az, el, zoom, up = VIEW.get(n, (32, 18, 1.02, 0)); c = (lo + hi) / 2; c.z += up * (hi.z - lo.z); k = (hi - lo).length
    if n == 'Regent': c.y -= .3
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; [x for x in wd.node_tree.nodes if x.type == 'BACKGROUND'][0].inputs[0].default_value = (.16, .15, .17, 1)
    for loc, e, col in (((-3, -3.6, 4.6), 95, (1, .9, .78)), ((3.6, 3.2, 3.6), 130, (.55, .78, 1)), ((3.8, -3.2, 1.6), 40, (1, .8, .7))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e * k * k, k * .5, col; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = c + V(loc) * k * .4; o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler()
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; s.collection.objects.link(cam); s.camera = cam
    a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); q = (-d).to_track_quat('-Z', 'Y')
    cam.location = c + d * k * 4; cam.rotation_euler = q.to_euler(); X, Y = q @ V((1, 0, 0)), q @ V((0, 1, 0))
    cam.data.ortho_scale = 2.08 / zoom * max(max(abs((v - c).dot(X)), abs((v - c).dot(Y))) for v in P) if n != 'Regent' else k * .62
    s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 256
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = f'{sys.argv[1]}/icon_{n}_0.png'; bpy.ops.render.render(write_still=True); print('OK', n, flush=True)
