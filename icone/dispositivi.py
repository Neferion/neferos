"""I dispositivi, senza tessera, e le icone di riserva del Gaming Center."""

from cartelle import *

E = {}
def cosa(f): E[f.__name__] = f; return f
T['indaco'] = ('#9aa6ff', '#3d38cc')

# --- Dispositivi -------------------------------------------------------------------------------

def lastra(stemma):
    solido(rett(4.6, 14.4, 54.8, 38, 7), 0, 7, smalto('#fbfcff', '#b9c4dd', 14, 53, metallo=.3, ruvido=.36), 2.4)
    solido(rett(4.6, 14.4, 54.8, 38, 7).buffer(-1.2).intersection(box(0, 42.6, 64, 64)).buffer(-.3), 6.6, .8, smalto('#5f6c93', '#39446a', 42, 52), .3)
    solido(rett(47.6, 45.6, 6, 2.5, 1.25), 7.2, .7, mat('#6fe8ff', .4, luce=1.0), .2); solido(rett(10.6, 45.7, 18, 2.2, 1.1), 7.2, .5, mat('#8b98bf', .5), .15)
    if stemma: gemma(32, 28.4, 6.6, 6.6)
    else: solido(rett(10.8, 20.4, 20, 2.6, 1.3), 6.8, .5, mat('#a5b1cf', .5), .15); solido(rett(10.8, 26, 12.4, 2.6, 1.3), 6.8, .5, mat('#bcc6de', .5), .15)

@cosa
def disco(): lastra(False)
@cosa
def disco_sistema(): lastra(True)

@cosa
def chiavetta():
    p = [solido(rett(24.6, 4.4, 14.8, 16, 1.6), 1.6, 4, argento(.26, '#f2f5ff'), .7), solido(unary_union([rett(27.6, 9, 3, 3.6, .5), rett(33.4, 9, 3, 3.6, .5)]), 5.2, .6, mat('#39446a', .5), .1),
         solido(rett(20.4, 18.6, 23.2, 41, 6), 0, 7.4, smalto('#8fb0ff', '#2f5be2', 14, 54), 2.4), solido(rett(20.4, 18.6, 23.2, 41, 6).buffer(-3.6), 6.9, 1.0, smalto('#7ba1ff', '#2850d8', 14, 54), .4),
         solido(tondo(32, 51.4, 2.6), 7.4, 1.0, dorato(44, 54), .4)]
    insieme(p, (32, 32, 0), (0, 0, -42), .94)

@cosa
def scheda():
    k = 1.17; q = lambda g: affinity.scale(g, k, k, origin=(32, 32.1))
    solido(q(liscia(piano('M20.6 10.8H37.2L45.6 19.2V50.4a3 3 0 0 1-3 3H21.4a3 3 0 0 1-3-3V13a2.2 2.2 0 0 1 2.2-2.2z'), .9)), 0, 5, smalto('#5264b0', '#1b2656', 7, 57), 1.3)
    for i in range(5): solido(q(rett(21.6 + i * 3.7, 13.8, 2.3, 7, .9)), 4.6, .8, dorato(10, 20), .3)
    solido(q(rett(21.4, 26.4, 21.2, 23.6, 2.4)), 4.6, .9, porcellana(25, 53), .3); solido(q(Polygon([(32, 31.6), (38.4, 38.2), (32, 44.8), (25.6, 38.2)]).buffer(.6)), 5.3, 1.1, dorato(31, 47), .45)

@cosa
def dischetto():
    m = mat('#eef2ff', .12, metallo=1); n = m.node_tree.nodes; l = m.node_tree.links
    geo = n.new('ShaderNodeNewGeometry'); sub = n.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (32, -32, 0); gr = n.new('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'; ra = n.new('ShaderNodeValToRGB')
    l.new(geo.outputs['Position'], sub.inputs[0]); l.new(sub.outputs[0], gr.inputs[0]); l.new(gr.outputs[0], ra.inputs[0])
    e = ra.color_ramp.elements; e[0].position = 0; e[0].color = lineare('#ffffff'); e[1].position = 1; e[1].color = lineare('#ffffff')
    for p, c in ((.08, '#bcd2ff'), (.14, '#d9b8ff'), (.2, '#ffc6d8'), (.27, '#ffe9b0'), (.33, '#c9f5dc'), (.4, '#ffffff'), (.56, '#ffffff'), (.62, '#c4f0ea'), (.69, '#b9ccff'), (.76, '#e2c2ff'), (.84, '#ffd9c2'), (.92, '#ffffff')): ra.color_ramp.elements.new(p).color = lineare(c)
    l.new(ra.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    tornito([(8.6, 0), (27.2, 0), (27.8, .5), (27.8, 1.1), (27.2, 1.6), (8.6, 1.6)], m, (32, 32, 0), 200)
    solido(tondo(32, 32, 9).difference(tondo(32, 32, 3.8)), .2, 1.8, mat('#dfe8ff', .15, vernice=.6), .4); solido(tondo(32, 32, 10).difference(tondo(32, 32, 8.8)), .4, 1.6, dorato(22, 42), .5)

@cosa
def cellulare():
    solido(rett(16.6, 3.4, 30.8, 57.2, 6.8), 0, 4.4, argento(.28, '#f4f7ff'), 1.6); solido(rett(18.6, 5.4, 26.8, 53.2, 5), 3.9, 1.0, mat(ruvido=.18, vernice=.8, luce=.16, sfuma=[(5, '#2b3a8c'), (32, '#8a4fb5'), (59, '#ffab78')]), .3)
    solido(rett(27, 8.2, 10, 2.6, 1.3), 4.7, .6, mat('#0a0f26', .3), .1)
    q = lambda x, a, b: solido(x, 4.7, .9, mat(ruvido=.6, sfuma=a), .2)
    s = rett(18.6, 5.4, 26.8, 53.2, 5)
    q(piano('M10 45C22 38 30 47 40 42S52 40 54 42V64H10Z').intersection(s), (41, '#5a2f95', 58, '#2a1c6e'), 0); solido(tondo(38, 24, 4), 4.7, 1.2, mat('#ffe4a8', .4, luce=.6), .5)

@cosa
def tastierina():
    solido(rett(3.4, 16.6, 57.2, 31.6, 6), 0, 4, smalto('#f6f8ff', '#b7c3de', 16, 49), 1.6)
    def t(x, y, l, o=False): solido(rett(x, y, l, 7, 2), 3.4, 2.6, dorato(y, y + 7) if o else smalto('#5b6a9f', '#2c3968', y, y + 7), .9)
    for k in range(6): t(7.4 + k * 8.4, 20.4, 7, k == 5)
    for k in range(6): t(7.4 + k * 8.4, 28.8, 7)
    t(7.4, 37.2, 7); t(15.8, 37.2, 32.2); t(49.4, 37.2, 7)

@cosa
def topo():
    g = affinity.scale(squircle(32, 32, 1, 2.6), 17.4, 27.6); ciottolo(g, 0, 10, porcellana(5, 59, '#cfdcf7', ruvido=.32), bordo=11, bombe=1.6, giri=30)
    solido(rett(31.45, 5, 1.1, 20, .5), 7.8, 4.6, mat('#93a5d2', .6), .1); solido(rett(28.6, 12.6, 6.8, 14.6, 3.4), 11.2, .9, mat('#5e6f9f', .5), .2)
    tornito([(0, -2.1), (3.6, -2.1), (4.2, -1.5), (4.2, 1.5), (3.6, 2.1), (0, 2.1)], dorato(12, 27), (32, 19.9, 10.9), 64, (0, math.radians(90), 0)).scale = (1, 1.3, 1)

def controller(z, ombra=True, scala=1.0, dove=(0, 0)):
    q = lambda g: affinity.translate(affinity.scale(g, scala, scala, origin=(32, 35)), *dove); y = lambda v: 35 + (v - 35) * scala + dove[1]; x = lambda v: 32 + (v - 32) * scala + dove[0]
    c = piano('M20.4 20.9C22.6 20 25.1 21 26.8 22.2H37.2C38.9 21 41.4 20 43.6 20.9C49.6 23.4 54 33 55.1 41.2C55.9 47.6 52.4 51.2 48.4 50C45 49 43.4 45.2 40.5 42.3C39.7 41.5 38.7 41.1 37.5 41.1H26.5C25.3 41.1 24.3 41.5 23.5 42.3C20.6 45.2 19 49 15.6 50C11.6 51.2 8.1 47.6 8.9 41.2C10 33 14.4 23.4 20.4 20.9Z')
    gonfio(q(liscia(c, 1.4)), z, 8.6 * scala, 5.6 * scala, porcellana(y(20), y(51), '#dfe3f8', ruvido=.34, vernice=.5), muro=1.2, morbido=14); zt = z + 8 * scala
    solido(q(tratto('M20.6 26.4V34.8M16.4 30.6H24.8', 3.5)), zt - .6, 1.9, smalto('#3b4a8f', '#19225a', y(24), y(40)), .7)
    for a, b, c1, c2 in ((43.6, 26.2, '#ffdf9a', '#f09a2e'), (47.9, 30.6, '#ff9f86', '#e54a34'), (43.6, 35, '#83ead2', '#159a8a'), (39.3, 30.6, '#8db0ff', '#2f5be2')): solido(tondo(x(a), y(b), 2.15 * scala), zt - .8, 2.2, smalto(c1, c2, y(b) - 2, y(b) + 2, vernice=.6), .8)
    solido(tondo(x(32), y(29.6), 3.2 * scala), zt - .8, 1.6, dorato(y(26), y(33)), .6); solido(q(Polygon([(32, 27.9), (33.7, 29.6), (32, 31.3), (30.3, 29.6)])), zt + .5, .6, mat('#2a1a66', .4), .15)

@cosa
def joypad(): controller(0, scala=1.18, dove=(0, -2.6))

@cosa
def stampante():
    solido(rett(16, 5.4, 32, 26, 3), 0, 2, porcellana(5, 30, ruvido=.6), .5); 
    for y, l in ((11, 20), (15.6, 20)): solido(rett(22, y, l, 2, 1), 1.8, .5, mat('#a5b1cf', .6), .15)
    solido(rett(4.6, 21.4, 54.8, 26, 6), .6, 9, smalto('#fbfcff', '#aebad8', 21, 48, ruvido=.36), 2.6); solido(rett(12.4, 33.6, 39.2, 5, 2.4), 9.2, .8, smalto('#39446a', '#1c2547', 33, 39), .3)
    solido(rett(15.8, 36.4, 32.4, 21.4, 2.6), 9.8, 1.0, porcellana(36, 58, '#d5def5', ruvido=.6), .4)
    for y, l in ((42.8, 20), (47.4, 13)): solido(rett(21.6, y, l, 2, 1), 10.6, .5, mat('#8a9bcb', .6), .15)
    solido(tondo(50.8, 27.6, 1.8), 9.2, .9, mat('#6fe8ff', .4, luce=1.0), .3); solido(rett(12.4, 26.4, 11, 2.6, 1.3), 9.2, .6, dorato(26, 29), .2)

@cosa
def cuffie():
    a = [(32 - 21 * math.cos(t), 32 - 21.4 * math.sin(t), 6) for t in np.linspace(-.08, math.pi + .08, 90)]; tubo(a, 2.7, smalto('#5264b0', '#1b2656', 8, 34), giri=18)
    b = [(32 - 21 * math.cos(t), 32 - 21.4 * math.sin(t), 7.6) for t in np.linspace(.75, math.pi - .75, 60)]; tubo(b, 3.5, smalto('#7ba1ff', '#2850d8', 8, 26), giri=18)
    for s in (-1, 1):
        x = 32 + s * 20.4
        solido(rett(x - 7.6, 30.4, 15.2, 25.4, 7), 0, 12, smalto('#8fb0ff', '#2f5be2', 30, 56), 4.6); solido(rett(x - 3.6, 35.6, 7.2, 15, 3.6), 11.6, 1.2, dorato(35, 51), .5)

@cosa
def server():
    for k in range(3):
        y = 7.4 + k * 17.2; solido(rett(6.4, y, 51.2, 15.2, 4.6), 0, 6.4, smalto('#5b6a9f', '#26315c', y, y + 15), 2.0)
        for j, c in enumerate(('#6ff0c8', '#6fe8ff', '#ffd077')): solido(tondo(14 + j * 5.2, y + 7.6, 1.6), 6.1, 1.0, mat(c, .4, luce=.9 if (j + k) % 3 != 2 else .25), .35)
        solido(rett(32.6, y + 6.2, 18.4, 2.8, 1.4), 6.1, .8, smalto('#a9b6da', '#8494c4', y + 6, y + 9), .25)

def schermo(x, y, l, a, z, r=2.4):
    g = rett(x, y, l, a, r); solido(g, z, .8, mat(ruvido=.4, vernice=.5, luce=.1, sfuma=[(y, '#2b3a8c'), (y + a * .55, '#9a55ad'), (y + a, '#ffab78')]), .2)
    solido(piano(f'M{x} {y+a*.66}C{x+l*.25} {y+a*.46} {x+l*.42} {y+a*.76} {x+l*.62} {y+a*.64}S{x+l*.9} {y+a*.52} {x+l} {y+a*.6}V{y+a}H{x}z').intersection(g), z + .6, .7, mat(ruvido=.7, sfuma=(y + a * .5, '#8a4fb5', y + a, '#5a2f95')), .15)
    solido(piano(f'M{x} {y+a*.84}C{x+l*.3} {y+a*.96} {x+l*.45} {y+a*.64} {x+l*.7} {y+a*.78}S{x+l*.92} {y+a*.9} {x+l} {y+a*.82}V{y+a}H{x}z').intersection(g), z + 1.1, .7, mat(ruvido=.7, sfuma=(y + a * .65, '#4b2f8f', y + a, '#1d1a5c')), .15)
    solido(tondo(x + l * .72, y + a * .3, a * .085), z + .7, .9, mat('#ffe4a8', .4, luce=.6), .3)

@cosa
def computer():
    solido(rett(26.6, 44, 10.8, 11, 1), 0, 2, argento(.35), .5); solido(rett(18.4, 53, 27.2, 4.6, 2.3), 0, 4, argento(.3, '#f1f4fc'), 1.4)
    solido(rett(3.6, 7.4, 56.8, 40, 5.4), 1, 4, argento(.3, '#f1f4fc'), 1.5); solido(rett(6, 9.8, 52, 35.2, 3.4), 4.6, .6, mat('#0c1230', .3, vernice=.6), .2); schermo(7.4, 11.2, 49.2, 32.4, 5)

@cosa
def portatile():
    solido(rett(9.4, 11, 45.2, 33, 4), 1, 3, argento(.3, '#eef2fb'), 1.2); solido(rett(11.2, 12.8, 41.6, 29.6, 2.4), 3.6, .6, mat('#0c1230', .3, vernice=.6), .2); schermo(12.6, 14.2, 38.8, 26.6, 4, 1.4)
    solido(liscia(piano('M4.4 44H59.6V46.8a6 6 0 0 1-6 6H10.4a6 6 0 0 1-6-6z'), .9), 1.6, 5.4, smalto('#fbfcff', '#aebad8', 44, 53, metallo=.3), 1.6); solido(rett(26, 44.4, 12, 2.6, 1.2), 6.6, .6, mat('#8b98bf', .5), .2)

@cosa
def fotocamera():
    solido(rett(20.4, 11.4, 23.2, 14, 4), 0, 6, smalto('#5b6a9f', '#26315c', 11, 24), 1.8); solido(rett(4.4, 17.4, 55.2, 36.6, 7), 0, 8, smalto('#5264a8', '#1a2350', 17, 54), 2.6); solido(rett(4.4, 24.4, 55.2, 3, 0).intersection(rett(4.4, 17.4, 55.2, 36.6, 7).buffer(-.6)), 7.5, .9, dorato(24, 28), .3)
    solido(rett(46.6, 19.6, 7.4, 3, 1.5), 7.4, .8, mat('#ffffff', .3, luce=.6), .3); c = (32, 36.6, 7)
    tornito([(14.8, 0), (14.8, 3.4), (14, 4.6), (12.4, 4.8), (11.6, 3.8), (11.3, 1.6), (0, 1.4)], argento(.24, '#f4f7ff'), c); tornito([(11.3, 2.6), (9, 3.4), (8.8, 2.2), (0, 2.2)], mat('#10162f', .3, vernice=.6), c)
    tornito([(8.8, 2.6), (7.2, 4.1), (4.4, 5.3), (0, 5.8)], mat(ruvido=.06, vernice=1, vernice_ruvida=.02, sfuma=[(29, '#7a5cff'), (37, '#1d2f9c'), (44, '#22b7c9')]), c); sfera(29, 32.8, 12.4, 1.4, mat('#ffffff', .3, luce=1.2), (1, .8, .4))

# --- Le riserve del Gaming Center ---------------------------------------------------------------

@cosa
def gc_ai():
    base('indaco'); gonfio(liscia(piano('M20.5 15.5h23a7 7 0 0 1 7 7v13a7 7 0 0 1-7 7H33.4l-8.7 7.1a1.1 1.1 0 0 1-1.8-.85V42.5h-2.4a7 7 0 0 1-7-7v-13a7 7 0 0 1 7-7z'), .9), Z - .4, 4.4, 1.7, porcellana(15, 50), muro=2.2)
    st = lambda x, y, r: Polygon([(x + (r if k % 2 == 0 else r * .36) * math.sin(math.pi * k / 4), y - (r if k % 2 == 0 else r * .36) * math.cos(math.pi * k / 4)) for k in range(8)])
    gonfio(liscia(st(30.2, 29.4, 9.4).buffer(.5), .5), Z + 3.8, 2.4, 1.5, dorato(20, 39)); gonfio(liscia(st(41.4, 22.4, 4.2).buffer(.3), .3), Z + 3.8, 1.6, .9, dorato(18, 27))
@cosa
def gc_emulatore():
    base('giada'); solido(rett(12.4, 40.4, 39.2, 11.4, 4.4), Z, 7, porcellana(40, 52), 2.2); solido(rett(29.4, 24, 5.2, 18, 2), Z + 2, 3.6, argento(.25), 1.4); sfera(32, 20.4, Z + 4, 8.8, mat(ruvido=.28, vernice=.8, sfuma=[(12, '#ffb29a'), (30, '#dd3f2b')])); solido(tondo(44.4, 44.4, 2.6), Z + 6.4, 1.8, dorato(41, 48), .7)
@cosa
def gc_gioco(): base('corallo'); controller(Z, scala=.92, dove=(0, -2.4))
@cosa
def gc_mod():
    base('giada'); gonfio(liscia(affinity.translate(piano('M26.6 19.2a5.6 5.6 0 1 1 11 0v1.6h7a3.4 3.4 0 0 1 3.4 3.4v6.4h-1.6a5.6 5.6 0 1 0 0 11H48v5.8a3.4 3.4 0 0 1-3.4 3.4h-25a3.4 3.4 0 0 1-3.4-3.4V24.2a3.4 3.4 0 0 1 3.4-3.4h7z'), 0, .4), .8), Z - .4, 5.2, 1.9, porcellana(13, 51), muro=2.6)
@cosa
def gc_proton():
    base('indaco')
    for g in (28, -28):
        pt = [(20.4 * math.cos(t), 7.6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 140, endpoint=False)]; a = math.radians(g)
        tubo([(32 + x * math.cos(a) - y * math.sin(a), 32 + x * math.sin(a) + y * math.cos(a), Z + 7 + 4 * math.sin(t)) for (x, y), t in zip(pt, np.linspace(0, 2 * math.pi, 140, endpoint=False))], 1.35, porcellana(16, 48), True)
    sfera(32, 32, Z + 7, 7.4, dorato(25, 40)); 
    for g, t in ((28, 2.7), (-28, .45)): a = math.radians(g); x, y = 20.4 * math.cos(t), 7.6 * math.sin(t); sfera(32 + x * math.cos(a) - y * math.sin(a), 32 + x * math.sin(a) + y * math.cos(a), Z + 7 + 4 * math.sin(t), 3.0, smalto('#8ee9ff', '#2f9df0', 18, 46))
@cosa
def gc_strumento():
    base('grafite'); g = unary_union([rett(28.2, 26, 7.6, 28, 3.8), piano('M22.2 10.8v9.2l5.2 5.7h9.2l5.2-5.7v-9.2l-5.8 3.2v5l-4 2.5-4-2.5v-5z')]); g = affinity.rotate(liscia(g, .7), 42, origin=(32, 32))
    gonfio(liscia(g, .5), Z - .4, 4.8, 1.5, argento(.26, '#f0f4ff'), muro=2.4); solido(affinity.rotate(rett(30.4, 33, 3.2, 14.4, 1.6), 42, origin=(32, 32)), Z + 4, .7, dorato(30, 50), .3)
def borsa(t):
    base(t); tubo([(24.4, 27, Z + 2), (24.4, 21.2, Z + 2)] + [(32 - 7.6 * math.cos(a), 21.2 - 7.6 * math.sin(a), Z + 2) for a in np.linspace(0, math.pi, 40)] + [(39.6, 21.2, Z + 2), (39.6, 27, Z + 2)], 1.6, dorato(12, 27)); gonfio(liscia(piano('M18.6 23.5h26.8l2.2 22.3a3.4 3.4 0 0 1-3.4 3.7H19.8a3.4 3.4 0 0 1-3.4-3.7z'), 1.2), Z - .4, 5.4, 1.9, porcellana(23, 50), muro=2.8)
    for x in (24.4, 39.6): solido(tondo(x, 27.6, 1.6), Z + 4.7, .8, dorato(26, 30), .3)
def nube(t):
    base(t); mb = bpy.data.metaballs.new('n'); mb.resolution = mb.render_resolution = .35; mb.threshold = .35; o = bpy.data.objects.new('n', mb); bpy.context.scene.collection.objects.link(o)
    for x, y, r in ((20.6, 37, 9), (31, 28.4, 12), (42.8, 35.4, 10.2), (31.6, 39.6, 8.4), (25, 39.6, 7.8), (39, 39.6, 7.8)): e = mb.elements.new(); e.co = (x, -y, Z + 9); e.radius = r * 1.32
    mb.materials.append(porcellana(17, 48, '#d3def8', ruvido=.5))
for n, t in (('acqua', 'giada'), ('arancio', 'corallo'), ('blu', 'zaffiro'), ('notte', 'notte')): E[f'gc_negozio_{n}'] = (lambda t=t: borsa(t))
for n, t in (('acqua', 'giada'), ('arancio', 'corallo'), ('blu', 'zaffiro'), ('notte', 'notte'), ('viola', 'viola')): E[f'gc_nube_{n}'] = (lambda t=t: nube(t))

