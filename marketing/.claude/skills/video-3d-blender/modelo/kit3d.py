"""Kit de cena para Blender 5 / Cycles / OptiX: materiais, geometria, animação por função do tempo e render na GPU."""
import bpy, math, os
from mathutils import Vector

BIB = "D:/cache/biblioteca-3d/polyhaven/"
FPS = 30
GAMA = 1.4   # devolve à interface o contraste que o AgX tira
S = bpy.context.scene


def cl(x, a=0., b=1.): return max(a, min(b, x))
def mix(a, b, k): return a+(b-a)*k
def ez(t, a, b):
    x = cl((t-a)/(b-a)); return 4*x**3 if x < .5 else 1-(-2*x+2)**3/2
def sai(t, a, b): return 1-(1-cl((t-a)/(b-a)))**3
def sua(t, a, b):
    """Movimento de câmera: quase linear, sem parar nas pontas."""
    x = cl((t-a)/(b-a)); return .45*x+.55*(x*x*(3-2*x))


# ---------------------------------------------------------------- materiais
def no(nt, tipo, **kw):
    n = nt.nodes.new(tipo)
    for k, v in kw.items(): setattr(n, k, v)
    return n

def mat(nome, cor=(.8, .8, .8), rug=.5, metal=0., coat=0.):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    return m

def pbr(nome, pasta, esc=1., rot=(0, 0, 0), rmul=1., brilho=1., coat=0., sat=1., bump=.15):
    m = mat(nome, coat=coat); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = no(nt, "ShaderNodeTexCoord"); mp = no(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (esc,)*3; mp.inputs["Rotation"].default_value = rot
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    def img(a, cs):
        i = no(nt, "ShaderNodeTexImage", projection="BOX", projection_blend=.15)
        i.image = bpy.data.images.load(BIB+"texturas/"+pasta+"/"+a, check_existing=True)
        i.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs[0], i.inputs[0]); return i
    d = img("Diffuse.jpg", "sRGB"); r = img("Rough.jpg", "Non-Color")
    h = no(nt, "ShaderNodeHueSaturation"); h.inputs["Value"].default_value = brilho; h.inputs["Saturation"].default_value = sat
    nt.links.new(d.outputs[0], h.inputs["Color"]); nt.links.new(h.outputs[0], b.inputs["Base Color"])
    k = no(nt, "ShaderNodeMath", operation="MULTIPLY"); k.inputs[1].default_value = rmul
    nt.links.new(r.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs["Roughness"])
    bp = no(nt, "ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .002
    nt.links.new(r.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m

def emissor(nome, cor=(1, 1, 1), forca=1.):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = no(nt, "ShaderNodeEmission"); e.inputs[0].default_value = (*cor, 1); e.inputs[1].default_value = forca
    nt.links.new(e.outputs[0], no(nt, "ShaderNodeOutputMaterial").inputs[0]); return m

def tela(nome, arq, forca=1., seq=False):
    """Tela ligada: emissão da imagem sob vidro. seq=True usa a sequência numerada pelo quadro do vídeo."""
    m = mat(nome, (.004, .004, .006), .22); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    i = no(nt, "ShaderNodeTexImage"); i.image = bpy.data.images.load(arq); i.extension = "EXTEND"
    if seq:
        i.image.source = "SEQUENCE"; u = i.image_user; u.use_auto_refresh = True
        u.frame_start = 1; u.frame_duration = 2000; u.frame_offset = 0
    g = no(nt, "ShaderNodeGamma"); g.inputs[1].default_value = GAMA; nt.links.new(i.outputs[0], g.inputs[0])
    nt.links.new(g.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = forca
    return m


# ---------------------------------------------------------------- geometria
def objeto(nome, v, f, m, uv=None):
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f); me.update()
    if uv:
        l = me.uv_layers.new(name="UVMap")
        for k, c in enumerate(uv): l.data[k].uv = c
    o = bpy.data.objects.new(nome, me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    return o

def caixa(nome, dim, pos, m, bis=0., seg=3, rot=(0, 0, 0)):
    x, y, z = (d/2 for d in dim)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    o = objeto(nome, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    o.location = pos; o.rotation_euler = rot
    if bis:
        b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = seg; b.limit_method = "NONE"
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o

def placa(nome, w, h, esp, raio, m, seg=10):
    """Laje de cantos arredondados no plano XY, com aresta polida."""
    v = []
    for cx, cy, a0 in ((w/2-raio, h/2-raio, 0), (-w/2+raio, h/2-raio, 90), (-w/2+raio, -h/2+raio, 180), (w/2-raio, -h/2+raio, 270)):
        for k in range(seg+1):
            a = math.radians(a0+90*k/seg); v.append((cx+raio*math.cos(a), cy+raio*math.sin(a)))
    n = len(v); V = [(x, y, -esp/2) for x, y in v]+[(x, y, esp/2) for x, y in v]
    F = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]+[(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]
    o = objeto(nome, V, F, m)
    b = o.modifiers.new("b", "BEVEL"); b.width = esp*.28; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50)
    for p in o.data.polygons: p.use_smooth = True
    o.modifiers.new("n", "WEIGHTED_NORMAL"); return o

def quad(nome, w, h, m):
    """Plano em XZ virado para -Y (telas)."""
    return objeto(nome, [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])

def vazio(nome, pos=(0, 0, 0)):
    o = bpy.data.objects.new(nome, None); S.collection.objects.link(o); o.location = pos; return o

def pai(f, p): f.parent = p; return f

def torno(nome, perfil, m, seg=64):
    v, f = [], []
    for r, z in perfil:
        for k in range(seg): a = 2*math.pi*k/seg; v.append((r*math.cos(a), r*math.sin(a), z))
    for i in range(len(perfil)-1):
        for k in range(seg): f.append((i*seg+k, i*seg+(k+1) % seg, (i+1)*seg+(k+1) % seg, (i+1)*seg+k))
    o = objeto(nome, v, f, m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def importar(nome):
    antes = set(bpy.data.objects); p = BIB+nome
    g = [x for x in os.listdir(p) if x.endswith(".gltf")][0]
    bpy.ops.import_scene.gltf(filepath=p+"/"+g); bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in antes]

def luz(nome, tipo, pos, rot, **kw):
    d = bpy.data.lights.new(nome, tipo); o = bpy.data.objects.new(nome, d); S.collection.objects.link(o); o.location = pos; o.rotation_euler = rot
    for k, v in kw.items(): setattr(d, k, v)
    o.visible_camera = False; o.visible_glossy = False; return o

def mundo(dia, noite):
    """Dois HDRIs somados (dia/noite), vistos só pela câmera e pelos reflexos: a luz difusa vem da área da janela."""
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    tc = no(nt, "ShaderNodeTexCoord"); bg = []
    for arq, rz in (dia, noite):
        mp = no(nt, "ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rz); nt.links.new(tc.outputs["Generated"], mp.inputs[0])
        e = no(nt, "ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(BIB+"hdris/"+arq); nt.links.new(mp.outputs[0], e.inputs[0])
        b = no(nt, "ShaderNodeBackground"); nt.links.new(e.outputs[0], b.inputs[0]); bg.append(b)
    ad = no(nt, "ShaderNodeAddShader"); nt.links.new(bg[0].outputs[0], ad.inputs[0]); nt.links.new(bg[1].outputs[0], ad.inputs[1])
    lp = no(nt, "ShaderNodeLightPath"); ms = no(nt, "ShaderNodeMixShader"); esc = no(nt, "ShaderNodeBackground"); esc.inputs[0].default_value = (0, 0, 0, 1)
    mn = no(nt, "ShaderNodeMath", operation="MINIMUM"); mn.inputs[1].default_value = 1.; nt.links.new(lp.outputs["Diffuse Depth"], mn.inputs[0]); nt.links.new(mn.outputs[0], ms.inputs[0]); nt.links.new(ad.outputs[0], ms.inputs[1]); nt.links.new(esc.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], no(nt, "ShaderNodeOutputWorld").inputs[0]); w.cycles.sampling_method = "NONE"; return bg


# ---------------------------------------------------------------- render
def configurar(amostras, escala):
    S.render.engine = "CYCLES"; C = S.cycles
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    assert any(d.use for d in pr.devices), "sem GPU OptiX: nao renderizar na CPU"
    C.device = "GPU"; C.samples = amostras; C.use_adaptive_sampling = True; C.adaptive_threshold = .015
    C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.denoising_use_gpu = True
    C.denoising_input_passes = "RGB_ALBEDO_NORMAL"; C.denoising_prefilter = "ACCURATE"
    C.max_bounces = 7; C.diffuse_bounces = 4; C.glossy_bounces = 4; C.sample_clamp_indirect = 1.2
    C.caustics_reflective = C.caustics_refractive = False; C.blur_glossy = 1.
    R = S.render; R.resolution_x, R.resolution_y, R.resolution_percentage = 1080, 1920, escala; R.fps = FPS
    R.use_motion_blur = True; R.motion_blur_shutter = .45; R.use_persistent_data = True
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .35
    R.image_settings.file_format = "PNG"; R.image_settings.compression = 15

def render(saida, quadros, pular):
    os.makedirs(saida, exist_ok=True)
    for f in quadros:
        arq = f"{saida}{f:05d}.png"
        if pular and os.path.exists(arq) and os.path.getsize(arq) > 50000: continue
        S.frame_set(f); S.render.filepath = arq; bpy.ops.render.render(write_still=True)
