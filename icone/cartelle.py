"""Le cartelle, con il simbolo inciso, e il cestino."""

from sistema import *

def buco(g, *f):
    for x in f: g = g.difference(x)
    return g
def freccia(verso=1, x=32, y=39.6):
    g = unary_union([tratto(f'M{x} {y-8.2}V{y+3.6}', 3.6), tratto(f'M{x-5.6} {y-1.2}l5.6 5.6 5.6-5.6', 3.6)])
    return unary_union([affinity.scale(g, 1, verso, origin=(x, y - 1.5)), tratto(f'M{x-7.2} {y+9.4}H{x+7.2}', 3.6)])
SIMBOLI = {
    'folder': None,
    'user-home': lambda: liscia(buco(piano('M32 28.8l11 9.3v9.7a2.2 2.2 0 0 1-2.2 2.2H23.2a2.2 2.2 0 0 1-2.2-2.2v-9.7z'), piano('M28.9 50.2v-5.6a3.1 3.1 0 0 1 6.2 0v5.6z')).buffer(.0), .45),
    'folder-documents': lambda: buco(liscia(piano('M25.4 28.4H33.8L40.4 35V48.4a2.2 2.2 0 0 1-2.2 2.2H25.4a2.2 2.2 0 0 1-2.2-2.2V30.6a2.2 2.2 0 0 1 2.2-2.2z'), .5), tratto('M27.6 40H36M27.6 44.8H33', 2)),
    'folder-download': lambda: freccia(1),
    'folder-pictures': lambda: buco(rett(20.4, 29.2, 23.2, 20.4, 3.6), rett(22.9, 31.7, 18.2, 15.4, 1.6)).union(liscia(piano('M22.9 45.5l5.4-6.2 3.7 3.9 2.9-2.7 6.2 6.2v.4H22.9z'), .25)).union(tondo(36.4, 35.8, 2)),
    'folder-music': lambda: unary_union([tratto('M28.4 46.2V32.4l11-2.8V43.6', 2.9), affinity.scale(tondo(25.8, 46.2, 4.0), 1, .82), affinity.scale(tondo(36.8, 43.6, 4.0), 1, .82)]),
    'folder-videos': lambda: liscia(piano('M25.2 31.2c0-1.9 2-3 3.6-2.1l12.2 7.8c1.5 1 1.5 3.2 0 4.2l-12.2 7.8c-1.6.900-3.6-.2-3.6-2.1z'), .4),
    'folder-games': lambda: buco(piano('M25 30.8h14c4.6 0 6.4 3.7 7.1 8.5.700 4.6-.3 7.5-2.9 7.5-2.3 0-3.2-3-5.3-3H26.1c-2.1 0-3 3-5.3 3-2.6 0-3.6-2.9-2.9-7.5.700-4.8 2.5-8.5 7.1-8.5z'), tratto('M25.8 34.9v5M23.3 37.4h5', 1.9), tondo(37.2, 38.9, 1.35), tondo(40.2, 35.9, 1.35)),
    'user-desktop': lambda: buco(rett(20, 28.6, 24, 16.4, 3.4), rett(22.5, 31.1, 19, 11.4, 1.5)).union(tratto('M27.6 49.2h8.8', 2.9)),
    'folder-templates': lambda: unary_union([buco(rett(21.6, 28.8, 20.8, 20.8, 3.4), rett(24.1, 31.3, 15.8, 15.8, 1.6)), tratto('M24 37.4H40M31 37.4V47', 2.3)]),
    'folder-network': lambda: unary_union([tratto('M32 29.6a9.8 9.8 0 1 1 0 19.6a9.8 9.8 0 1 1 0-19.6z', 2.5), tratto('M32 29.6a4.6 9.8 0 1 1 0 19.6a4.6 9.8 0 1 1 0-19.6z', 2.2), tratto('M22.2 39.4H41.8', 2.2)]),
    'folder-publicshare': lambda: unary_union([tondo(32, 33.2, 4.3), piano('M23 48c0-5.8 4-9 9-9s9 3.2 9 9c0 1-.6 1.5-1.6 1.5H24.6c-1 0-1.6-.5-1.6-1.5z')]),
}
def fai_cartella(nome, file, lato=384, camp=24, foglio='oro'):
    scena(lato, camp); s = SIMBOLI[nome]; cartella3d(0, 1.0, (0, -.7), s() if s else None, foglio); return scatta(file, (0, 1.2, 1.5, .34))

def carta_appallottolata(x, y, z, r, seme, m):
    import bmesh
    from mathutils import Vector, noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0); s = Vector((seme * 7.31, seme * 3.17, seme * 1.73))
    for v in bm.verts:
        n = v.co.normalized(); p = n * 1.35 + s
        cel = noise.voronoi(p * 1.25)[0]; v.co = n * (1.02 - .34 * abs(noise.noise(p * 1.1)) - .22 * (1 - min(1, (cel[1] - cel[0]) * 2.2)) * .6 + .06 * noise.noise(p * 3.1))
    me = bpy.data.meshes.new('carta'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new('carta', me); o.location = (x, -y, z); o.scale = (r, r, r); o.rotation_euler = (seme, seme * 2, seme * 3); bpy.context.scene.collection.objects.link(o); return o

def fai_cestino(pieno, file, lato=384, camp=32, tipo='vetro'):
    from mathutils import Vector
    scena(lato, camp); lampada((32, -90, 120), (32, -36, 0), 90, 70, 34000)
    tilt = 21; piega = (math.radians(-90 + tilt), 0, 0); asse = Vector((0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt))))
    A, rb, ra = 40.5, 16.0, 21.2; cy = 56.0 - rb * math.sin(math.radians(tilt)) * .62; z0 = 14
    p = [(0, 0), (rb - 2.6, 0), (rb - 1.0, .5), (rb - .15, 1.8), (rb, 3)] + [(rb + (ra - rb) * k / 24, 3 + (A - 3) * k / 24) for k in range(1, 25)] + [(ra - 1.2 - (ra - rb) * k / 24, A - (A - 2.6) * k / 24) for k in range(0, 25)] + [(0, 2.4)]
    if tipo == 'vetro': corpo = mat(ruvido=.22, coperto=.9, vernice=.7, vernice_ruvida=.05, sfuma=[(12, '#dbe6ff'), (34, '#a5bfff'), (56, '#6f97ff')]); bordo = dorato(6, 24, metallo=.6, ruvido=.24)
    if tipo == 'latte': corpo = mat(ruvido=.26, coperto=.92, vernice=.7, vernice_ruvida=.05, sfuma=[(12, '#ffffff'), (56, '#d6e1fb')]); bordo = dorato(6, 24, metallo=.6, ruvido=.24)
    if tipo == 'zaffiro': corpo = mat(ruvido=.36, vernice=.6, vernice_ruvida=.08, sfuma=[(12, '#8fb0ff'), (56, '#3b68ea')]); bordo = smalto('#cfdcff', '#8fb0ff', 6, 24)
    tornito(p, corpo, (32, cy, z0), 420, piega, onde=(30, .34))
    tornito([(ra - .3 + 1.5 * math.cos(t), A + 1.5 * math.sin(t)) for t in [2 * math.pi * k / 24 for k in range(25)]], bordo, (32, cy, z0), 200, piega)
    if pieno:
        b = asse * (A - 3.2); x, y, z = 32, cy - b.y, z0 + b.z; c = mat('#c9d3ea', .85); d = mat('#b3c6f5', .85)
        carta_appallottolata(x - 7.6, y + .4, z - 1.0, 10.8, 1, c); carta_appallottolata(x + 8.0, y + 1.0, z - .6, 10.2, 2, c); carta_appallottolata(x + .8, y - 5.4, z - 6, 9.8, 5, d)
    return scatta(file, (0, 1.2, 1.5, .3))
