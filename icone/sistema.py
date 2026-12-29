"""Le icone dei programmi di sistema: una tessera colorata con sopra un oggetto vero."""

from forma import *

I = {}
def icona(f): I[f.__name__] = f; return f

def cartella3d(z=0, scala=1.0, dove=(0, 0), simbolo=None, foglio='oro'):
    """la cartella di NeferOS. simbolo: figura piana da incidere sul davanti"""
    q = lambda g: affinity.translate(affinity.scale(g, scala, scala, origin=(32, 33)), *dove)
    y = lambda v: 33 + (v - 33) * scala + dove[1]
    dietro = q(piano('M3.6 15.4a5.4 5.4 0 0 1 5.4-5.4h13.4c1.9 0 3.6.8 4.8 2.2l1.7 2c.9 1 2.1 1.6 3.5 1.6H55a5.4 5.4 0 0 1 5.4 5.4V50a5.4 5.4 0 0 1-5.4 5.4H9A5.4 5.4 0 0 1 3.6 50z'))
    solido(dietro, z, 3 * scala, smalto('#4f7bf2', '#1f43bd', y(10), y(55)), 1.0 * scala)
    if foglio == 'oro': solido(q(rett(7.6, 19.4, 48.8, 20, 2.6)), z + 3.3 * scala, .9 * scala, smalto('#ffe3a6', '#f0ab45', y(19), y(25), ruvido=.5), .35 * scala)
    if foglio == 'carta': solido(q(rett(7.6, 19.4, 48.8, 20, 2.6)), z + 3.3 * scala, .9 * scala, smalto('#ffffff', '#dfe7fa', y(19), y(26), ruvido=.6), .35 * scala)
    f = q(rett(3.6, 23.6, 56.8, 31.8, 5.4)); m = smalto('#8fb0ff', '#3b68ea', y(23), y(55), ruvido=.42)
    if simbolo is None: solido(f, z + 5 * scala, 3 * scala, m, 1.1 * scala)
    else:
        s = q(simbolo)
        solido(f.buffer(-.8 * scala), z + 4.6 * scala, 1.6 * scala, smalto('#3a62d6', '#2146b8', y(28), y(52), ruvido=.5, vernice=0), .2)
        solido(f.difference(s), z + 5 * scala, 3 * scala, m, .7 * scala)

@icona
def file(): base('perla'); cartella3d(Z, .7, (0, -.4))

@icona
def terminale():
    base('notte')
    solido(tratto('M18.6 21.4L29.4 32 18.6 42.6', 5.4), Z, 3.6, porcellana(20, 44), 1.4)
    solido(rett(34, 38.6, 13.6, 5.2, 2.4), Z, 3.2, mat(ruvido=.35, vernice=.4, luce=.35, sfuma=(38, '#ffe2a0', 44, '#f2a93c')), 1.3)

@icona
def impostazioni():
    base('grafite')
    for y, x, c in ((20.5, 41, 0), (32, 24, 1), (43.5, 36, 0)):
        solido(rett(13.5, y - 2.1, 37, 4.2, 2.1), Z - .6, 1.5, mat('#10152a', .6), .3)
        solido(rett(13.5, y - 2.1, x - 13.5, 4.2, 2.1), Z - .1, 1.7, smalto('#a9c1ff', '#5f88ff', y - 2, y + 2), .7)
        solido(tondo(x, y, 5.7), Z + .4, 4.4, dorato(y - 6, y + 6) if c else porcellana(y - 5, y + 6), 1.5)
        solido(tondo(x, y, 2.2), Z + 4.2, .9, mat('#c07a22', .5) if c else mat('#9fb0d8', .5), .35)

@icona
def calcolatrice():
    base('grafite')
    solido(rett(12, 11.4, 40, 11.6, 3.4), Z - .4, 1.6, mat('#0a1024', .22, vernice=.8), .5)
    solido(scritta('42', 43.2, 20.6, 9.6, 'SemiBold', .3), Z + 1.0, .7, mat('#8fe6ff', .5, luce=1.1), .12)
    for r in range(3):
        for c in range(3):
            x, y = 12 + c * 13.9, 26.2 + r * 9.2
            ultimo = c == 2
            solido(rett(x, y, 12.2, 7.6, 2.8), Z, 3.2, smalto('#ffe3a3', '#f2a236', y, y + 8) if ultimo else smalto('#ffffff', '#c6d1ec', y, y + 8), 1.1)

@icona
def immagini():
    base('cielo')
    def foto(x, y, l, a, z, dune):
        o = [solido(rett(x, y, l, a, 3.2), z, 1.6, porcellana(y, y + a, '#e3eaf8'), .5)]
        q = rett(x + 2.4, y + 2.4, l - 4.8, a - 4.8, 1.8)
        o.append(solido(q, z + 1.3, .7, mat(ruvido=.6, sfuma=[(y + 2, '#33409f'), (y + a * .55, '#c0609c'), (y + a * .9, '#ffb27a')]), .1))
        if dune:
            d1 = piano(f'M{x} {y+a*.62}C{x+l*.25} {y+a*.4} {x+l*.42} {y+a*.72} {x+l*.62} {y+a*.6}S{x+l*.9} {y+a*.48} {x+l} {y+a*.56}V{y+a}H{x}z').intersection(q)
            d2 = piano(f'M{x} {y+a*.8}C{x+l*.3} {y+a*.92} {x+l*.45} {y+a*.6} {x+l*.7} {y+a*.74}S{x+l*.92} {y+a*.86} {x+l} {y+a*.78}V{y+a}H{x}z').intersection(q)
            o.append(solido(d1, z + 1.9, .7, mat(ruvido=.7, sfuma=(y + a * .45, '#8a4fb5', y + a, '#5a2f95')), .2))
            o.append(solido(d2, z + 2.5, .8, mat(ruvido=.7, sfuma=(y + a * .6, '#4b2f8f', y + a, '#1d1a5c')), .2))
            o.append(solido(tondo(x + l * .7, y + a * .32, 3.1), z + 1.9, 1.2, mat('#ffe4a8', .4, luce=.6), .5))
        return o
    insieme(foto(14.5, 15, 35, 28, Z + .2, False), (32, 30, 0), (0, 0, 9))
    insieme(foto(12.5, 19.5, 39, 30, Z + 2.2, True), (32, 34, 0), (0, 0, -3))

@icona
def documenti():
    base('corallo')
    solido(rett(20, 12.4, 27, 36, 3), Z, 1.2, smalto('#ffe3d8', '#f3b9a8', 12, 48), .4)
    f = piano('M17.4 19.2a3 3 0 0 1 3-3H36.6L44.6 24.2V49.2a3 3 0 0 1-3 3H20.4a3 3 0 0 1-3-3z')
    solido(f, Z + 1.8, 1.5, porcellana(16, 52, '#dfe7f8', ruvido=.55), .4)
    solido(liscia(piano('M36.6 16.2V22.2a2 2 0 0 0 2 2H44.6z'), .3), Z + 3.2, 1.0, smalto('#c9d6f6', '#a9bbec', 16, 24), .35)
    for y, l in ((30, 19), (35.4, 19), (40.8, 12)): solido(rett(21.4, y, l, 2.3, 1.1), Z + 3.0, .7, mat('#8a9bcb', .6), .25)
    solido(rett(21.4, 21.4, 10.4, 4.4, 1.6), Z + 3.0, .9, smalto('#ff8d6d', '#e04b36', 21, 26), .3)

@icona
def firewall():
    base('perla')
    s = 'M32 11.6c5.4 3.6 10.6 5.2 16.6 5.5 1 0 1.7.8 1.7 1.8V31c0 10.4-6.6 17.4-17.4 21.6-.6.2-1.2.2-1.8 0C20.3 48.4 13.7 41.4 13.7 31V18.9c0-1 .7-1.8 1.7-1.8 6-.3 11.2-1.9 16.6-5.5z'
    g = piano(s)
    solido(g, Z, 3.4, oro(.3), 1.5)
    i = g.buffer(-2.8, quad_segs=24)
    solido(i, Z + 2.2, 2.4, smalto('#6d95ff', '#2247c8', 14, 50), .9)
    solido(i.intersection(box(32, 0, 64, 64)).buffer(-.05), Z + 2.3, 2.5, smalto('#8fb0ff', '#3b68ea', 14, 50), .9)

@icona
def macchine():
    base('notte')
    from mathutils import Matrix
    R = Matrix.Rotation(math.radians(-54.7), 4, 'X') @ Matrix.Rotation(math.radians(45), 4, 'Z')
    def cubo(l, m, r):
        bpy.ops.mesh.primitive_cube_add(size=l, location=(32, -32.2, 28)); o = bpy.context.object
        b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 6; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.rotation_euler = R.to_euler(); return o
    cubo(12.5, mat(ruvido=.4, vernice=.3, luce=.06, sfuma=(22, '#ffc04a', 42, '#e58a18')), 1.5)
    # il computer di fuori: le facce di vetro e gli spigoli chiari
    cubo(25.2, mat('#6f97ff', .3, coperto=.13, speculare=.15), 1.0)
    from mathutils import Vector
    h = 12.6; ang = [Vector((a, b, c)) for a in (-h, h) for b in (-h, h) for c in (-h, h)]
    for i, a in enumerate(ang):
        for b in ang[i + 1:]:
            if sum(abs(x - y) > 1e-6 for x, y in zip(a, b)) == 1:
                P = [R.to_3x3() @ q + Vector((32, -32.2, 28)) for q in (a, b)]
                tubo([(q.x, -q.y, q.z) for q in P], .95, smalto('#e6eeff', '#8fb0ff', 14, 50))

@icona
def archivi():
    base('zaffiro')
    from mathutils import Matrix
    R = Matrix.Rotation(math.radians(-58), 4, 'X') @ Matrix.Rotation(math.radians(45), 4, 'Z')
    kraft = smalto('#f0c48c', '#c98f52', 14, 50, ruvido=.75, vernice=0)
    v = bpy.data.objects.new('v', None); v.location = (32, -33, 24); bpy.context.scene.collection.objects.link(v)
    def pezzo(d, dove, m, r=.7):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 5; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.location = dove; o.parent = v; return o
    pezzo((24, 24, 20), (0, 0, 0), kraft)
    nastro = smalto('#ffffff', '#dbe4fa', 12, 50, ruvido=.4)
    pezzo((5.4, 24.3, 20.3), (0, 0, 0), nastro, .5)
    v.rotation_euler = R.to_euler()

@icona
def monitor():
    base('notte')
    for k, (h, a, b) in enumerate(((13, '#9fe2ff', '#3a92ee'), (22, '#8af0d6', '#17a08f'), (17, '#c3adff', '#6f48e6'), (30, '#ffe3a0', '#f3a035'))):
        x = 13.2 + k * 9.9
        solido(rett(x, 16, 8, 32, 3.2), Z - .5, 1.3, mat('#141c3f', .5), .4)
        solido(rett(x, 48 - h, 8, h, 3.2), Z + .3, 3.2, mat(ruvido=.3, vernice=.6, luce=.22, sfuma=(48 - h, a, 48, b)), 1.3)

@icona
def installa():
    """L'installatore, nella chiavetta: la freccia che scende ha per punta il diamante, e si posa nel mezzo anello."""
    base('notte')
    solido(tratto('M15.2 33.4a16.8 16.8 0 0 0 33.6 0', 5.2), Z, 3.4, dorato(32, 52), 1.5)
    chiaro = lambda a, b: mat(ruvido=.3, vernice=.5, luce=.22, sfuma=(a, '#fff3d2', b, '#f4ae45'))
    solido(tratto('M32 13.4V24', 5.4), Z + .2, 3.6, chiaro(10, 46), 1.5)
    gonfio(affinity.rotate(rett(24.4, 25.2, 15.2, 15.2, 1.6), 45, origin=(32, 32.8)), Z + .2, 4.6, 3.2, chiaro(20, 44), muro=1.2, bombe=.5)

@icona
def dischi():
    base('grafite')
    solido(rett(14, 10.8, 36, 42.4, 5), Z, 2.4, argento(.38, '#dfe5f2'), .9)
    c = (32, 27.6)
    prof = [(0, 0), (15.2, 0), (15.2, .8), (14.9, 1.1), (4.6, 1.1), (4.4, 1.9), (3.4, 2.1), (0, 2.1)]
    m = mat('#f3f6ff', .16, metallo=1); m.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value = .7
    solido(tondo(*c, 16.2), Z + 1.6, 1.0, mat('#39425f', .5), .3)
    tornito(prof, m, (c[0], c[1], Z + 2.2))
    solido(tondo(*c, 2.2), Z + 4.2, .7, mat('#8c98b8', .4), .3)
    br = unary_union([linea([(44.6, 46.4), (36.6, 33.4)], 2.6), tondo(44.6, 46.4, 3.9), Polygon([(35.2, 34.2), (38, 32.6), (36.2, 29.6), (34.2, 30.8)]).buffer(.4)])
    solido(liscia(br, .4), Z + 3.6, 1.6, dorato(28, 50), .6)
    solido(tondo(44.6, 46.4, 1.7), Z + 5.0, .8, mat('#b8741f', .5), .3)
    solido(rett(18.4, 45.4, 13, 3.4, 1.7), Z + 2.2, .7, smalto('#8ee9ff', '#2f9df0', 45, 49, luce=.4), .3)

def fetta(r1, r2, a, b, gioco=.9):
    n = 90; pt = lambda r, t: (32 + r * math.sin(t), 32 - r * math.cos(t))
    a, b = math.radians(a), math.radians(b)
    return Polygon([pt(r2, a + (b - a) * k / n) for k in range(n + 1)] + [pt(r1, b - (b - a) * k / n) for k in range(n + 1)]).buffer(-gioco).buffer(.0)

@icona
def spazio():
    base('perla')
    for a, b, c1, c2, h in ((0, 150, '#8db0ff', '#2f5be2', 4.4), (150, 250, '#ffdf9a', '#f09a2e', 4.4), (250, 360, '#83ead2', '#159a8a', 4.4)):
        g = fetta(8.4, 20.6, a, b); solido(liscia(g, 1.5), Z, h, smalto(c1, c2, 12, 52), 1.0)

@icona
def testo():
    base('perla')
    for y, l in ((18.4, 34), (26, 34), (33.6, 24), (41.2, 15)): solido(rett(15, y, l, 3, 1.5), Z - .1, 1.0, smalto('#aebde6', '#8ea2d8', y, y + 3, ruvido=.6), .4)
    # la matita, di traverso
    asse = lambda z: (32, 32, z); pz = Z + 5.2; ox, oy = 40.6, 37.6; giro = math.radians(-45)
    m = [(0, 0), (.75, 1.3), (3.05, 7.2)]
    def pez(prof, mm, giri=96): return tornito(prof, mm, (0, 0, 0), giri)
    parti = [pez([(0, 0), (.55, 1.2), (1.05, 2.5)], mat('#26305c', .4)), pez([(1.05, 2.5), (3.2, 8)], mat('#ffe3bd', .6)),
             pez([(3.2, 8), (3.35, 8.3), (3.35, 27)], mat('#ffbe55', .35, vernice=.6), 6), pez([(3.45, 27), (3.6, 27.3), (3.6, 30), (3.45, 30.3)], argento(.25)), pez([(3.4, 30.3), (3.4, 33), (2.9, 34.4), (1.6, 35), (0, 35.1)], mat('#ff8d86', .5))]
    from mathutils import Matrix
    R = Matrix.Rotation(math.radians(-42), 4, 'Z') @ Matrix.Rotation(math.radians(-86), 4, 'X')
    for o in parti: o.location = (27.4, -50.4, Z + 4.2); o.rotation_euler = R.to_euler()

@icona
def telefono():
    base('giada')
    solido(rett(20, 9.6, 24, 44.8, 5.2), Z, 3.4, argento(.3, '#eef2fb'), 1.3)
    v = rett(21.7, 11.3, 20.6, 41.4, 3.8)
    solido(v, Z + 3.0, .9, mat(ruvido=.18, vernice=.8, luce=.16, sfuma=[(11, '#2b3a8c'), (34, '#8a4fb5'), (53, '#ffab78')]), .3)
    solido(rett(28, 13.6, 8, 2.1, 1.05), Z + 3.7, .5, mat('#0a0f26', .3), .1)
    solido(rett(24.4, 22, 15.2, 6.6, 2.2), Z + 3.7, .7, porcellana(22, 29), .3)
    solido(rett(24.4, 30.8, 15.2, 6.6, 2.2), Z + 3.7, .7, smalto('#f0e8ff', '#cdbcf4', 30, 38), .3)

@icona
def processore():
    base('ambra')
    for k in range(4):
        p = 21.2 + k * 7.2
        for g in (rett(p - 1.3, 9.4, 2.6, 45.2, 1.3), rett(9.4, p - 1.3, 45.2, 2.6, 1.3)): solido(g, Z, 1.7, argento(.3, '#fff3d6'), .6)
    solido(rett(14.6, 14.6, 34.8, 34.8, 4.6), Z + .5, 3.2, smalto('#33417c', '#111a40', 14, 50), 1.1)
    solido(rett(20, 20, 24, 24, 3), Z + 3.3, 1.3, smalto('#eef2ff', '#a9b8e0', 20, 44, metallo=.55, ruvido=.32), .6)
    solido(Polygon([(32, 26.4), (37.6, 32), (32, 37.6), (26.4, 32)]).buffer(.6), Z + 4.4, .9, dorato(26, 38), .4)

@icona
def menu():
    base('grafite')
    for y, a, b in ((17, '#8db0ff', '#2f5be2'), (28.4, '#83ead2', '#159a8a'), (39.8, '#ffdf9a', '#f09a2e')):
        solido(rett(13, y, 8.4, 8.4, 2.6), Z, 2.8, smalto(a, b, y, y + 8.4), 1.0)
        solido(rett(24.8, y + 1.9, 26.4, 4.6, 2.3), Z, 2.2, porcellana(y, y + 8), .9)

@icona
def web():
    base('cielo')
    R = 18; c = (32, 32); zc = 14
    sfera(*c, zc, R, mat(ruvido=.35, vernice=.7, vernice_ruvida=.06, sfuma=(12, '#5f8dff', 52, '#16318f')))
    m = porcellana(12, 52); incl = math.radians(18)
    def su(lat, lon):
        x, y, z = R * 1.004 * math.cos(lat) * math.sin(lon), R * 1.004 * math.sin(lat), R * 1.004 * math.cos(lat) * math.cos(lon)
        y, z = y * math.cos(incl) - z * math.sin(incl), y * math.sin(incl) + z * math.cos(incl); return (c[0] + x, c[1] - y, zc + z)
    for lon in (0, 45, 90, 135): tubo([su(t * 2 * math.pi / 160, math.radians(lon)) for t in range(160)], .72, m, True)
    for lat in (-38, 0, 38): tubo([su(math.radians(lat), t * 2 * math.pi / 160) for t in range(160)], .72, m, True)

@icona
def schermo_remoto():
    base('viola')
    solido(rett(28, 42, 8, 9, 1), Z, 1.8, argento(.35), .5); solido(rett(21, 48.6, 22, 3.6, 1.8), Z, 2.6, argento(.3, '#f1f4fc'), 1.0)
    solido(rett(10.8, 13.4, 42.4, 30, 4.2), Z + .8, 3, argento(.3, '#f1f4fc'), 1.1)
    solido(rett(12.8, 15.4, 38.4, 26, 2.8), Z + 3.4, .8, mat(ruvido=.2, vernice=.8, sfuma=(15, '#2c3d8c', 42, '#0b1236')), .3)
    m = mat(ruvido=.35, vernice=.4, luce=.35, sfuma=(20, '#ffffff', 38, '#c8d6ff'))
    solido(tratto('M20 28.4h14.4M29.4 23.4l5 5-5 5', 3), Z + 4, 1.4, m, .6)
    solido(tratto('M41.4 21.4h2.6a1.8 1.8 0 0 1 1.8 1.8v10.4a1.8 1.8 0 0 1-1.8 1.8h-2.6', 3), Z + 4, 1.4, dorato(20, 36, luce=.25), .6)

@icona
def cattura():
    base('zaffiro')
    for sx in (1, -1):
        for sy in (1, -1):
            g = affinity.scale(tratto('M12.8 22.4v-4.6a5 5 0 0 1 5-5h4.6', 3.6), sx, sy, origin=(32, 32)); solido(g, Z, 2.4, porcellana(12, 52), 1.0)
    prof = [(13.4, 0), (13.4, 3.4), (12.7, 4.4), (11.4, 4.6), (10.6, 3.6), (10.4, 1.6), (0, 1.4)]
    tornito(prof, argento(.24, '#f4f7ff'), (32, 32, Z))
    tornito([(10.4, 2.6), (8.2, 3.4), (8, 2.2), (0, 2.2)], mat('#10162f', .3, vernice=.6), (32, 32, Z))
    tornito([(8, 2.6), (6.6, 4.0), (4, 5.0), (0, 5.4)], mat(ruvido=.06, vernice=1, vernice_ruvida=.02, sfuma=[(25, '#7a5cff'), (33, '#1d2f9c'), (39, '#22b7c9')]), (32, 32, Z))
    sfera(29.3, 28.6, Z + 5.0, 1.2, mat('#ffffff', .3, luce=1.2), (1, .8, .4))

@icona
def lucchetto():
    base('notte')
    tubo([(23.4, 31, Z + 5)] + [(32 - 8.6 * math.cos(t), 22.4 - 8.6 * math.sin(t), Z + 5) for t in [math.pi * k / 40 for k in range(41)]] + [(40.6, 31, Z + 5)], 2.35, argento(.2, '#f2f5ff'), giri=16)
    solido(rett(16.6, 27.4, 30.8, 24, 6), Z + .6, 8, dorato(27, 52), 2.6)
    solido(unary_union([tondo(32, 37.2, 3.2), Polygon([(30.7, 38), (33.3, 38), (34.2, 45), (29.8, 45)]).buffer(.5)]), Z + 8.3, .7, mat('#3a2508', .5), .15)

@icona
def suono():
    base('corallo')
    solido(liscia(piano('M13 27a2.6 2.6 0 0 1 2.6-2.6h5.6l8.8-7.4c1.5-1.2 3.6-.2 3.6 1.7v26.6c0 1.9-2.1 2.9-3.6 1.7l-8.8-7.4h-5.6A2.6 2.6 0 0 1 13 37z'), .6), Z, 4.4, porcellana(16, 48, '#ffe6de'), 1.6)
    for r, a, m in ((8.4, 42, porcellana(20, 44, '#ffe6de')), (16, 42, dorato(16, 48))):
        c = [(34.6 + r * math.cos(t), 32 + r * math.sin(t)) for t in [math.radians(-a + 2 * a * k / 60) for k in range(61)]]
        solido(linea(c, 3.8), Z, 3.2, m, 1.3)

@icona
def notifiche():
    base('zaffiro')
    prof = [(0, 0), (12.6, 0), (14.6, .3), (15.2, 1.4), (14.4, 2.8), (12.2, 5), (11, 8.4), (10.6, 14), (10.2, 18.2), (8.9, 22), (6.2, 25.2), (3, 26.8), (2.4, 27.3), (2.3, 28.6), (0, 29.6)]
    pieghe = (math.radians(-74), 0, 0); base_y = 46.4
    tornito(prof, dorato(14, 48, metallo=.45, ruvido=.26), (32, base_y, 14), 160, pieghe)
    sfera(32, 48.2, 15.5, 3.7, dorato(44, 52, metallo=.45))
    sfera(44.4, 18.6, 27, 5.0, mat(ruvido=.3, vernice=.7, sfuma=(13, '#ff9a86', 24, '#e2382c')), (1, 1, .6))

@icona
def tastiera():
    base('grafite')
    tasti = [(12.6, 16.4, 11.4, 0), (26.3, 16.4, 11.4, 0), (40, 16.4, 11.4, 1), (12.6, 29.6, 11.4, 0), (26.3, 29.6, 11.4, 0), (40, 29.6, 11.4, 0)]
    for x, y, l, o in tasti:
        solido(rett(x, y, l, 11.4, 3.4), Z, 3.6, smalto('#ffd98d', '#e08c22', y, y + 11.4) if o else smalto('#dfe6f8', '#a3b1d6', y, y + 11.4), 1.3)
        solido(rett(x + 1.6, y + 1.1, l - 3.2, 8.2, 2.6), Z + 3.1, 1.0, smalto('#fff0c8', '#ffc765', y, y + 10) if o else porcellana(y, y + 10), .45)
    solido(rett(17.6, 42.8, 28.8, 7, 2.9), Z, 3.2, smalto('#dfe6f8', '#a3b1d6', 42, 50), 1.2); solido(rett(19, 43.5, 26, 4.8, 2.2), Z + 2.8, .9, porcellana(43, 49), .4)

@icona
def mouse():
    base('cielo')
    g = affinity.scale(squircle(32, 32, 1, 2.6), 13.4, 21); ciottolo(g, Z, 8, porcellana(11, 53, '#d5e0f8', ruvido=.32), bordo=8.5, bombe=1.4, giri=30)
    solido(rett(31.55, 11, .9, 15.4, .4), Z + 5.8, 4.2, mat('#93a5d2', .6), .1)
    solido(rett(29.3, 17, 5.4, 11.4, 2.7), Z + 8.7, .8, mat('#5e6f9f', .5), .2)
    tornito([(0, -1.7), (2.9, -1.7), (3.4, -1.2), (3.4, 1.2), (2.9, 1.7), (0, 1.7)], dorato(17, 28), (32, 22.7, Z + 8.4), 64, (0, math.radians(90), 0)).scale = (1, 1.3, 1)

@icona
def attivita():
    base('giada')
    solido(tondo(32, 33, 20), Z - .2, 2.4, porcellana(12, 54), 1.0)
    solido(tondo(32, 33, 17.4), Z + 1.9, .8, mat(ruvido=.3, vernice=.5, sfuma=(15, '#2c3a78', 51, '#0c1433')), .3)
    def arco(a, b, r, s): return linea([(32 + r * math.sin(math.radians(t)), 33 - r * math.cos(math.radians(t))) for t in np.linspace(a, b, 50)], s)
    for a, b, c1, c2 in ((-126, -54, '#83ead2', '#18a795'), (-40, 32, '#ffe09b', '#f3a53b'), (46, 126, '#ff9f86', '#e54a34')): solido(arco(a, b, 13, 3.6), Z + 2.4, 1.3, mat(ruvido=.35, luce=.3, sfuma=(18, c1, 46, c2)), .5)
    solido(liscia(Polygon([(30.7, 35), (33.7, 34.2), (39.2, 23.0)]).buffer(.75), .2), Z + 3.4, 1.6, porcellana(20, 38), .6); solido(tondo(32, 33.6, 3.5), Z + 3.6, 2.4, dorato(30, 37), .9)

NERO = '#1a2352'

@icona
def cerca():
    base('perla')
    for y, l in ((15.4, 30), (22.8, 34), (30.2, 34), (37.6, 34), (45, 22)): solido(rett(15, y, l, 3, 1.5), Z - .1, .9, smalto('#b3c2ea', '#94a8dc', y, y + 3, ruvido=.6), .4)
    c = (29.4, 28.6); R = 13.6
    # sotto la lente le righe sono piu' grandi, come le farebbe vedere il vetro
    dentro = tondo(*c, R - .4)
    solido(dentro, Z + .7, .5, smalto('#ffffff', '#dfe9ff', 15, 42, ruvido=.6), .1)
    for y, x1, x2 in ((17.6, 10, 46), (28.6, 10, 46), (39.6, 10, 34)): solido(rett(x1, y - 2.3, x2 - x1, 4.6, 2.3).intersection(dentro), Z + 1.1, .5, smalto('#7ba1ff', '#3f69e8', y - 2, y + 2, ruvido=.6), .15)
    tubo([(c[0] + 11.2, c[1] + 11.2, Z + 6), (50.4, 49.6, Z + 6)], 3.2, dorato(38, 52), giri=16)
    tubo([(c[0] + 9.4, c[1] + 9.4, Z + 6), (c[0] + 12.4, c[1] + 12.4, Z + 6)], 2.1, argento(.25))
    tornito([(R + 1.8 * math.cos(t), 6 + 1.8 * math.sin(t)) for t in [2 * math.pi * k / 24 for k in range(25)]], argento(.2, '#f4f7ff'), (*c, Z))
    tornito([(R - .2, 6.2), (R * .8, 7.6), (R * .5, 8.5), (0, 9.0)], velo('#cfe0ff', .13, .04), (*c, Z), 160)
    luna = tondo(*c, R - 2.4).difference(tondo(c[0] + 2.6, c[1] + 3.2, R - 2.0)); solido(liscia(luna, .5), Z + 9.2, .2, mat('#ffffff', .4, coperto=.75, luce=.5), .05)

@icona
def aiuto():
    base('cielo')
    R, r = 14.2, 5.7; p = lambda t, z=Z + 5.4: (32 + R * math.cos(t), 32 + R * math.sin(t), z)
    tubo([p(2 * math.pi * k / 160) for k in range(160)], r, porcellana(10, 54), True, giri=24)
    for q in range(4):
        a = math.radians(45 + 90 * q); tubo([p(a + math.radians(d)) for d in np.linspace(-19, 19, 40)], r + .22, smalto('#ff8b6c', '#e0452f', 12, 52), giri=24)

@icona
def portafoglio():
    base('ambra')
    solido(affinity.rotate(rett(19, 13.4, 27, 18, 2.6), -7), Z + .6, 1.1, porcellana(13, 30), .4)
    solido(rett(16.4, 16.6, 30, 18, 2.6), Z + 1.9, 1.1, smalto('#8db0ff', '#3b68ea', 16, 30), .4)
    solido(rett(12.4, 21.6, 39.2, 29.2, 5.4), Z, 6.4, smalto('#3f4f95', '#141e4a', 21, 51, ruvido=.55), 2.2)
    b = rett(14.7, 23.9, 34.6, 24.6, 3.6); solido(b.difference(b.buffer(-.55)), Z + 5.9, .8, mat('#7f92d8', .6), .2)
    solido(rett(36.6, 31, 17.6, 10.4, 5), Z + 2.6, 5.4, smalto('#4a5ba6', '#1b2656', 31, 42, ruvido=.5), 1.6); solido(tondo(42.4, 36.2, 2.7), Z + 7.6, 1.2, dorato(33, 39), .55)

@icona
def emoji():
    base('rosa')
    R, c, zc = 18.6, (32, 32), Z + 3
    sfera(*c, zc, R, mat(ruvido=.34, vernice=.7, vernice_ruvida=.08, sfuma=[(13, '#ffef9f'), (30, '#ffd048'), (51, '#f59a1e')]), (1, 1, .62))
    su = lambda x, y: zc + .62 * math.sqrt(max(0, R * R - x * x - y * y)); scuro = mat('#5a2a10', .3, vernice=.6)
    for sx in (-1, 1): sfera(32 + sx * 6.2, 27.4, su(6.2, 4.6) - .2, 2.3, scuro, (.82, 1.25, .5))
    a = [math.radians(t) for t in np.linspace(18, 162, 50)]; tubo([(32 + 9.4 * math.cos(t), 31.6 + 8.6 * math.sin(t), su(9.4 * math.cos(t), 8.6 * math.sin(t) - .4) - .1) for t in a], 1.25, scuro, giri=12)

@icona
def copie():
    base('notte')
    pezzi = []
    for z, a, b in ((-8.5, '#7ba1ff', '#2850d8'), (0, '#83ead2', '#149484'), (8.5, '#ffd584', '#ee9a2c')):
        pezzi.append(solido(rett(-12.4, -12.4, 24.8, 24.8, 5), z - 1.7, 3.4, mat(ruvido=.32, vernice=.6, luce=.08, sfuma=(16, a, 50, b)), 1.2))
    isometrico(pezzi, (32, 32.4, 26))

@icona
def cartuccia():
    base('prato')
    g = liscia(piano('M20.6 10.8H37.2L45.6 19.2V50.4a3 3 0 0 1-3 3H21.4a3 3 0 0 1-3-3V13a2.2 2.2 0 0 1 2.2-2.2z'), .9)
    solido(g, Z, 4.2, smalto('#40508e', '#151f4b', 10, 54), 1.1)
    for k in range(5): solido(rett(21.6 + k * 3.7, 13.8, 2.3, 7, .9), Z + 3.9, .7, dorato(13, 21), .25)
    solido(rett(21.4, 26.4, 21.2, 23.6, 2.4), Z + 3.9, .8, porcellana(26, 50), .3)
    solido(Polygon([(32, 31.6), (38.4, 38.2), (32, 44.8), (25.6, 38.2)]).buffer(.6), Z + 4.5, 1.0, dorato(31, 45), .45)

@icona
def aspetto():
    base('perla')
    for x, y, a, b, z in ((25, 38.4, '#59dcc6', '#0f9c8e', 0), (39, 38.4, '#ff97bd', '#dd3d78', 2.4), (32, 26.4, '#7ba1ff', '#2850d8', 4.8)):
        solido(tondo(x, y, 11.6), Z + .3 + z, 2.6, mat(ruvido=.22, vernice=.5, coperto=.8, sfuma=(y - 11, a, y + 11, b)), 1.0)

def persona(x, y, s, m, z=0):
    sfera(x, y - 11.4 * s, Z + 4 * s + z, 6.2 * s, m)
    g = Point(x, y + 7.6 * s).buffer(12.2 * s, quad_segs=64).intersection(box(x - 20, y - 20, x + 20, y + 9.4 * s)); g = affinity.scale(g, 1, 1.0, origin=(x, y + 9 * s))
    gonfio(liscia(g, 1.9 * s), Z - .4 + z, 6.6 * s, 4.2 * s, m, muro=.6, morbido=6)

@icona
def famiglia():
    base('giada')
    persona(25.8, 34.4, 1.1, porcellana(12, 48)); persona(43, 41.4, .74, dorato(28, 50), 2.6)

@icona
def video():
    base('viola')
    solido(liscia(Polygon([(24.4, 14.2), (46.4, 27.6), (24.4, 41)]), 2.6), Z, 5.4, porcellana(13, 42), 2.2)
    solido(rett(13.4, 46.6, 37.2, 3.4, 1.7), Z - .4, 1.3, mat('#2c1478', .5), .4); solido(rett(13.4, 46.6, 21, 3.4, 1.7), Z, 1.8, dorato(46, 50), .7); solido(tondo(34.4, 48.3, 3.5), Z + .4, 3.6, porcellana(44, 52), 1.3)

@icona
def caratteri():
    base('perla')
    solido(tratto('M16.8 47.4h8.2c-4.8-3-7.8-8-7.8-14a14.8 14.8 0 0 1 29.6 0c0 6-3 11-7.8 14h8.2', 5.4), Z, 4, smalto('#6d95ff', '#1d3fb8', 16, 50), 1.6)

@icona
def font():
    base('rosa')
    gonfio(liscia(scritta('A', 24.2, 45.6, 39, 'Bold'), .35), Z - .4, 4.6, 1.3, porcellana(16, 46, '#ffe6ef'), muro=2.6); gonfio(liscia(scritta('a', 45, 45.6, 29, 'Bold'), .35), Z - .4, 4.0, 1.1, dorato(28, 46), muro=2.4)

@icona
def registro():
    base('grafite')
    solido(rett(16, 13.6, 32, 39.4, 4), Z, 2.4, smalto('#8a96b8', '#5a6689', 13, 53), .8)
    solido(rett(17.4, 14.6, 29.2, 36, 3), Z + 2.0, 1.4, porcellana(14, 51, ruvido=.6), .4)
    for y, l, a, b in ((24.6, 16, '#83ead2', '#159a8a'), (31.4, 13, '#ffdf9a', '#f09a2e'), (38.2, 16, '#83ead2', '#159a8a'), (45, 10, '#ff9f86', '#e54a34')):
        solido(tondo(22.4, y, 1.9), Z + 3.2, 1.2, smalto(a, b, y - 2, y + 2), .5); solido(rett(26.6, y - 1.2, l, 2.4, 1.2), Z + 3.2, .7, mat('#93a3cf', .6), .25)
    for k in range(5): x = 21.4 + k * 5.3; tubo([(x, 17.4 - 3.4 * math.sin(t) * 1.0 - .4, Z + 2.6 + 3.4 * math.cos(t) * .9) for t in [math.radians(a) for a in np.linspace(-30, 210, 30)]], .75, argento(.2), giri=10)

@icona
def firmware():
    base('giada')
    for k in range(4):
        p = 21.2 + k * 7.2
        for g in (rett(p - 1.3, 9.4, 2.6, 45.2, 1.3), rett(9.4, p - 1.3, 45.2, 2.6, 1.3)): solido(g, Z, 1.7, porcellana(9, 55), .6)
    solido(rett(14.6, 14.6, 34.8, 34.8, 4.6), Z + .5, 3.4, smalto('#33417c', '#111a40', 14, 50), 1.1)
    solido(tratto('M32 42V23.4M23.8 31l8.2-8.2 8.2 8.2', 4.6), Z + 3.7, 2.4, dorato(20, 44), 1.0)

@icona
def calendario():
    base('perla')
    solido(TESSERA.intersection(box(0, 0, 64, 20.4)).buffer(-1.2).buffer(.4), Z + .3, 1.2, smalto('#ff9172', '#e34d37', 4, 20), .5)
    for x in (21.6, 42.4): solido(tondo(x, 13.4, 2.3), Z + .9, 1.0, mat('#8c2417', .5), .3); solido(rett(x - 1.35, 5.4, 2.7, 8.8, 1.35), Z + 1.8, 2.0, argento(.22, '#ffffff'), .9)
    gonfio(liscia(scritta('23', 32, 49.6, 32, 'Bold', -.3), .35), Z - .5, 3.0, 1.0, smalto('#4a5ba6', '#1b2a66', 27, 50), muro=1.6)

@icona
def orologio():
    base('notte')
    c = (32, 32)
    tornito([(21.2, 0), (21.2, 2.6), (20.5, 3.8), (19.2, 4.2), (18.2, 3.2), (18, 1.8)], dorato(10, 54, metallo=.55), (*c, Z), 160)
    solido(tondo(*c, 18.2), Z, 1.9, porcellana(13, 51), .2)
    for k in range(12):
        t = math.radians(30 * k); r1, r2 = (13.4, 15.6) if k % 3 else (12.2, 15.6); solido(linea([(32 + r1 * math.sin(t), 32 - r1 * math.cos(t)), (32 + r2 * math.sin(t), 32 - r2 * math.cos(t))], 1.0 if k % 3 else 1.7), Z + 1.8, .5, mat('#8a9bcb' if k % 3 else NERO, .5), .15)
    m = smalto('#33417c', '#111a40', 18, 46)
    solido(linea([(32, 32), (32 + 8.0 * math.sin(math.radians(-58)), 32 - 8.0 * math.cos(math.radians(-58)))], 2.9), Z + 2.4, 1.2, m, .5); solido(linea([(32, 32), (32 + 12.2 * math.sin(math.radians(48)), 32 - 12.2 * math.cos(math.radians(48)))], 2.3), Z + 3.5, 1.2, m, .5)
    solido(tondo(*c, 2.6), Z + 4.4, 1.3, dorato(29, 35), .55)

@icona
def meteo():
    base('cielo')
    sfera(41.6, 24.4, Z + 8, 9.4, mat(ruvido=.4, vernice=.4, luce=.32, sfuma=[(15, '#fff0ae'), (24, '#ffd24f'), (34, '#f9a11f')]), (1, 1, .8))
    mb = bpy.data.metaballs.new('n'); mb.resolution = mb.render_resolution = .35; mb.threshold = .35; o = bpy.data.objects.new('n', mb); bpy.context.scene.collection.objects.link(o)
    for x, y, r in ((21.4, 40.2, 8.2), (30, 33.6, 10.6), (40.4, 38.6, 9.0), (31, 42.4, 7.6), (24.6, 42.4, 7), (38, 42.4, 7)):
        e = mb.elements.new(); e.co = (x, -y, Z + 12); e.radius = r * 1.32
    mb.materials.append(porcellana(24, 50, '#d3e2fb', ruvido=.55))

@icona
def contatti():
    base('ambra')
    solido(rett(15.6, 12, 33.6, 41, 4.6), Z, 1.6, smalto('#2f53c4', '#16318f', 12, 53), .5)
    solido(rett(16.8, 13.4, 31.8, 38.2, 3.8), Z + 1.4, 2.0, porcellana(12, 52, ruvido=.6), .2)
    for y, a, b in ((18, '#ff9f86', '#e54a34'), (27.4, '#83ead2', '#159a8a'), (36.8, '#c3adff', '#6f48e6')): solido(rett(45, y, 7.4, 7.2, 2), Z + 1.6, 1.2, smalto(a, b, y, y + 7), .45)
    solido(rett(14.6, 11.4, 33, 40.8, 4.6), Z + 3.4, 2.2, smalto('#7ba1ff', '#2850d8', 11, 52), .9)
    solido(tondo(31.4, 25.6, 5.4), Z + 5.4, 2.0, porcellana(20, 42), .9); solido(liscia(piano('M21.2 41.2c0-6 4.2-9.2 10.2-9.2s10.2 3.2 10.2 9.2c0 .9-.6 1.4-1.5 1.4H22.7c-.9 0-1.5-.5-1.5-1.4z'), .5), Z + 5.4, 2.0, porcellana(20, 42), .9)

@icona
def codice():
    base('cielo')
    m = porcellana(16, 48)
    solido(tratto('M25 16.5c-4.6 0-6.2 2.1-6.2 6v3.9c0 3.1-1.4 4.9-4.6 5.6 3.2.700 4.6 2.5 4.6 5.6v3.9c0 3.9 1.6 6 6.2 6', 4.6), Z, 3.6, m, 1.5); solido(tratto('M39 16.5c4.6 0 6.2 2.1 6.2 6v3.9c0 3.1 1.4 4.9 4.6 5.6-3.2.700-4.6 2.5-4.6 5.6v3.9c0 3.9-1.6 6-6.2 6', 4.6), Z, 3.6, m, 1.5)
    for y in (26.6, 37.4): solido(tondo(32, y, 3), Z, 3.2, dorato(y - 3, y + 3), 1.3)

def stelle(l):
    for x, y, r in l: sfera(x, y, Z + .7, r, mat('#ffffff', .5, luce=1.0))
def gemma(x, y, z, r, giro=0):
    """il diamante di NeferOS: otto facce, luce bianca, filo d'oro"""
    def rombo(q): return Polygon([(x, y - q), (x + q, y), (x, y + q), (x - q, y)])
    solido(rombo(r + 1.2).buffer(.35), z, 1.6, dorato(y - r, y + r, metallo=.5), .6)
    vs = [(x, -(y - r), z + 1.5), (x + r, -y, z + 1.5), (x, -(y + r), z + 1.5), (x - r, -y, z + 1.5), (x, -y, z + 1.5 + r * .62)]
    me = bpy.data.meshes.new('g'); me.from_pydata(vs, [], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)]); me.update()
    o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat('#ffffff', .12, vernice=.8, luce=.42))
    for n, c in enumerate(('#ffffff', '#cfdcff', '#aebff2', '#eef3ff')):
        mm = mat(c, .12, vernice=.8, luce=.45)
        if n == 0: me.materials[0] = mm
        else: me.materials.append(mm)
        me.polygons[n].material_index = n
    return o

@icona
def gaming_center():
    tessera('#b496ff', '#3b1a9e', '#7347e8')
    stelle(((12.4, 13.4, .7), (19.4, 9.8, .45), (51.6, 12.4, .75), (55, 21, .45), (9.8, 23.4, .45), (43.6, 9.4, .4)))
    # l'eclisse dietro
    tubo([(32 + 20.4 * math.cos(t), 31.4 + 20.4 * math.sin(t), Z + .4) for t in [2 * math.pi * k / 160 for k in range(160)]], 1.35, mat(ruvido=.3, vernice=.5, luce=.45, sfuma=[(11, '#fff6dd'), (30, '#ffd58c'), (52, '#d98a34')]), True)
    c = piano('M20.4 20.9C22.6 20 25.1 21 26.8 22.2H37.2C38.9 21 41.4 20 43.6 20.9C49.6 23.4 54 33 55.1 41.2C55.9 47.6 52.4 51.2 48.4 50C45 49 43.4 45.2 40.5 42.3C39.7 41.5 38.7 41.1 37.5 41.1H26.5C25.3 41.1 24.3 41.5 23.5 42.3C20.6 45.2 19 49 15.6 50C11.6 51.2 8.1 47.6 8.9 41.2C10 33 14.4 23.4 20.4 20.9Z')
    c = affinity.translate(liscia(c, 1.4), 0, -.6)
    gonfio(c, Z + 1.2, 8.6, 5.6, porcellana(20, 51, '#e6dcfb', ruvido=.34, vernice=.5), muro=1.2, morbido=14)
    scuro = smalto('#3b2a86', '#1c1150', 24, 40); zt = Z + 9.2
    solido(tratto('M20.6 26.4V34.8M16.4 30.6H24.8', 3.5), zt - .6, 1.9, scuro, .7)
    for x, y, a, b in ((43.6, 26.2, '#ffdf9a', '#f09a2e'), (47.9, 30.6, '#ff9f86', '#e54a34'), (43.6, 35, '#83ead2', '#159a8a'), (39.3, 30.6, '#8db0ff', '#2f5be2')):
        solido(tondo(x, y, 2.15), zt - .8, 2.2, smalto(a, b, y - 2, y + 2, vernice=.6), .8)
    solido(tondo(32, 29.6, 3.2), zt - .8, 1.6, dorato(26, 33), .6); solido(Polygon([(32, 27.9), (33.7, 29.6), (32, 31.3), (30.3, 29.6)]), zt + .5, .6, mat('#2a1a66', .4), .15)

@icona
def portale():
    tessera('#5f86f7', '#0d1440', '#2a45b4')
    stelle(((11.8, 14, .7), (17.4, 9.8, .45), (9.6, 24.4, .5), (54.4, 26, .5), (52.8, 11.4, .7)))
    luce = mat(ruvido=.6, luce=1.0, sfuma=[(15, '#ffb350'), (32, '#ffdf9c'), (47, '#fff8e6')])
    suolo = TESSERA.intersection(box(0, 47, 64, 64)).buffer(-.8); solido(suolo, Z - .6, 1.0, mat('#0b1236', .5), .2)
    cam = Polygon([(21.8, 47), (42.2, 47), (52.6, 59), (11.4, 59)]).intersection(TESSERA.buffer(-1.4)); solido(cam, Z + .2, .5, mat(ruvido=.6, luce=.55, sfuma=[(47, '#fff0c8'), (59, '#8f6a3a')]), .15)
    solido(piano('M19.4 47.2V28.4A12.6 12.6 0 0 1 44.6 28.4V47.2Z'), Z + .2, .8, luce, .2)
    arco = [(19.0, 47.4, Z + 3)] + [(32 - 13 * math.cos(t), 28.4 - 13 * math.sin(t), Z + 3) for t in [math.pi * k / 60 for k in range(61)]] + [(45.0, 47.4, Z + 3)]
    tubo(arco, 2.9, dorato(13, 48, metallo=.4), giri=18)
    for x in (19.0, 45.0): solido(rett(x - 4.1, 45.4, 8.2, 3.6, 1.2), Z, 6.8, dorato(44, 50, metallo=.4), .9)
    gemma(42.2, 18.4, Z + 6.4, 4.3)

@icona
def windows():
    base('cielo')
    a0, a1 = math.radians(-50), math.radians(226); R = 18.6
    arco = [(32 + R * math.cos(t), 32.6 + R * math.sin(t), Z + 3) for t in np.linspace(a0, a1, 120)]
    tubo(arco, 2.5, dorato(13, 52), giri=16)
    # la punta della freccia
    t = a1; px, py = 32 + R * math.cos(t), 32.6 + R * math.sin(t); dx, dy = -math.sin(t), math.cos(t); n = (-dy, dx)
    punta = Polygon([(px + dx * 6.6, py + dy * 6.6), (px - dx * 1.6 + n[0] * 6, py - dy * 1.6 + n[1] * 6), (px - dx * 1.6 - n[0] * 6, py - dy * 1.6 - n[1] * 6)])
    gonfio(liscia(punta.buffer(.8), .7), Z + .3, 5.6, 2.2, dorato(10, 26), muro=1.6)
    solido(rett(21.8, 23.6, 20.4, 17.6, 3.2), Z, 2.6, porcellana(23, 42), 1.0)
    solido(rett(23.4, 25.2, 17.2, 14.4, 2).intersection(box(0, 25.2, 64, 29.2)), Z + 2.4, .6, smalto('#4a78e8', '#2850d8', 25, 29), .15)
