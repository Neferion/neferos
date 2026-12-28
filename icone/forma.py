"""Gli attrezzi per modellare le icone di NeferOS in 3D, con Blender usato come libreria di Python.

Si disegna su un foglio 64 x 64, come negli SVG: x verso destra, y verso il basso. In piu' c'e' z, che viene verso chi guarda.
Prima si fanno le figure piane con shapely, poi solido(), gonfio(), tornito() e tubo() le trasformano in oggetti.
"""
import math
import time

import bpy  # prima di addon_utils: e' lui che lo rende visibile
import addon_utils  # isort: skip
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
import svgelements as se

addon_utils.enable("cycles", default_set=True)


# --- Forme piane (shapely, coordinate SVG) -----------------------------------------------------

def rett(x, y, l, a, r=0, n=24):
    """rettangolo con gli angoli tondi"""
    r = min(r, l / 2, a / 2)
    return box(x, y, x + l, y + a) if r <= 0 else box(x + r, y + r, x + l - r, y + a - r).buffer(r, quad_segs=n)

def tondo(x, y, r, n=64):
    return Point(x, y).buffer(r, quad_segs=n)

def linea(punti, s, n=24):
    return LineString(punti).buffer(s / 2, quad_segs=n)

def squircle(cx, cy, r, e=5.0, n=360):
    p = []
    for k in range(n):
        t = 2 * math.pi * k / n; c, s = math.cos(t), math.sin(t)
        p.append((cx + r * math.copysign(abs(c) ** (2 / e), c), cy + r * math.copysign(abs(s) ** (2 / e), s)))
    return Polygon(p)

def traccia(d, passo=.12):
    """i punti di un tracciato SVG, un elenco per pezzo"""
    fuori = []
    for sotto in se.Path(d).as_subpaths():
        p = []
        for seg in se.Path(sotto):
            if isinstance(seg, se.Move): continue
            n = 1 if isinstance(seg, (se.Line, se.Close)) else max(6, int(seg.length() / passo))
            if not p and seg.start is not None: p.append((seg.start.x, seg.start.y))
            for k in range(1, n + 1):
                q = seg.point(k / n); p.append((q.x, q.y))
        netto = [p[0]] if p else []
        for a in p[1:]:
            if math.dist(a, netto[-1]) > 1e-4: netto.append(a)
        fuori.append(netto)
    return fuori

def piano(d):
    """la figura piena di un tracciato SVG (i pezzi dentro altri pezzi sono buchi)"""
    g = Polygon()
    for p in traccia(d):
        if len(p) > 2: g = g.symmetric_difference(Polygon(p).buffer(0))
    return g

def tratto(d, s, n=16):
    """la figura di una linea con lo spessore, punte tonde"""
    return unary_union([LineString(p).buffer(s / 2, quad_segs=n) for p in traccia(d) if len(p) > 1])

def liscia(g, r):
    """arrotonda gli spigoli, dentro e fuori"""
    return g.buffer(-r, quad_segs=16).buffer(2 * r, quad_segs=16).buffer(-r, quad_segs=16)


# --- Scena -------------------------------------------------------------------------------------

def _pulisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("cycles", default_set=True)

def lineare(c):
    c = c.lstrip('#'); v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v) + (1.0,)

def scena(lato=512, campioni=48, luce=1.0, vista='Standard'):
    _pulisci()
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = campioni; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception as e: print('senza denoiser', e)
    c.max_bounces = 10; c.transmission_bounces = 10; c.transparent_max_bounces = 16; c.glossy_bounces = 6; c.diffuse_bounces = 4
    c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = .5
    s.render.film_transparent = True; c.film_transparent_glass = False
    s.render.resolution_x = s.render.resolution_y = lato; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
    s.view_settings.view_transform = vista; s.view_settings.look = 'None'
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 64; cam.clip_end = 500
    o = bpy.data.objects.new('c', cam); o.location = (32, -32, 200); s.collection.objects.link(o); s.camera = o
    # studio: cielo chiaro in alto, scuro in basso, per i riflessi
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; n.clear()
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); ma = n.new('ShaderNodeMapRange'); ra = n.new('ShaderNodeValToRGB'); bg = n.new('ShaderNodeBackground'); ou = n.new('ShaderNodeOutputWorld')
    l.new(tc.outputs['Generated'], sep.inputs[0]); l.new(sep.outputs['Y'], ma.inputs['Value']); ma.inputs['From Min'].default_value = -1; ma.inputs['From Max'].default_value = 1
    l.new(ma.outputs[0], ra.inputs[0]); l.new(ra.outputs[0], bg.inputs[0]); l.new(bg.outputs[0], ou.inputs[0])
    e = ra.color_ramp.elements; e[0].position = 0; e[0].color = (.3, .32, .4, 1); e[1].position = 1; e[1].color = (1.0, 1.0, 1.0, 1)
    m = ra.color_ramp.elements.new(.5); m.color = (.58, .6, .66, 1); m = ra.color_ramp.elements.new(.72); m.color = (.93, .94, .98, 1)
    bg.inputs[1].default_value = .75 * luce
    lampada((32, 30, 95), (32, -32, 0), 64, 56, 56000 * luce)          # la luce grande, dall'alto davanti
    lampada((-34, -4, 60), (32, -32, 0), 30, 50, 9000 * luce)          # un filo da sinistra
    return s

def lampada(dove, verso, l, a, forza, colore=(1, 1, 1)):
    from mathutils import Vector
    d = bpy.data.lights.new('l', 'AREA'); d.shape = 'RECTANGLE'; d.size = l; d.size_y = a; d.energy = forza; d.color = colore
    o = bpy.data.objects.new('l', d); o.location = dove
    o.rotation_euler = (Vector(verso) - Vector(dove)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o); return o


# --- Materiali ---------------------------------------------------------------------------------

def mat(colore='#ffffff', ruvido=.35, metallo=0., vernice=0., vetro=0., ior=1.45, luce=0., sotto=0., sfuma=None, coperto=1.0, vernice_ruvida=.05, speculare=.5):
    """sfuma: (y in alto, colore, y in basso, colore) in punti del foglio, oppure un elenco [(y, colore), ...]"""
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); i = b.inputs
    i['Base Color'].default_value = lineare(colore); i['Roughness'].default_value = ruvido; i['Metallic'].default_value = metallo; i['IOR'].default_value = ior
    i['Coat Weight'].default_value = vernice; i['Coat Roughness'].default_value = vernice_ruvida; i['Transmission Weight'].default_value = vetro; i['Specular IOR Level'].default_value = speculare
    i['Alpha'].default_value = coperto
    if sotto: i['Subsurface Weight'].default_value = sotto; i['Subsurface Radius'].default_value = (3, 3, 4); i['Subsurface Scale'].default_value = 1.0
    uscita = None
    if sfuma:
        if len(sfuma) == 4 and not isinstance(sfuma[0], tuple): sfuma = [(sfuma[0], sfuma[1]), (sfuma[2], sfuma[3])]
        geo = n.new('ShaderNodeNewGeometry'); sep = n.new('ShaderNodeSeparateXYZ'); ma = n.new('ShaderNodeMapRange'); ra = n.new('ShaderNodeValToRGB')
        l.new(geo.outputs['Position'], sep.inputs[0]); l.new(sep.outputs['Y'], ma.inputs['Value'])
        alto, basso = sfuma[0][0], sfuma[-1][0]; ma.inputs['From Min'].default_value = -alto; ma.inputs['From Max'].default_value = -basso
        l.new(ma.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements
        e[0].position = 0; e[0].color = lineare(sfuma[0][1]); e[1].position = 1; e[1].color = lineare(sfuma[-1][1])
        for y, c in sfuma[1:-1]:
            q = ra.color_ramp.elements.new((y - alto) / (basso - alto)); q.color = lineare(c)
        l.new(ra.outputs[0], i['Base Color']); uscita = ra.outputs[0]
    if luce:
        i['Emission Strength'].default_value = luce
        if uscita: l.new(uscita, i['Emission Color'])
        else: i['Emission Color'].default_value = lineare(colore)
    return m

def oro(ruvido=.3, chiaro='#ffd488'):
    return mat(chiaro, ruvido, metallo=.92, vernice=.3)

def dorato(y0, y1, **k):
    """oro satinato, che resta oro anche visto di piatto"""
    return mat(sfuma=[(y0, '#fff0c6'), (y0 + (y1 - y0) * .4, '#ffd077'), (y1, '#f0a23a')], **({'ruvido': .3, 'metallo': .25, 'vernice': .6, 'vernice_ruvida': .1} | k))

def smalto(alto, basso, y0, y1, **k):
    """vernice piena che sfuma dall'alto in basso"""
    k = {'ruvido': .4, 'vernice': .3, 'vernice_ruvida': .12} | k
    return mat(sfuma=(y0, alto, y1, basso), **k)

def porcellana(y0=10, y1=54, basso='#dbe4f8', **k):
    return smalto('#ffffff', basso, y0, y1, **k)

def argento(ruvido=.28, chiaro='#e4e9f5'):
    return mat(chiaro, ruvido, metallo=1.0)


# --- Solidi ------------------------------------------------------------------------------------

def _poligoni(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(p, Polygon) and p.area > 1e-3]

def solido(g, z, alto, m, smusso=.8, giri=8, nome='s'):
    """estrude una figura piana da z a z + alto, con gli spigoli tondi"""
    c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    smusso = min(smusso, alto / 2 - 1e-3) if alto > 0 else 0
    for p in _poligoni(g):
        p = orient(p.simplify(.004))
        for anello in [p.exterior, *p.interiors]:
            q = list(anello.coords)[:-1]
            if len(q) < 3: continue
            s = c.splines.new('POLY'); s.points.add(len(q) - 1)
            for k, (x, y) in enumerate(q): s.points[k].co = (x, -y, 0, 1)
            s.use_cyclic_u = True
    c.extrude = max(0, alto / 2 - smusso); c.bevel_depth = smusso; c.bevel_resolution = giri; c.offset = -smusso
    o = bpy.data.objects.new(nome, c); o.location = (0, 0, z + alto / 2); bpy.context.scene.collection.objects.link(o)
    c.materials.append(m)
    for s in c.splines: s.use_smooth = True
    return o

def ciottolo(g, z, alto, m, bordo=2.2, bombe=.6, giri=18, centro=None):
    """una tessera bombata: bordo tondo e faccia appena curva, cosi' la luce ci scivola sopra. g dev'essere convessa"""
    p = _poligoni(g)[0]; q = list(p.exterior.coords)[:-1]; n = len(q)
    cx, cy = centro or (p.centroid.x, p.centroid.y)
    anelli = []
    # bordo: un quarto di superellisse, rientrando in modo uguale su tutti i lati
    for k in range(giri + 1):
        t = k / giri * math.pi / 2; rientro = bordo * (1 - math.cos(t) ** .9); h = (alto) * math.sin(t) ** .9
        anelli.append((rientro, h))
    verts, facce = [], []
    ext = np.array(q); c = np.array([cx, cy])
    # la normale in ogni punto, per rientrare di quanto si vuole
    pre, suc = np.roll(ext, 1, 0), np.roll(ext, -1, 0); tg = suc - pre; tg /= np.linalg.norm(tg, axis=1)[:, None]; nor = np.stack([-tg[:, 1], tg[:, 0]], 1)
    if np.mean(np.sum((c - ext) * nor, 1)) < 0: nor = -nor
    righe = [ext + nor * r for r, _ in anelli]; quote = [np.full(n, h) for _, h in anelli]
    base = righe[-1]
    for k in range(1, 15):
        f = 1 - k / 14; righe.append(c + (base - c) * f); quote.append(np.full(n, alto))
    raggio = np.max(np.linalg.norm(ext - c, axis=1))
    for r, h in zip(righe, quote):
        d = np.linalg.norm(r - c, axis=1) / raggio
        for (x, y), zz, dd in zip(r, h, d): verts.append((x, -y, z + zz + bombe * (1 - dd ** 2) * min(1, zz / alto)))
    R = len(righe)
    for a in range(R - 1):
        for b in range(n): facce.append((a * n + b, a * n + (b + 1) % n, (a + 1) * n + (b + 1) % n, (a + 1) * n + b))
    me = bpy.data.meshes.new('ciottolo'); me.from_pydata(verts, [], facce); me.update()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('ciottolo', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return o

def tornito(profilo, m, dove=(32, 32, 0), giri=128, piega=(0, 0, 0), onde=None):
    """un solido di rotazione. profilo: [(raggio, altezza), ...] lungo l'asse"""
    verts, facce = [], []; n = len(profilo)
    for k in range(giri):
        t = 2 * math.pi * k / giri
        for r, h in profilo:
            if onde and r > 1: r += onde[1] * math.cos(onde[0] * t)
            verts.append((r * math.cos(t), r * math.sin(t), h))
    for k in range(giri):
        for a in range(n - 1): facce.append((k * n + a, ((k + 1) % giri) * n + a, ((k + 1) % giri) * n + a + 1, k * n + a + 1))
    me = bpy.data.meshes.new('tornito'); me.from_pydata(verts, [], facce); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('tornito', me); o.location = (dove[0], -dove[1], dove[2]); o.rotation_euler = piega
    bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o

def tubo(punti, r, m, chiuso=False, giri=12):
    """un filo tondo che passa per i punti (x, y, z)"""
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = giri; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(punti) - 1)
    for k, (x, y, z) in enumerate(punti): s.points[k].co = (x, -y, z, 1)
    s.use_cyclic_u = chiuso; s.use_smooth = True
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o

def sfera(x, y, z, r, m, schiaccia=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=(x, -y, z)); o = bpy.context.object; o.scale = schiaccia
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def insieme(oggetti, perno=(32, 32, 0), giro=(0, 0, 0), scala=1.0, sposta=(0, 0, 0)):
    """ruota piu' solidi come se fossero uno solo, intorno a un perno"""
    v = bpy.data.objects.new('perno', None); v.location = (perno[0], -perno[1], perno[2]); bpy.context.scene.collection.objects.link(v)
    bpy.context.view_layer.update()
    for o in oggetti:
        mw = o.matrix_world.copy(); o.parent = v; o.matrix_parent_inverse = v.matrix_world.inverted(); o.matrix_world = mw
    v.rotation_euler = tuple(math.radians(a) for a in giro); v.scale = (scala,) * 3
    v.location = (perno[0] + sposta[0], -perno[1] - sposta[1], perno[2] + sposta[2]); return v


# --- La tessera e la foto ----------------------------------------------------------------------

TESSERA = squircle(32, 32, 27.6, 5.0)

def tessera(alto, basso, mezzo=None, ruvido=.42, vernice=.35, bombe=1.0):
    g = [(4, alto), (60, basso)] if mezzo is None else [(4, alto), (32, mezzo), (60, basso)]
    return ciottolo(TESSERA, 0, 4, mat(ruvido=ruvido, vernice=vernice, vernice_ruvida=.12, sfuma=g), bordo=2.0, bombe=bombe)

def scatta(file, ombra=(.0, 1.1, 1.5, .34)):
    """foto, poi l'ombra sotto: (sposta x, sposta y, sfoca, forza) in punti del foglio"""
    from PIL import Image, ImageFilter
    s = bpy.context.scene; s.render.filepath = str(file); t = time.time(); bpy.ops.render.render(write_still=True)
    im = Image.open(file).convert('RGBA'); k = im.width / 64
    if ombra:
        a = im.split()[3]; dx, dy, sf, fo = ombra
        velo = Image.new('L', im.size, 0); velo.paste(a, (round(dx * k), round(dy * k))); velo = velo.filter(ImageFilter.GaussianBlur(sf * k)).point(lambda v: int(v * fo))
        sotto = Image.new('RGBA', im.size, (3, 7, 24, 0)); sotto.putalpha(velo); im = Image.alpha_composite(sotto, im)
    im.save(file); return time.time() - t

T = {
    'zaffiro': ('#7ba1ff', '#2850d8'), 'notte': ('#40508e', '#0c1431'), 'grafite': ('#68728f', '#262d44'), 'perla': ('#ffffff', '#eaf0fc'),
    'corallo': ('#ff9f7e', '#e04b36'), 'ambra': ('#ffdc92', '#f0982b'), 'giada': ('#6fe3cb', '#118b80'), 'viola': ('#b095ff', '#5630d4'),
    'cielo': ('#8ed8ff', '#2a84e2'), 'rosa': ('#ffa6c8', '#da3f7c'), 'prato': ('#94e8a4', '#28995a'),
}
def base(nome, **k): return tessera(*T[nome], **k)
Z = 4.4   # dove appoggiano gli oggetti


def scritta(testo, x, y, corpo, peso='Bold', spazio=0.):
    """la figura di una scritta in Inter: x e' il centro, y la linea di base"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    f = TTFont(f'/usr/share/fonts/opentype/inter/InterDisplay-{peso}.otf'); gs = f.getGlyphSet(); cm = f.getBestCmap(); k = corpo / f['head'].unitsPerEm; pezzi = []; av = 0
    for c in testo:
        g = cm[ord(c)]; pen = SVGPathPen(gs); gs[g].draw(pen); d = pen.getCommands()
        if d: pezzi.append(affinity.translate(affinity.scale(piano(d), k, -k, origin=(0, 0)), av, 0))
        av += gs[g].width * k + spazio
    return affinity.translate(unary_union(pezzi), x - (av - spazio) / 2, y)

def isometrico(oggetti, dove, piega=-55, giro=45):
    """mette in prospettiva dei solidi costruiti intorno all'origine"""
    from mathutils import Matrix
    v = bpy.data.objects.new('iso', None); v.location = (dove[0], -dove[1], dove[2]); bpy.context.scene.collection.objects.link(v)
    for o in oggetti: o.parent = v
    v.rotation_euler = (Matrix.Rotation(math.radians(piega), 4, 'X') @ Matrix.Rotation(math.radians(giro), 4, 'Z')).to_euler(); return v

def velo(colore, coperto, ruvido=.1, sfuma=None):
    """vetro sottile: lascia vedere dietro senza deformare, e prende i riflessi"""
    return mat(colore, ruvido, coperto=coperto, vernice=.0, speculare=.6, sfuma=sfuma)


def gonfio(g, z, alto, largo, m, muro=0., bombe=0., passo=.42, morbido=0):
    """solleva una figura qualsiasi con il bordo tondo largo quanto si vuole, senza pieghe: buona per lettere e forme gonfie"""
    import shapely
    from scipy.spatial import Delaunay
    pezzi = []
    for p in _poligoni(g):
        dist_max = 0; anelli = [(0., 0.)] + ([(0., muro)] if muro else [])
        n = 14; curva = [(largo * (1 - math.cos(math.radians(90 * k / n))), muro + (alto - muro) * math.sin(math.radians(90 * k / n))) for k in range(1, n + 1)]
        d = largo + passo; interni = []
        while not p.buffer(-d).is_empty: interni.append(d); d += passo * (1.0 if d < 3 else 1.8)
        fondo = d
        def campiona(q, s):
            f = []
            for r in _poligoni(q):
                for a in [r.exterior, *r.interiors]:
                    k = max(12, int(a.length / s)); f += [a.interpolate(j / k, normalized=True).coords[0] for j in range(k)]
            return f
        P2, Zz = [], []
        orlo = campiona(p, passo * .55)
        for (dd, h) in curva:
            if dd <= 0: continue
            q = p.buffer(-dd, quad_segs=12)
            if q.is_empty: break
            c = campiona(q, passo * (.6 if dd < 1.2 else .9)); P2 += c; Zz += [h] * len(c)
        for dd in interni:
            c = campiona(p.buffer(-dd, quad_segs=8), passo * 1.2); P2 += c; Zz += [alto + bombe * (1 - (1 - min(1, (dd - largo) / max(.1, fondo - largo))) ** 2)] * len(c)
        base = len(orlo); T2 = np.array(orlo + P2); Z2 = np.array([muro] * base + Zz)
        # punti doppi: via
        _, unici = np.unique(np.round(T2, 4), axis=0, return_index=True); unici.sort(); T2, Z2 = T2[unici], Z2[unici]
        tri = Delaunay(T2).simplices; cen = T2[tri].mean(1); ok = shapely.contains_xy(p.buffer(1e-4), cen[:, 0], cen[:, 1]); tri = tri[ok]
        if morbido:
            vic = [[] for _ in T2]
            for a, b, c in tri: vic[a] += [b, c]; vic[b] += [a, c]; vic[c] += [a, b]
            libero = shapely.distance(p.boundary, shapely.points(T2)) > largo * .35
            for _ in range(morbido): Z2 = np.array([np.mean(Z2[v]) * .6 + Z2[i] * .4 if libero[i] and v else Z2[i] for i, v in enumerate(vic)])
        verts = [(x, -y, z + h) for (x, y), h in zip(T2, Z2)]; facce = [tuple(int(v) for v in t) for t in tri]
        # il muro, dal bordo in giu'
        if muro:
            for a in [p.exterior, *p.interiors]:
                k = max(12, int(a.length / (passo * .55))); c = [a.interpolate(j / k, normalized=True).coords[0] for j in range(k)]; i0 = len(verts)
                verts += [(x, -y, z + muro) for x, y in c] + [(x, -y, z) for x, y in c]
                facce += [(i0 + j, i0 + (j + 1) % k, i0 + k + (j + 1) % k, i0 + k + j) for j in range(k)]
        me = bpy.data.meshes.new('gonfio'); me.from_pydata(verts, [], facce); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('gonfio', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); pezzi.append(o)
    return pezzi
