"""Спальня: тёмная, уютная, с кино на белой стене. Запуск — см. common.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

DARK = mat("dark", "#6C705E", .95, noise=.14)          # глубокая олива: изголовье, шкаф, дверь
PROJ = mat("proj", "#EFECE6", .95)                      # белая матовая стена под проектор
HEAD = mat("headboard", "#A8967F", .95, tex="rough_linen", size=.22, tint=.8, bump=.9)
BED = mat("bedding", "#E4DCCF", .95, tex="rough_linen", size=.35, tint=.85, bump=.7)
RUST = mat("rust", "#9C5B40", .95, tex="rough_linen", size=.25, tint=.8, bump=1)
DRAPE = mat("drape", "#8C7B69", .95, tex="rough_linen", size=.3, tint=.85, bump=.6)

# --- недостающие стены и покраска ---------------------------------------------------
span(-.2, -.2, 0, 4.65, 0, 2.7, PROJ); span(-.2, 4.45, 2.17, 4.65, 0, 2.7, WALL)
span(3.118, 0, 3.1299, 4.45, 0, H, DARK)
span(0, 4.438, 2.23, 4.4499, 0, H, DARK); span(3.03, 4.438, 3.13, 4.4499, 0, H, DARK)
span(2.23, 4.438, 3.03, 4.4499, 2.1, H, DARK); span(2.234, 4.44, 3.026, 4.4502, .005, 2.096, DARK)
box(2.33, 4.425, 1.0, .12, .02, .02, BLACK)

# --- окно и шторы -------------------------------------------------------------------
for x in (.484, 1.43, 2.376):
    span(x - .03, -.13, x + .03, -.07, 0, 2.4, GRAPH)
for z in (0, 2.34):
    span(.454, -.13, 2.406, -.07, z, z + .06, GRAPH)
curtain(.3, 2.5, .1, .015, H, TULLE, 28, .02)
curtain(.02, .5, .17, .01, H, DRAPE, 6, .04); curtain(2.2, 2.62, .17, .01, H, DRAPE, 5, .04)
box(2.8, .06, 1.95, .24, .12, .5, WHITE, .02, seg=5)   # бризер
box(3.02, .55, 2.27, .2, .8, .28, WHITE, .03, seg=5)    # кондиционер

# --- шкаф в цвет стены: растворяется ------------------------------------------------
span(0, 3.87, 2.1, 4.438, .05, H, DARK)
for i in range(5):
    for z0, z1 in ((.06, 2.1), (2.1, H - .008)):
        span(i * .42 + .002, 3.85, (i + 1) * .42 - .002, 3.868, z0 + .002, z1 - .002, DARK, .002)

MARK = set(bpy.data.objects)
# --- мягкое изголовье почти во всю стену ----------------------------------------------
n = 14
for i in range(n):
    box(3.18, 1.0 + (i + .5) * 2.72 / n, .22, .07, 2.72 / n - .004, .88, HEAD, .03, seg=5)
span(3.13, 1.0, 3.218, 3.72, 1.1, 1.12, OAK, .003)

# --- кровать ----------------------------------------------------------------------------
BY = 2.35
box(2.1, BY, .12, 2.08, 1.68, .16, OAK, .008); box(2.15, BY, 0, 1.75, 1.35, .12, BLACK, 0)
box(2.13, BY, .28, 2.0, 1.6, .2, BED, .06, seg=6)


def cloth(x0, x1, w, top, drop, m, seed, wr=.012, thick=.03):
    """Одеяло: лежит на матрасе, свисает по бокам, мелкие складки."""
    rnd = random.Random(seed)
    ph = [(rnd.uniform(2, 9), rnd.uniform(2, 11), rnd.uniform(0, 6), rnd.uniform(.3, 1)) for _ in range(9)]
    bm = bmesh.new()
    nx, ny, rows = 70, 90, []
    half = .81
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            v = (j / ny - .5) * w
            over = max(0, abs(v) - half)
            x = x0 + (x1 - x0) * i / nx
            f = sum(a * math.sin(kx * x + ky * v + p) for kx, ky, p, a in ph) / 4
            y = math.copysign(min(abs(v), half) + min(over, .05) * .6 + (f * .012 if over > .06 else 0), v)
            z = top - min(over, drop) ** 1.0 * (1 if over > .03 else .5) + f * wr * (1 if over < .02 else .3)
            row.append(bm.verts.new((x, -(BY + y), z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(ny):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    me = bpy.data.meshes.new("cloth"); bm.to_mesh(me); bm.free()
    o = add(me, "cloth", m, smooth=True)
    so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = thick; so.offset = 1
    ss = o.modifiers.new("u", "SUBSURF"); ss.levels = ss.render_levels = 1


cloth(1.1, 2.55, 2.12, .515, .3, BED, 3, .024, .04)
cloth(2.12, 2.5, 2.1, .558, .27, CREAM, 5, .016, .025)
cloth(1.14, 1.78, 2.2, .565, .32, RUST, 8, .02, .024)
for s in (-1, 1):
    pad(2.95, BY + s * .4, .63, .48, .7, .22, CREAM, tilt=(0, 118, s * 2), crown=.4, edge=4)
    pad(2.72, BY + s * .39, .6, .46, .66, .21, BED, tilt=(0, 134, -s * 3), crown=.4, edge=4)
pad(2.5, BY + .04, .59, .32, .52, .16, RUST, tilt=(0, 128, 4), crown=.4, edge=4)
if EVENING:  # подсветка за изголовьем и под кроватью
    light("AREA", 3.17, BY, 1.135, 9, size=.03, size_y=2.6, rot=(180, 0, 0))
    light("AREA", 2.1, BY - .86, .1, 3, size=1.9, size_y=.04); light("AREA", 2.1, BY + .86, .1, 3, size=1.9, size_y=.04)

# --- тумбочки, бра ------------------------------------------------------------------------
for y in (1.25, 3.45):
    box(2.98, y, .1, .3, .4, .38, OAK, .004)
    for i in range(13):
        box(2.825, y - .18 + i * .03, .115, .012, .02, .35, OAKV, .004)
    box(3.12, y, 1.42, .02, .08, .08, BLACK, .01)
    k = cyl(3.13, y, 1.455, .007, .16, BLACK, 12); k.rotation_euler[1] = math.pi / 2; k.location.x = 3.14
    cyl(3.05, y, 1.34, .075, .15, PAPER, 48, .06)
    cyl(3.05, y, 1.49, .062, .006, BLACK, 48); cyl(3.05, y, 1.336, .076, .005, BLACK, 48)
    light("POINT", 3.05, y, 1.31, 5 if EVENING else .8, size=.04)
# слева Steam Deck в доке, справа книги
box(2.97, 3.42, .48, .1, .13, .012, BLACK, .004); handheld(2.95, 3.42, .545, .298, BLACK, BLACK, rz=-18, tilt=68)
for i, (w, d, m) in enumerate(((.15, .21, SPINES[6]), (.13, .19, CREAM), (.13, .18, SPINES[4]))):
    box(2.98, 1.3, .48 + i * .019, w, d, .018, m, .002, rz=(8, -5, 14)[i])
cyl(2.93, 1.12, .48, .036, .085, WHITE, rad2=.041)

# --- выключатели, розетки с USB-C, колонка -----------------------------------------------------
for y in (1.52, 3.18):
    box(3.214, y, 1.2, .01, .155, .08, BLACK, .003)
    for dy in (-.037, .037):
        box(3.2075, y + dy, 1.207, .004, .066, .066, GRAPH, .002)
    cyl(3.2, y + .037, 1.24, .004, .004, WARM, 12)
box(3.214, BY + .23, 1.98, .01, .08, .08, BLACK, .003)  # розетка проектора
cyl(3.02, 1.38, .48, .045, .15, GRAPH, 48); cyl(3.02, 1.38, .63, .043, .006, BLACK, 48)  # колонка

# --- проектор на полочке над изголовьем -----------------------------------------------------
span(2.99, BY - .15, 3.22, BY + .15, 1.95, 1.97, OAK, .003)
box(3.09, BY, 1.972, .17, .2, .13, WHITE, .025, seg=5)
k = cyl(3.0, BY - .04, 2.035, .032, .012, GLASSK, 40); k.rotation_euler[1] = math.pi / 2
S0, S1, Z0, Z1 = 1.25, 3.35, .88, 2.06  # экран 2,1 × 1,18 м
if EVENING:  # кадр: закат в горах
    def glow(c, e):
        return emit("film", c, e)
    bands = ("#1D2A4D", "#34406B", "#6A4F78", "#A85C6B", "#D97B55", "#F0A858")
    for i, c in enumerate(bands):
        a, b = Z1 - (Z1 - Z0) * i / len(bands), Z1 - (Z1 - Z0) * (i + 1) / len(bands)
        span(0, S0, .002, S1, b, a, glow(c, 1.5))
    disc(2.6, 1.32, .15, glow("#FFE3B0", 4), .003)
    for x, base, amp, f, c in ((.004, 1.22, .13, 5, "#5B3E5C"), (.005, 1.1, .1, 8, "#33294A"), (.006, .98, .06, 13, "#141526")):
        bm = bmesh.new(); m = 90
        top = [(S0 + (S1 - S0) * i / m, base + amp * (.6 * math.sin(f * i / m * 2 + f) + .4 * math.sin(f * 2.7 * i / m))) for i in range(m + 1)]
        bm.faces.new([bm.verts.new((0, -y, z)) for y, z in top] + [bm.verts.new((0, -S1, Z0)), bm.verts.new((0, -S0, Z0))])
        me = bpy.data.meshes.new("hill"); bm.to_mesh(me); bm.free(); add(me, "hill", glow(c, .8), (x, 0, 0))

# --- уголок для чтения -------------------------------------------------------------------------
cyl(1.75, 1.0, 0, .72, .014, RUG, 96)
AX, AY, AR = 2.5, .82, 35
e = bpy.data.objects.new("armchair", None); scene.collection.objects.link(e)
ch = [pad(0, 0, .3, .58, .56, .18, CREAM, crown=.18, edge=8), pad(.25, 0, .57, .62, .56, .17, CREAM, tilt=(0, 107, 0), crown=.25, edge=6)]
for s in (-1, 1):
    ch += [box(.0, s * .33, .52, .56, .045, .03, OAK, .012, seg=4)]
    for dx, t in ((-.24, -5), (.24, 8)):
        k = box(dx, s * .33, 0, .032, .032, .53, OAKV, .008); k.rotation_euler[1] = math.radians(t); ch.append(k)
    ch.append(box(0, s * .33, .27, .5, .025, .035, OAK, .006))
for o in ch:
    o.parent = e
e.location, e.rotation_euler[2] = (AX, -AY, 0), math.radians(AR - 12)
cyl(1.78, .55, .44, .2, .022, OAK, 64)
for i in range(3):
    a = i * 2.09 + .4; cyl(1.78 + .12 * math.cos(a), .55 + .12 * math.sin(a), 0, .012, .44, OAKV, 16)
box(1.8, .56, .462, .13, .18, .016, SPINES[4], .002, rz=20); cyl(1.68, .5, .462, .036, .08, WHITE, rad2=.041)
# полочки «читаю сейчас» — обложками наружу
ART = [mat(f"art{i}", c, .6) for i, c in enumerate(("#B8573F", "#2F4A5A", "#E3DACB", "#C98A4B", "#1F2125", "#6E7560"))]
k = 0
for z in (1.3, 1.68):
    span(3.13, .22, 3.218, .95, z, z + .015, OAK, .002); span(3.125, .22, 3.133, .95, z + .015, z + .035, OAK, .002)
    for i in range(4):
        y = .32 + i * .178
        box(3.17, y, z + .015, .014, .128, .182, ART[(k * 5 + i) % 6], .001)
        disc(y, z + .12, .035, (CREAM, ART[0], ART[4], ART[3])[(i + k) % 4], 3.1622)
        box(3.162, y, z + .045, .001, .08, .012, (CREAM, ART[4])[(i + k) % 2], 0)
    k += 1
# торшер для чтения и увлажнитель
cyl(2.98, .3, 0, .12, .018, BLACK, 48); cyl(2.98, .3, .018, .009, 1.22, BLACK, 16)
cyl(2.98, .3, 1.02, .15, .2, PAPER, 64, .11)
light("POINT", 2.98, .3, .98, 9 if EVENING else 1, size=.06)
cyl(.42, .66, .34, .17, .022, OAK, 64)
for i in range(3):
    a = i * 2.09; cyl(.42 + .11 * math.cos(a), .66 + .11 * math.sin(a), 0, .012, .34, OAKV, 16)
cyl(.42, .66, .362, .085, .2, WHITE, 64, .065); cyl(.42, .66, .562, .03, .02, OAK, 32)

shift(set(bpy.data.objects) - MARK, -.1, lambda x, y: x > .6)  # стена сдвинута на 10 см

# --- свет ----------------------------------------------------------------------------------------
for x, y in ((1.1, 3.4), (.9, 1.0)):
    cyl(x, y, H - .004, .042, .006, BLACK); cyl(x, y, H - .006, .026, .004, WARM)
    light("SPOT", x, y, H - .03, 9 if EVENING else 10, size=.03, spot=80)
if not EVENING:
    light("AREA", 1.43, -.35, 1.2, 240, color=(1, .96, .9), size=1.95, size_y=2.4, rot=(-90, 0, 0))
    light("AREA", 1.6, 3.0, H - .02, 12, color=(1, .95, .88), size=2.2, size_y=1.6)

CAMS = {"window": ((.22, 3.72, 1.42), (2.35, .3, 1.0), 19), "wardrobe": ((.3, .5, 1.42), (2.5, 4.3, 1.0), 19),
        "cinema": ((2.92, 1.85, 1.3), (0, 2.3, 1.05), 17)}
finish("bedroom", CAMS, (1.6, 2.2), (.35, 1.7))
