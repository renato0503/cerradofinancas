"""T7 · sala de reunião em path tracing (Blender 5 / Cycles / OptiX).
Uso: blender -b --factory-startup -P cena.py -- PLANO [--q 64] [--esc 50] [--quadros 10,40]
Cada plano é montado e animado sozinho: tudo é função do tempo da locução (t em segundos, 30 fps)."""
import bpy, math, random, sys, os
from mathutils import Vector, Quaternion, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit3d import *

A = sys.argv[sys.argv.index("--")+1:]
PL = A[0]
def arg(n, d): return type(d)(A[A.index(n)+1]) if n in A else d
QUADROS = arg("--quadros", "")
TEX = "D:/cache/t7-blender/tex/"
PLANOS = {"A": (0, 81), "B": (81, 156), "C": (156, 254), "D": (254, 451), "E": (451, 643), "F1": (643, 757),
          "F2": (757, 840), "G": (840, 939), "H": (939, 990)}
F0, F1 = PLANOS[PL]
random.seed(7)
V = Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o)


def animar(o, fn, props=("location",)):
    """fn(t) devolve os valores na ordem de props. Grava um quadro a mais nas pontas (motion blur)."""
    for f in range(F0-1, F1+2):
        vals = fn(f/FPS)
        for p, v in zip(props, vals if len(props) > 1 else (vals,)):
            if p.startswith("["): o[p[2:-2]] = v
            else: setattr(o, p, v)
            o.keyframe_insert(p, frame=f)

def chave(alvo, prop, fn):
    for f in range(F0-1, F1+2): setattr(alvo, prop, fn(f/FPS)); alvo.keyframe_insert(prop, frame=f)


# ================================================================= sala
walnut = pbr("nogueira", "american_walnut_veneer", .9, (0, 0, math.pi/2), .75, .72, coat=.08, sat=2.0)
walpar = pbr("nogueira_parede", "american_walnut_veneer", .6, (0, math.pi/2, 0), 1., .55)
concreto = pbr("concreto", "brushed_concrete_03", .4, rmul=1.1, brilho=.8, sat=.6)
piso = pbr("piso", "concrete_floor_02", .45, rmul=.8, brilho=.42, sat=.5)
preto = mat("preto", (.012, .012, .014), .35)
aluminio = mat("aluminio", (.62, .63, .66), .3, 1.); branco = mat("teto", (.62, .61, .59), .9)
XE, XD, YF, YT, ZT = -2.15, 2.35, 3.3, -3.6, 3.2
objeto("piso", [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], piso)
caixa("teto", (XD-XE+.4, YF-YT+.4, .2), ((XE+XD)/2, (YF+YT)/2, ZT+.1), branco)
caixa("p_dir", (.2, YF-YT+.4, ZT), (XD+.1, (YF+YT)/2, ZT/2), concreto)
caixa("p_tras", (XD-XE+.4, .2, ZT), ((XE+XD)/2, YT-.1, ZT/2), concreto)
caixa("p_fundo", (XD-XE+.4, .2, ZT), ((XE+XD)/2, YF+.16, ZT/2), preto)
n = 30; lw = (XD-XE)/n
for k in range(n): caixa(f"ripa{k}", (lw-.022, .05, ZT), (XE+lw*(k+.5), YF+.03, ZT/2), walpar, .004, 2)
for k in range(6): caixa(f"mont{k}", (.07, .05, ZT), (XE, YT+.1+k*(YF-YT-.2)/5, ZT/2), preto, .004, 2)
caixa("mont_b", (.07, YF-YT, .08), (XE, (YF+YT)/2, .04), preto)
caixa("mont_c", (.07, YF-YT, .12), (XE, (YF+YT)/2, ZT-.06), preto)
luzteto = emissor("luzteto", (1, .83, .62), 3.)
for x in (-1.15, 1.25): caixa(f"rasgo{x}", (.045, 5.2, .02), (x, .2, ZT-.005), luzteto)

TZ = .75
placa("mesa", 1.5, 3.45, .045, .09, walnut).location = (0, 0, TZ-.0225)
for y in (-1.05, 1.15): caixa(f"pe{y}", (.9, .07, TZ-.05), (0, y, (TZ-.05)/2), preto, .006)
caixa("trav", (.06, 2.2, .06), (0, .05, .55), preto)

if PL in ("A", "D", "E", "F1", "F2", "H"):   # cadeiras e planta
    base = importar("mid_century_lounge_chair"); ms = [o for o in base if o.type == "MESH"]
    for lado in (-1, 1):
        for y in (-.15, .95):
            e = vazio("cad", (lado*1.16, y, 0)); e.rotation_euler = (0, 0, -lado*math.pi/2+random.uniform(-.2, .2)); e.scale = (.92,)*3
            for o in ms:
                c = o.copy(); S.collection.objects.link(c); c.parent = e; c.matrix_parent_inverse = Matrix(); c.matrix_basis = o.matrix_world.copy()
    for o in base: o.hide_render = True
    pl = importar("potted_plant_02")
    e = vazio("planta", (-1.55, 2.75, .42)); e.scale = (1.7,)*3
    for o in [o for o in pl if o.parent is None]: o.parent = e
    caixa("banco", (.5, .5, .42), (-1.55, 2.75, .21), preto, .01)

# ================================================================= notebooks
tecla = mat("tecla", (.018, .018, .02), .5); apagada = mat("apagada", (.003, .003, .004), .12); padm = mat("pad", (.5, .51, .54), .38, 1.)
LW, LH, LE, SW, SH = .345, .238, .0105, .318, .199
NOTES = [((-.475, -.93), math.radians(-19)), ((0, -.74), 0.), ((.475, -.93), math.radians(19))]
ABERTA = -math.radians(17)
tampas, telasN = [], []
for k, ((x, y), rz) in enumerate(NOTES):
    r = vazio(f"note{k}", (x, y, TZ)); r.rotation_euler = (0, 0, rz)
    pai(placa(f"base{k}", LW, LH, LE, .012, aluminio), r).location = (0, 0, LE/2+.0015)
    pai(caixa(f"cav{k}", (.285, .105, .0006), (0, .035, LE+.0016), preto), r)
    lg = .28/14
    for li in range(6):
        for c in range(14):
            if li == 5 and 3 < c < 9: continue
            pai(caixa("t", (lg-.0028, .0143, .0016), (-.14+lg*(c+.5), .079-li*.0172, LE+.0024), tecla, .0007, 2), r)
    pai(caixa("esp", (lg*5-.003, .0143, .0016), (-.14+lg*6.5, .079-5*.0172, LE+.0024), tecla, .0007, 2), r)
    pai(placa("pad", .115, .068, .0004, .004, padm), r).location = (0, -.066, LE+.0016)
    d = pai(vazio(f"dob{k}", (0, LH/2-.004, LE+.004)), r)   # dobradiça: a tampa sobe em +Z local
    tp = pai(placa(f"tampa{k}", LW, LH, .0055, .012, aluminio), d); tp.rotation_euler = (math.pi/2, 0, 0); tp.location = (0, .004, LH/2)
    mo = pai(placa(f"mold{k}", LW-.004, LH-.004, .0008, .011, preto), d); mo.rotation_euler = (math.pi/2, 0, 0); mo.location = (0, .0009, LH/2)
    q = pai(quad(f"tela{k}", SW, SH, apagada if PL in ("D", "E", "F1", "H") else tela(f"mt{k}", TEX+f"planilha{k}.png", 1.35)), d)
    q.location = (0, .0002, LH/2+.004)
    d.rotation_euler = (math.radians(90.6) if PL in ("G", "H") else ABERTA, 0, 0); tampas.append(d); telasN.append(q)

# ================================================================= folha, caneta e café
papel = mat("papel", (.9, .89, .86), .85); nt = papel.node_tree
i = no(nt, "ShaderNodeTexImage"); i.image = bpy.data.images.load(TEX+"folha.png"); nt.links.new(i.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
FX, FY, FR = -.02, -1.33, math.radians(4)
folha = objeto("folha", [(-.105, -.1485, 0), (.105, -.1485, 0), (.105, .1485, 0), (-.105, .1485, 0)], [(0, 1, 2, 3)], papel, [(0, 0), (1, 0), (1, 1), (0, 1)])
folha.location = (FX, FY, TZ+.0016); folha.rotation_euler = (0, 0, FR)
pap2 = mat("pap2", (.86, .85, .82), .9)
for k in range(3):
    caixa("pilha", (.21, .297, .0005), (FX+.002*k, FY-.001*k, TZ+.0003+.0004*k), pap2, rot=(0, 0, FR+.01*k-.012))

def folha_p(u, v, z=0.):
    """Ponto da mesa a partir do pixel (u,v) da folha A4 de 1240x1754."""
    x, y = (u-620)/1240*.21, (877-v)/1754*.297
    return V((FX+x*math.cos(FR)-y*math.sin(FR), FY+x*math.sin(FR)+y*math.cos(FR), TZ+.0017+z))

caneta = vazio("caneta")   # +Z local vai da ponta para cima
azulc = mat("laca", (.004, .016, .075), .16, 0, 1.); ouro = mat("ouro", (.95, .66, .16), .2, 1.)
for perf, m in (([(0, 0), (.0006, .001), (.0011, .006), (.0026, .018)], ouro),
                ([(.0027, .018), (.0046, .028), (.0055, .06), (.0056, .083)], azulc),
                ([(.0057, .083), (.006, .0835), (.006, .087), (.0057, .0875)], ouro),
                ([(.0056, .0875), (.0054, .125), (.0045, .138), (0, .1395)], azulc)):
    pai(torno("cn", perf, m, 48), caneta)
pai(caixa("clipe", (.0022, .0012, .04), (0, .0068, .114), ouro, .0005), caneta)
cer = mat("ceramica", (.82, .82, .8), .22, 0, .6); cafe = mat("cafe", (.022, .009, .004), .08)
xic = vazio("xicara", (.235, -1.32, TZ))
pai(torno("x1", [(0, .004), (.026, .004), (.031, .012), (.037, .045), (.039, .072), (.0368, .072), (.0348, .045), (.029, .014), (0, .011)], cer), xic)
pai(torno("x2", [(0, .058), (.0355, .058)], cafe), xic)
pai(torno("x3", [(0, .0015), (.045, .0015), (.068, .009), (.068, .0105), (.045, .004), (0, .004)], cer), xic)
bpy.ops.mesh.primitive_torus_add(major_radius=.0165, minor_radius=.0035, rotation=(math.pi/2, 0, 0)); asa = bpy.context.object
asa.data.materials.append(cer); pai(asa, xic); asa.location = (.049, 0, .042)
for p in asa.data.polygons: p.use_smooth = True

# ================================================================= painel da parede
DW, DH, DZ, DY = 1.7, 2.0, 1.78, YF-.06
caixa("moldura", (DW+.03, .05, DH+.03), (0, DY+.027, DZ), preto, .006)
def px(x, y): return (x-680)/1360*DW, DZ+(800-y)/1600*DH
FORCA = 1.6
if PL in ("E", "F1", "H"): mp_ = tela("painel", TEX+f"painel/{F0:05d}.png", FORCA, True)
elif PL in ("F2", "G"): mp_ = tela("painel", TEX+"painel/00720.png", FORCA)
else: mp_ = apagada
quad("painel", DW, DH, mp_).location = (0, DY, DZ)

UN = [(312400, 300000), (268700, 260000), (241380, 235000), (168500, 240000), (271400, 265000)]
ESCB = 370/312400/1600*DH
if PL in ("E", "F1", "F2", "G", "H"):
    AZ, AZe, VM, VMe = (0, .028, .2, 1), (0, .045, .36, 1), (.55, .012, .012, 1), (.9, .02, .015, 1)
    cmix = lambda a, b, q: tuple(mix(x, y, q) for x, y in zip(a, b))
    for k, (v, m) in enumerate(UN):
        bm = mat(f"barra{k}", AZ[:3], .62); bb = bm.node_tree.nodes["Principled BSDF"].inputs
        h = v*ESCB; x, z = px(230+k*225, 1270); prof = .15
        o = caixa(f"b{k}", (.145, prof, h), (0, 0, 0), bm, .006)
        for vv in o.data.vertices: vv.co.z += h/2; vv.co.y -= prof/2
        o.location = (x, DY-.001, z); s = 15.35+k*.14
        some = lambda t: 1-ez(t, 31.45, 31.8) if PL == "H" else 1.
        def fb(t, s=s):
            g = max(.001, (sai(t, s, s+.75) if PL == "E" else 1.)*some(t)); return (1, g, g)
        animar(o, fb, ("scale",))
        verm = lambda t: ez(t, 19.3, 19.7) if PL == "E" and k == 3 else 0.
        apaga = lambda t: ez(t, 18.4, 18.9) if PL == "E" and k != 3 else 0.
        chave(bb["Base Color"], "default_value", lambda t: cmix(AZ, VM, verm(t)))
        chave(bb["Emission Color"], "default_value", lambda t: cmix(AZe, VMe, verm(t)))
        chave(bb["Emission Strength"], "default_value", lambda t: mix(.34, .06, apaga(t)))
        mz = z+m*ESCB; om = mat("metaouro", (.98, .62, .05), .24, .9); oi = om.node_tree.nodes["Principled BSDF"].inputs
        oi["Emission Color"].default_value = (1, .55, .02, 1); oi["Emission Strength"].default_value = .5
        g = caixa(f"meta{k}", (.2, .172, .011), (x, DY-.086, mz), om, .003)
        def fm(t, x=x, k=k, mz=mz):
            e = sai(t, 17.0+k*.09, 17.55+k*.09) if PL == "E" else 1.
            return (x+(1-e)*1.4, DY-.086-(1-e)*.25, mz), (max(.001, min(e*3, 1)*some(t)),)*3
        animar(g, fm, ("location", "scale"))

# ================================================================= D: células saem das planilhas e montam o painel
if PL == "D":
    NX, NY, mats = 10, 12, []
    for k in range(3):
        m = bpy.data.materials.new(f"cel{k}"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        def im(arq, uv):
            u = no(nt, "ShaderNodeUVMap", uv_map=uv); i = no(nt, "ShaderNodeTexImage"); i.image = bpy.data.images.load(arq, check_existing=True)
            i.extension = "EXTEND"; nt.links.new(u.outputs[0], i.inputs[0]); return i
        a, b = im(TEX+f"planilha{k}.png", "sai"), im(TEX+"painel/00444.png", "chega")
        at = no(nt, "ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="vira")
        fo = no(nt, "ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="forca")
        gm = no(nt, "ShaderNodeGamma"); gm.inputs[1].default_value = GAMA; mx = no(nt, "ShaderNodeMix", data_type="RGBA"); nt.links.new(at.outputs["Fac"], mx.inputs[0])
        nt.links.new(a.outputs[0], mx.inputs[6]); nt.links.new(b.outputs[0], mx.inputs[7])
        e = no(nt, "ShaderNodeEmission"); nt.links.new(mx.outputs[2], gm.inputs[0]); nt.links.new(gm.outputs[0], e.inputs[0]); nt.links.new(fo.outputs["Fac"], e.inputs[1])
        nt.links.new(e.outputs[0], no(nt, "ShaderNodeOutputMaterial").inputs[0]); mats.append(m)
    bpy.context.view_layer.update()
    des = sorted([(c, l) for c in range(NX) for l in range(NY)], key=lambda d: d[0]+random.uniform(-1.2, 1.2))
    faixas = [sorted(des[k*40:(k+1)*40], key=lambda d: -d[1]+random.uniform(-1.6, 1.6)) for k in range(3)]  # monta de baixo para cima
    ori = [sorted([(c, l) for c in range(8) for l in range(5)], key=lambda d: d[1]+random.uniform(-1.5, 1.5)) for _ in range(3)]
    w, h = DW/NX, DH/NY
    for k in range(3):
        M = telasN[k].matrix_world.copy(); R0 = M.to_quaternion(); nrm = M.to_3x3() @ V((0, -1, 0))
        for j in range(40):
            (c, l), (dc, dl) = ori[k][j], faixas[k][j]
            me = bpy.data.meshes.new("cel"); me.from_pydata([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [], [(0, 1, 2, 3)])
            for nome, (u0, v0, du, dv) in (("sai", (c/8, 1-(l+1)/5, 1/8, 1/5)), ("chega", (dc/NX, 1-(dl+1)/NY, 1/NX, 1/NY))):
                uv = me.uv_layers.new(name=nome)
                for q_, cc in enumerate(((u0, v0), (u0+du, v0), (u0+du, v0+dv), (u0, v0+dv))): uv.data[q_].uv = cc
            me.materials.append(mats[k]); o = bpy.data.objects.new("cel", me); S.collection.objects.link(o)
            P0 = M @ V((-SW/2+SW*(c+.5)/8, -.0006, SH/2-SH*(l+.5)/5)); P3 = V((-DW/2+w*(dc+.5), DY-.003, DZ+DH/2-h*(dl+.5)))
            s0 = V((SW/8/w, 1, SH/5/h)); ini = 8.85+j/39*3.15+random.uniform(0, .12); dur = 1.75+random.uniform(-.1, .15)
            P1 = P0+nrm*.28+V((random.uniform(-.12, .12), 0, .55+random.uniform(0, .35)))
            P2 = P3+V((random.uniform(-.35, .35), -1.25, random.uniform(-.1, .4)))
            eixo = V((random.uniform(-1, 1), random.uniform(-.2, .2), random.uniform(-1, 1))).normalized(); giro = random.uniform(.5, 1.1)*random.choice((-1, 1))
            def fc(t, P0=P0, P1=P1, P2=P2, P3=P3, R0=R0, s0=s0, ini=ini, dur=dur, eixo=eixo, giro=giro):
                x = cl((t-ini)/dur); u = x*x*(3-2*x)*.6+(1-(1-x)**2.4)*.4; i_ = 1-u
                p = P0*i_**3+P1*3*i_*i_*u+P2*3*i_*u*u+P3*u**3
                r = R0.slerp(Quaternion(), ez(u, .1, .9)) @ Quaternion(eixo, giro*math.sin(math.pi*u)**1.2 if 0 < u < 1 else 0.)
                sc = s0.lerp(V((1, 1, 1)), ez(u, .08, .95))
                pulso = .9*math.exp(-((t-ini-dur)/.09)**2); fim = .9*math.exp(-(t-14.42)/.22) if t > 14.42 else 0.
                return p, r, sc, ez(u, .78, .97), mix(1.35, FORCA, u)+pulso+fim
            o.rotation_mode = "QUATERNION"; o["vira"] = 0.; o["forca"] = 1.
            animar(o, fc, ("location", "rotation_quaternion", "scale", '["vira"]', '["forca"]'))

# ================================================================= F2: tampas fecham uma a uma
if PL == "F2":
    for k, (a, b) in enumerate(((25.62, 26.2), (26.15, 26.75), (26.75, 27.35))):
        animar(tampas[k], lambda t: (mix(ABERTA, math.radians(90.6), cl((t-a)/(b-a))**2.2), 0, 0), ("rotation_euler",))

# ================================================================= G: assinatura
if PL == "G":
    pts, N = [], 420
    for k in range(N+1):
        s = k/N; u = 190+s*640+46*math.sin(s*31)*(1-.55*s); v = 1412-(88*(1-s*.72))*math.sin(s*27+.6)*(.55+.45*math.sin(s*9+1))-20*s
        if s > .9: u += (s-.9)*1700; v -= (s-.9)*160
        pts.append((u, v))
    cu = bpy.data.curves.new("tinta", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(N)
    for p_, (u, v) in zip(sp.points, pts): p_.co = (*folha_p(u, v, .00005), 1)
    cu.bevel_depth = .00042; cu.bevel_resolution = 2; ti = bpy.data.objects.new("tinta", cu); S.collection.objects.link(ti)
    ti.data.materials.append(mat("tinta", (.002, .012, .11), .35))
    S0, S1 = 28.45, 30.35
    prog = lambda t: cl((t-S0)/(S1-S0))**.92
    chave(cu, "bevel_factor_end", lambda t: max(.0005, prog(t)))
    def fp(t):
        s = prog(t); q = s*N; a = int(min(q, N-1)); u = mix(pts[a][0], pts[a+1][0], q-a); v = mix(pts[a][1], pts[a+1][1], q-a)
        p = folha_p(u, v, .0002+.05*(1-ez(t, 27.95, S0))+.075*ez(t, S1, S1+.55)); p.x += .05*ez(t, S1, S1+.6); p.y -= .01*ez(t, S1, S1+.6)
        return p, (math.radians(-30+3*math.sin(t*9)), math.radians(33+3*math.sin(t*7.3)), math.radians(-12))
    animar(caneta, fp, ("location", "rotation_euler"))
else:
    caneta.location = folha_p(1330, 1120); caneta.location.z = TZ+.0062; caneta.rotation_euler = (math.radians(-90.5), 0, math.radians(8))

if PL == "H":   # o painel clareia até virar o fundo do cartão final
    chave(mp_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", lambda t: mix(FORCA, 5., ez(t, 31.9, 32.6)))

# ================================================================= luz: o dia passa na sala
BG = mundo(("canary_wharf_4k.hdr", 1.2), ("modern_buildings_night_4k.hdr", 2.4))
jan = luz("janela", "AREA", (XE+.12, 0, 1.65), (0, -math.pi/2, 0), shape="RECTANGLE", size=2.9, size_y=6.2)
sol = luz("sol", "SUN", (0, 0, 5), (0, 0, 0), angle=math.radians(.9))
mesaL = luz("mesaL", "AREA", (0, -.1, 2.9), (0, 0, 0), shape="RECTANGLE", size=.5, size_y=3.2, color=(1, .84, .66))
fundoL = luz("fundoL", "AREA", (0, YF-.35, 3.1), (math.radians(20), 0, 0), shape="RECTANGLE", size=4, size_y=.15, color=(1, .8, .58))
preen = luz("preen", "AREA", (1.4, -3.2, 2.7), (math.radians(55), 0, math.radians(22)), shape="RECTANGLE", size=1.6, size_y=1.2, color=(.95, .95, 1))
# (céu dia, céu noite, janela W, cor, sol, cor, azimute, elevação, mesa W, fundo W, preenchimento W)
TARDE = (.55, 0, 70, (1, .86, .7), 5.5, (1, .62, .32), 62, 24, 10, 14, 14)
NOITE = (0, .9, 34, (.35, .5, 1), 0, (1, .4, .15), 100, 2, 11, 30, 16)
ESCURA = (0, .9, 30, (.35, .5, 1), 0, (1, .4, .15), 100, 2, 6, 22, 11)
MANHA = (.8, 0, 95, (1, .95, .88), 5.5, (1, .84, .64), 48, 30, 8, 10, 16)
def estado(a, b, k): return [tuple(mix(p, q, k) for p, q in zip(x, y)) if isinstance(x, tuple) else mix(x, y, k) for x, y in zip(a, b)]
def luz_t(t):
    if PL in ("A", "B"): return estado(TARDE, TARDE[:6]+(70, 20)+TARDE[8:], cl(t/5.2))
    if PL == "C":
        k = cl((t-5.2)/2.5); e = estado(TARDE, NOITE, ez(t, 6.9, 8.1))
        e[4:8] = [7*(1-ez(t, 7.0, 7.75)), (1, mix(.75, .3, k), mix(.5, .08, k)), mix(38, 118, k), mix(34, 5, k**1.3)]; return e
    if PL == "D": return ESCURA
    if PL == "E": return estado(ESCURA, NOITE, .5)
    if PL == "F1": return estado(NOITE, MANHA, .55*ez(t, 21.4, 25.2))
    if PL == "F2": return estado(NOITE, MANHA, mix(.55, .95, cl((t-25.2)/2.8)))
    return estado(MANHA, MANHA[:6]+(54, 33)+MANHA[8:], cl((t-28)/5))
for q, o_ in ((2, jan), (4, sol), (8, mesaL), (9, fundoL), (10, preen)): chave(o_.data, "energy", lambda t: luz_t(t)[q])
for q, o_ in ((3, jan), (5, sol)): chave(o_.data, "color", lambda t: luz_t(t)[q])
for q in (0, 1): chave(BG[q].inputs[1], "default_value", lambda t: luz_t(t)[q])
chave(luzteto.node_tree.nodes["Emission"].inputs[1], "default_value", lambda t: 1.2+luz_t(t)[8]*.12)
def rot_sol(t):
    az, el = (math.radians(x) for x in luz_t(t)[6:8])
    return V((math.cos(el)*math.sin(az), -math.cos(el)*math.cos(az), -math.sin(el))).to_track_quat("-Z", "Y").to_euler()
chave(sol, "rotation_euler", rot_sol)

# ================================================================= câmera
cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); S.collection.objects.link(co); S.camera = co
cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.clip_start = .01; cam.dof.use_dof = True
def camera(t):
    """Posição, alvo, lente (mm) e abertura; o foco fica no alvo."""
    if PL == "A":
        k = sua(t, -.3, 3.0); return V((.42, -3.25, 1.72)).lerp(V((.16, -2.55, 1.5)), k), V((0, .5, 1.22)).lerp(V((0, 0, 1.06)), k), 27, 5.6
    if PL == "B":
        k = sua(t, 2.5, 5.4); return V((mix(-.50, .50, k), -1.50, 1.04)), V((mix(-.50, .50, k), -.86+.08*math.sin(k*math.pi), .87)), 37, 5.
    if PL == "C":
        k = sua(t, 5.0, 8.7); return V((-.24, -1.78, 1.20)).lerp(V((.10, -1.72, 1.10)), k), folha_p(640, 800).lerp(folha_p(760, 1180), k), 42, 2.8
    if PL == "D":
        k = ez(t, 9.2, 13.2); g = cl((t-8.4)/6.6)
        return V((-.18, -2.12, 1.20)).lerp(V((0, -1.45, 1.52)), k)+V((.16*g, .30*g, 0)), V((0, -.55, .93)).lerp(V((0, DY, 1.60)), k), mix(30, 33, k), 5.6
    if PL == "E":
        k = sua(t, 14.9, 19.6); z = ez(t, 19.0, 20.5); x3 = px(905, 1000)[0]; g = cl((t-20)/1.5)
        return (V((-1.05, .20, 2.10)).lerp(V((.55, .10, 2.10)), k).lerp(V((1.02, .42+.18*g, 1.98)), z),
                V((0, DY, 1.93)).lerp(V((.07, DY, 1.95)), z), 35, 7.)
    if PL == "F1":
        k = ez(t, 22.95, 23.75); g = cl((t-21.4)/3.9); xa, za = px(360, 1330); xb = px(1000, 1330)[0]
        return V((mix(xa-.30, xb+.30, k), mix(1.50, 1.66, g), 1.52)), V((mix(xa, xb, k), DY, za+.02)), 35, 5.6
    if PL == "F2":
        k = sua(t, 25.0, 28.2); return V((-.55, -2.95, 1.78)).lerp(V((.35, -2.75, 1.66)), k), V((0, -.84, .92)), 35, 5.6
    if PL == "G":
        k = sua(t, 27.8, 31.5); return V((.20, -1.80, .97)).lerp(V((-.10, -1.76, 1.05)), k), folha_p(mix(480, 600, k), 1330), 45, 3.2
    k = ez(t, 31.2, 33.0); return V((.30, -1.5, 1.60)).lerp(V((0, 1.75, DZ)), k), V((0, DY, 1.62)).lerp(V((0, DY, DZ)), k), 35, 7.
co.rotation_mode = "QUATERNION"; ant = None
for f in range(F0-1, F1+2):
    p, a, l, ab = camera(f/FPS); q = (a-p).to_track_quat("-Z", "Y")
    if ant and ant.dot(q) < 0: q.negate()
    ant = q; co.location = p; co.rotation_quaternion = q; cam.lens = l; cam.dof.focus_distance = (a-p).length; cam.dof.aperture_fstop = ab
    for d in ("location", "rotation_quaternion"): co.keyframe_insert(d, frame=f)
    cam.keyframe_insert("lens", frame=f); cam.dof.keyframe_insert("focus_distance", frame=f)

configurar(arg("--q", 128), arg("--esc", 100))
render(f"D:/cache/t7-blender/{'stills' if QUADROS else 'quadros'}/{PL}/", [int(x) for x in QUADROS.split(",")] if QUADROS else range(F0, F1), not QUADROS)
