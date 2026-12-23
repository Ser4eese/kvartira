"""Общее для комнат: материалы, детали, стены, рендер. Метры, план как в model.js: x вправо, y вниз от окон.
blender -b --factory-startup -P <комната>.py -- [day|evening] [имя камеры|both|none] [сэмплы] [ширина]"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, VIEW, SAMPLES, WIDTH = (arg + ["day", "both", "64", "960"][len(arg):])[:4]
EVENING = MODE == "evening"
H = 2.65  # натяжной потолок
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# --- материалы ---------------------------------------------------------------
def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c] + [1]


def mat(name, color="#ffffff", rough=.6, tex=None, size=1.0, tint=0.0, bump=.3, rot=0, metal=0, noise=0, sat=1, val=1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if tex or noise:
        co, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
        L.new(co.outputs["Object"], mp.inputs[0])
        mp.inputs["Scale"].default_value = [1 / size] * 3
        mp.inputs["Rotation"].default_value = [math.radians(a) for a in (rot if isinstance(rot, tuple) else (0, 0, rot))]
    if tex:
        def img(f, data):
            t = N.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(A, tex, f + ".jpg"), check_existing=True)
            t.projection, t.projection_blend = "BOX", .1
            if data:
                t.image.colorspace_settings.name = "Non-Color"
            L.new(mp.outputs[0], t.inputs[0])
            return t
        d = img("Diffuse", False)
        hs = N.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = sat, val
        L.new(d.outputs[0], hs.inputs["Color"])
        mx = N.new("ShaderNodeMixRGB")
        mx.inputs[0].default_value = tint
        mx.inputs[2].default_value = lin(color)
        L.new(hs.outputs[0], mx.inputs[1])
        L.new(mx.outputs[0], b.inputs["Base Color"])
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, .002
        L.new(d.outputs[0], bp.inputs["Height"])
        L.new(bp.outputs[0], b.inputs["Normal"])
    elif noise:  # лёгкая неровность штукатурки
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 2.2, 6
        L.new(mp.outputs[0], n.inputs["Vector"])
        mx = N.new("ShaderNodeMixRGB")
        c = lin(color)
        mx.inputs[1].default_value = [v * (1 - noise) for v in c[:3]] + [1]
        mx.inputs[2].default_value = [min(1, v * (1 + noise)) for v in c[:3]] + [1]
        L.new(n.outputs[0], mx.inputs[0])
        L.new(mx.outputs[0], b.inputs["Base Color"])
    return m


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Emission Color"].default_value = lin(color)
    b.inputs["Emission Strength"].default_value = strength
    return m


def sheer(name, color, clear):
    """Ткань, пропускающая свет: рассеивание + просвет + немного прозрачности."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    o, a, t, d, tr = (N.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTranslucent",
                                         "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTransparent"))
    a2 = N.new("ShaderNodeMixShader")
    t.inputs[0].default_value = d.inputs[0].default_value = lin(color)
    a.inputs[0].default_value, a2.inputs[0].default_value = .5, clear
    L.new(d.outputs[0], a.inputs[1]); L.new(t.outputs[0], a.inputs[2])
    L.new(a.outputs[0], a2.inputs[1]); L.new(tr.outputs[0], a2.inputs[2])
    L.new(a2.outputs[0], o.inputs[0])
    return m


WALL = mat("wall", "#E9E2D8", .9, noise=.03)
TVWALL = mat("tvwall", "#B9AFA1", .95, noise=.09)
CEIL = mat("ceil", "#F6F4F0", .9)
# оттенок дерева: WOOD=light | smoke | walnut → (цвет, доля подкраски, насыщенность, яркость) для мебели и пола
WOOD = {"light": (("#D8C8B0", .5, .45, 1.45), ("#D2C3AD", .45, .5, 1.1)),
        "smoke": (("#A89A88", .5, .3, .95), ("#C9BCA9", .5, .4, 1.0)),
        "walnut": (("#6B4E3B", .55, .6, .5), ("#CDBDA6", .45, .45, 1.05))}[os.environ.get("WOOD", "walnut")]
wood = lambda k: dict(color=WOOD[k][0], tint=WOOD[k][1], sat=WOOD[k][2], val=WOOD[k][3])
FLOOR = mat("floor", tex="laminate_floor_02", size=2.2, rough=.42, rot=90, bump=.15, **wood(1))
OAK = mat("oak", tex="oak_veneer_01", size=1.2, rough=.5, bump=.1, **wood(0))
OAKV = mat("oakv", tex="oak_veneer_01", size=1.2, rough=.5, bump=.1, rot=(90, 0, 0), **wood(0))
SOFA = mat("sofa", "#747C66", .95, tex="rough_linen", size=.22, tint=.8, bump=1)
for n in SOFA.node_tree.nodes:
    if n.type == "BSDF_PRINCIPLED":
        n.inputs["Specular IOR Level"].default_value = .1
        n.inputs["Sheen Weight"].default_value = .25
CLAYW = mat("claywall", "#C3A48C", .95, noise=.07)
OLIVE = mat("olive", "#73755F", .95, noise=.2)
CREAM = mat("cream", "#E6DDCD", .95, tex="rough_linen", size=.3, tint=.85, bump=.6)
TERRA = mat("terra", "#A8765A", .95, tex="rough_linen", size=.4, tint=.85, bump=.5)
RUG = mat("rug", "#CFC5B4", 1, tex="poly_wool_herringbone", size=.45, tint=.75, bump=.9)
LINEN = sheer("linen", "#D9CDBA", 0)
TULLE = sheer("tulle", "#FBF9F4", .35)
GRAPH = mat("graphite", "#4A4D50", .5)
LIGHTF = mat("lightfront", "#DED6CA", .55)
STONE = mat("stone", "#A79F94", .4, noise=.12)
BLACK = mat("black", "#1E1F21", .4)
STEEL = mat("steel", "#8A8D90", .3, metal=1)
GLASSK = mat("blackglass", "#0B0C0E", .08)
WHITE = mat("white", "#F1EFEA", .5)
CLAY = mat("clay", "#C9BBA8", .85, noise=.06)
PAPER = emit("paper", "#FFE2BD" if EVENING else "#FBF5EA", 3.2 if EVENING else .25)
WARM = emit("warm", "#FFD3A0", 14 if EVENING else 3)
SCREEN = mat("screen", "#0D0F12", .15)


# --- геометрия ---------------------------------------------------------------
def add(mesh, name, m, loc=(0, 0, 0), rz=0, smooth=False):
    o = bpy.data.objects.new(name, mesh)
    o.location = (loc[0], -loc[1], loc[2])
    o.rotation_euler[2] = math.radians(rz)
    if m:
        mesh.materials.append(m)
    if smooth:
        mesh.shade_smooth()
    scene.collection.objects.link(o)
    return o


def box(x, y, z, w, d, h, m, r=.002, rz=0, seg=2):
    """Центр по x,y; z — низ. r — радиус скругления рёбер."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    if r:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, w * .45, d * .45, h * .45), segments=seg, affect="EDGES", profile=.5)
    me = bpy.data.meshes.new("b")
    bm.to_mesh(me); bm.free()
    return add(me, "box", m, (x, y, z + h / 2), rz, smooth=r > .008)


def span(x0, y0, x1, y1, z0, z1, m, r=0):
    return box((x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0, m, r)


def cyl(x, y, z, rad, h, m, seg=48, rad2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad if rad2 is None else rad2, depth=h)
    me = bpy.data.meshes.new("c")
    bm.to_mesh(me); bm.free()
    o = add(me, "cyl", m, (x, y, z + h / 2))
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o


def pad(x, y, z, w, d, h, m, tilt=(0, 0, 0), crown=.25, edge=5):
    """Мягкая подушка: толщина спадает к краям."""
    n = 28
    bm = bmesh.new()
    grid = {}
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 2 * i / n - 1, 2 * j / n - 1
                u, v = math.sin(u * math.pi / 2), math.sin(v * math.pi / 2)
                t = max(0, (1 - abs(u) ** edge) * (1 - abs(v) ** edge)) ** .42
                t *= 1 - crown + crown * (1 - u * u) * (1 - v * v)
                if t < 1e-4 and s < 0:
                    grid[s, i, j] = grid[1, i, j]
                else:
                    grid[s, i, j] = bm.verts.new((u * w / 2, v * d / 2, s * t * h / 2))
        for i in range(n):
            for j in range(n):
                q = [grid[s, i, j], grid[s, i + 1, j], grid[s, i + 1, j + 1], grid[s, i, j + 1]]
                if len(set(q)) == 4:
                    try:
                        bm.faces.new(q if s > 0 else q[::-1])
                    except ValueError:
                        pass
    me = bpy.data.meshes.new("pad")
    bm.to_mesh(me); bm.free()
    o = add(me, "pad", m, (x, y, z + h / 2), smooth=True)
    o.rotation_euler = [math.radians(a) for a in tilt]
    return o


def curtain(x0, x1, y, z0, z1, m, folds, depth, fullness=0):
    bm = bmesh.new()
    n = folds * 14
    ph = [random.uniform(-.5, .5) for _ in range(folds + 2)]
    rows = []
    for k in range(9):
        f = k / 8
        row = []
        for i in range(n + 1):
            u = i / n
            a = u * folds * 2 * math.pi + ph[int(u * folds)] * .25 * f
            dy = math.sin(a) * depth * (.75 + .35 * f) + math.sin(a * .37 + 1) * depth * .3 * f
            row.append(bm.verts.new((x0 + (x1 - x0) * u, -(y + dy), z1 + (z0 - z1) * f)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    me = bpy.data.meshes.new("curtain")
    bm.to_mesh(me); bm.free()
    return add(me, "curtain", m, smooth=True)


def light(kind, x, y, z, energy, color=(1, .78, .55), size=.05, size_y=None, rot=(0, 0, 0), spot=60):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = energy, color
    if kind == "AREA":
        l.shape, l.size, l.size_y = "RECTANGLE", size, size_y or size
    else:
        l.shadow_soft_size = size
    if kind == "SPOT":
        l.spot_size, l.spot_blend = math.radians(spot), .7
    o = bpy.data.objects.new("l", l)
    o.location = (x, -y, z)
    o.rotation_euler = [math.radians(a) for a in rot]
    o.visible_camera = False
    scene.collection.objects.link(o)
    return o


def model(name, x, y, z, height, rz=0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, name, name + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
    k = height / (hi[2] - lo[2])
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    for o in new:
        if o.parent is None:
            o.parent = e
            o.location = o.location - Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    e.scale, e.location, e.rotation_euler[2] = [k] * 3, (x, -y, z), math.radians(rz)
    return new


SPINES = [mat(f"spine{i}", c, .6) for i, c in enumerate(
    ("#F0ECE4", "#F0ECE4", "#E3DACB", "#1F2125", "#A84B3C", "#C98A4B", "#3F5566", "#6E7560", "#D8B35A", "#8C8F92"))]
CORAL, BLUE = mat("coral", "#D9604C", .4), mat("blue", "#3E8FB0", .4)


def books(x0, x1, y, z, depth, hmin=.176, hmax=.182, t=(.013, .019), along="x", fill=.93):
    """Ряд томиков: сериями одного цвета, как стоит книги."""
    p, end = x0, x0 + (x1 - x0) * fill
    while p < end:
        m, h = random.choice(SPINES), random.uniform(hmin, hmax)
        for _ in range(random.randint(3, 9)):
            w = random.uniform(*t)
            if p + w > end:
                return
            d = depth - random.uniform(0, .006)
            box(*((p + w / 2, y) if along == "x" else (y, p + w / 2)), z, *((w - .0008, d) if along == "x" else (d, w - .0008)), h, m, .0015)
            p += w


def handheld(x, y, z, w, left, right, rz=0, tilt=70):
    """Портативная приставка на подставке: экран и два грипа."""
    e = bpy.data.objects.new("handheld", None)
    scene.collection.objects.link(e)
    parts = [box(0, 0, -.055, .012, w * .62, .11, BLACK, .003), box(-.0065, 0, -.045, .002, w * .54, .09, SCREEN, 0)]
    for sgn, m in ((1, left), (-1, right)):
        parts.append(box(0, sgn * w * .405, -.055, .016, w * .19, .11, m, .007, seg=4))
        k = cyl(-.011, sgn * w * .405, .012, .008, .006, BLACK, 20); k.rotation_euler[1] = math.pi / 2
        parts.append(k)
    for o in parts:
        o.parent = e
    e.location = (x, -y, z)
    e.rotation_euler = (0, math.radians(90 - tilt), math.radians(rz))


def gamepad(x, y, z, m, rz=0):
    box(x, y, z + .012, .06, .1, .028, m, .013, rz=rz, seg=5)
    a = math.radians(rz)
    for sgn in (1, -1):
        dx, dy = .02 * math.cos(a) - sgn * .055 * math.sin(a), .02 * math.sin(a) + sgn * .055 * math.cos(a)
        pad(x + dx, y - dy, z, .1, .045, .036, m, tilt=(0, 0, rz + sgn * 14), crown=.3, edge=4)
        cyl(x + dx * .5 - .004, y - dy * .5, z + .038, .008, .01, BLACK, 20)


def disc(y, z, r, m, x, half=False):
    bm = bmesh.new()
    n = 65 if half else 64
    bm.faces.new([bm.verts.new((0, r * math.cos(a), r * math.sin(a))) for a in [math.pi * (1 if half else 2) * i / 64 for i in range(n)]])
    me = bpy.data.meshes.new("d"); bm.to_mesh(me); bm.free()
    add(me, "disc", m, (x, y, z))


# --- коробка квартиры (из model.js) ------------------------------------------
WALLS = [
    ((-.1, -.1), (3.23, -.1), [(1.43, 1.952, 0, 2.4)]), ((3.23, -.1), (6.6, -.1), [(4.78, 1.952, .5, 2.4)]),
    ((2.07, 4.55), (3.23, 4.55), [(2.63, .8, 0, 2.1)]), ((3.23, -.1), (3.23, 4.55), []), ((2.07, 4.55), (2.07, 9.4), []),
    ((2.07, 9.4), (3.94, 9.4), [(3.28, .96, 0, 2.1)]), ((3.94, 9.4), (6.6, 9.4), []), ((6.6, -.1), (6.6, 9.4), []), ((3.94, 6.51), (6.6, 6.51), []),
    ((3.94, 6.51), (3.94, 9.4), [(7.36, .9, 0, 2.1)]),
]
for a, b, ops in WALLS:
    hz = a[1] == b[1]
    s0, s1, c = (a[0], b[0], a[1]) if hz else (a[1], b[1], a[0])

    def piece(p0, p1, z0, z1, m=WALL, t=.1):
        if p1 - p0 > .001 and z1 - z0 > .001:
            span(*((p0, c - t, p1, c + t) if hz else (c - t, p0, c + t, p1)), z0, z1, m)
    cur = s0 - .1
    for oc, ow, lo, hi in ops:
        piece(cur, oc - ow / 2, 0, 2.7)
        piece(oc - ow / 2, oc + ow / 2, 0, lo)
        piece(oc - ow / 2, oc + ow / 2, hi, 2.7)
        if c != -.1:  # скрытые двери в цвет стены
            piece(oc - ow / 2 + .004, oc + ow / 2 - .004, .005, hi - .004, WALL, .098)
        cur = oc + ow / 2
    piece(cur, s1 + .1, 0, 2.7)
span(-.2, -.2, 6.7, 4.65, -.05, 0, FLOOR); span(1.97, 4.65, 6.7, 9.5, -.05, 0, FLOOR)
span(-.2, -.2, 6.7, 9.5, H, H + .05, CEIL)

world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
N, L = world.node_tree.nodes, world.node_tree.links
bg = next(n for n in N if n.type == "BACKGROUND")
if EVENING:
    bg.inputs[0].default_value = (.05, .09, .2, 1); bg.inputs[1].default_value = .9
else:
    env = N.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(A, "kloofendal_48d_partly_cloudy_puresky", "kloofendal_48d_partly_cloudy_puresky.hdr"))
    L.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.2


def shift(objs, dx, keep):
    """Сдвигает по x объекты, для центра которых (x, y плана) keep истинно."""
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent:
            continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type == "MESH" else [o.matrix_world.translation]
        if keep(sum(p.x for p in pts) / len(pts), -sum(p.y for p in pts) / len(pts)):
            o.location.x += dx


SHELL = set(bpy.data.objects)


def finish(room, CAMS, center, expo=(.2, 1.25), alpha=False):
    """Камеры, файл для просмотра и рендер."""
    for name, (p, t, f) in CAMS.items():
        c = bpy.data.cameras.new(name); c.lens = f; c.clip_start = .05
        o = bpy.data.objects.new(name, c)
        o.location = (p[0], -p[1], p[2])
        d = Vector((t[0], -t[1], t[2])) - o.location
        o.rotation_euler = (math.pi / 2, 0, math.atan2(-d.x, d.y))  # строго горизонтально: вертикали прямые
        if p[:2] == t[:2]:  # план сверху
            c.type, c.ortho_scale, o.rotation_euler = "ORTHO", f, (0, 0, math.pi / 2)
            scene.collection.objects.link(o)
            continue
        c.shift_y = (t[2] - p[2]) / d.length * f / 36
        scene.collection.objects.link(o)

    # --- рендер -------------------------------------------------------------------------
    r = scene.render
    r.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "METAL"; pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "METAL"
    cy = scene.cycles
    cy.device, cy.samples, cy.use_denoising, cy.denoiser = "GPU", int(SAMPLES), True, "OPENIMAGEDENOISE"
    cy.use_adaptive_sampling, cy.adaptive_threshold = True, .02
    cy.max_bounces, cy.diffuse_bounces, cy.transparent_max_bounces, cy.sample_clamp_indirect = 8, 5, 12, 6
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = int(WIDTH), int(int(WIDTH) * 9 / 16)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = expo[1] if EVENING else expo[0]
    r.film_transparent = alpha  # план сверху нужен без фона
    if alpha:
        r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    else:
        r.image_settings.file_format, r.image_settings.quality = "JPEG", 93
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    scene.camera = bpy.data.objects[next(iter(CAMS))]
    if VIEW == "none":  # файл для просмотра: без потолка, цвета сразу видны
        bpy.context.view_layer.update()
        top = bpy.data.collections.new("Потолок")
        scene.collection.children.link(top)
        for o in list(scene.collection.objects):
            slab = o.type == "MESH" and o.data.materials and o.data.materials[0] == CEIL
            if slab or (o.type == "MESH" and o.location.z > 2.45 and o.dimensions.z < .16):
                top.objects.link(o); scene.collection.objects.unlink(o)
        bpy.context.view_layer.layer_collection.children["Потолок"].hide_viewport = True
        for sc in bpy.data.screens:
            for ar in sc.areas:
                if ar.type == "VIEW_3D":
                    ar.spaces[0].shading.type = "MATERIAL"
                    ar.spaces[0].overlay.show_extras = False
                    rv = ar.spaces[0].region_3d
                    rv.view_location, rv.view_distance = (center[0], -center[1], .8), 11
                    rv.view_rotation = Vector((-.45, .62, -.9)).to_track_quat("-Z", "Y")
        print("TOP", len(top.objects), "SCREENS", len(bpy.data.screens))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out", f"{room}-view.blend" if VIEW == "none" else f"{room}-{MODE}.blend"))
    if VIEW == "none":
        sys.exit()
    for name in (CAMS if VIEW == "both" else [VIEW]):
        scene.camera = bpy.data.objects[name]
        r.filepath = os.path.join(HERE, "out", f"{room}-{name}-{MODE}.{'png' if alpha else 'jpg'}")
        bpy.ops.render.render(write_still=True)
