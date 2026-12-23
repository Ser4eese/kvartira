"""Гостиная-кухня. Запуск — см. common.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

span(6.488, 0, 6.4999, 4.28, 0, H, OLIVE)
span(3.43, 0, 3.4335, 1.93, 0, H, CLAYW)  # зона стола — цветом
span(3.43, 0, 3.442, 4.55, 0, .06, WALL)
box(2.92, 4.655, 1.0, .12, .02, .02, BLACK)
# окно
for x in (3.804 + .03, 4.78, 5.756 - .03):
    span(x - .03, -.13, x + .03, -.07, .5, 2.4, GRAPH)
for z in (.5, 2.34):
    span(3.804, -.13, 5.756, -.07, z, z + .06, GRAPH)
span(3.75, -.12, 5.81, .06, .47, .5, WHITE)

# --- текстиль у окна: шторы во всю стену ---------------------------------------
curtain(3.84, 5.98, .13, .015, H, TULLE, 26, .022)
curtain(3.46, 3.98, .2, .01, H, LINEN, 6, .038)
curtain(5.62, 6.08, .2, .01, H, LINEN, 5, .038)

# --- шкаф у окна в цвет стены -----------------------------------------------
span(6.12, .32, 6.488, 1.62, .04, H, WALL)
for i in range(3):
    y = .32 + i * 1.3 / 3
    span(6.098, y + .002, 6.118, y + 1.3 / 3 - .002, .06, H - .01, WALL, .002)

# --- ТВ-зона --------------------------------------------------------------------
C0, C1 = 1.95, 4.05
for z0, z1 in ((.24, .26), (.52, .54)):
    span(6.05, C0, 6.488, C1, z0, z1, OAK, .002)
for y in (C0, 2.47, 3.51, C1 - .02):
    span(6.055, y, 6.47, y + .02, .26, .52, OAK, 0)
span(6.045, C0, 6.06, 2.485, .243, .537, OAK, .002); span(6.045, 3.515, 6.06, C1, .243, .537, OAK, .002)
TVY, TVZ = 3.1, 1.17  # центр экрана на уровне глаз с дивана
box(6.44, TVY, TVZ - .355, .035, 1.23, .71, BLACK, .004)
box(6.421, TVY, TVZ - .345, .004, 1.215, .69, SCREEN, 0)
for z in (TVZ - .3, TVZ + .3):  # подсветка за экраном
    span(6.462, TVY - .54, 6.472, TVY + .54, z, z + .012, WARM)
for y in (TVY - .54, TVY + .53):
    span(6.462, y, 6.472, y + .012, TVZ - .3, TVZ + .3, WARM)
for y in (2.62, 3.58):  # колонки
    box(6.29, y, .54, .18, .14, .215, BLACK, .004)
    for z, q in ((.605, .048), (.7, .02)):
        k = cyl(6.198, y, z, q, .006, GRAPH, 40); k.rotation_euler[1] = math.pi / 2
light("AREA", 6.28, 3.07, .235, 5 if EVENING else .6, size=.05, size_y=2.1)
# приставки в открытой нише
span(6.12, 2.62, 6.38, 3.01, .3, .345, BLACK, .008)
for z in (.283, .348):
    box(6.25, 2.815, z, .27, .4, .014, WHITE, .006, seg=4)
span(6.13, 3.2, 6.2, 3.4, .26, .37, BLACK, .008); handheld(6.165, 3.3, .41, .24, BLUE, CORAL, tilt=88)
light("AREA", 6.12, 2.99, .515, 1.6 if EVENING else .5, size=.02, size_y=.95)
handheld(6.2, 3.87, .605, .298, BLACK, BLACK, rz=8, tilt=68)
box(6.225, 3.87, .54, .1, .13, .012, BLACK, .004)
# проигрыватель
VX, VY = 6.27, 2.2
box(VX, VY, .555, .36, .44, .05, OAK, .006)
for a in (-.14, .14):
    for b in (-.18, .18):
        cyl(VX + a, VY + b, .54, .018, .015, BLACK, 20)
cyl(VX, VY + .04, .605, .152, .014, STEEL, 96); cyl(VX, VY + .04, .619, .15, .003, GLASSK, 96)
cyl(VX, VY + .04, .622, .048, .0008, TERRA, 48); cyl(VX, VY + .04, .619, .003, .012, STEEL, 12)
cyl(VX + .12, VY - .17, .605, .022, .03, BLACK, 32)
o = box(VX + .01, VY - .125, .635, .235, .008, .006, STEEL, .002); o.rotation_euler[2] = math.radians(-24)

# --- диван 220×97 на дубовых ножках --------------------------------------------
SX, SY = 3.93, 3.15  # центр; спинка у стены x=3.43
box(SX, SY, .15, .95, 2.18, .16, SOFA, .04, seg=5)
box(3.52, SY, .2, .17, 2.18, .55, SOFA, .06, seg=6)
for s in (-1, 1):
    box(SX, SY + s * 1.03, .2, .93, .14, .42, SOFA, .055, seg=6)
    pad(SX + .08, SY + s * .485, .27, .84, .97, .23, SOFA, crown=.12, edge=14)
    pad(3.7, SY + s * .485, .56, .5, .95, .24, SOFA, tilt=(0, 74, 0), crown=.2, edge=8)
    for dx in (-.38, .38):
        cyl(SX + dx, SY + s * .98, 0, .014, .16, OAKV, 16, .022)
pad(3.86, SY - .82, .56, .46, .46, .17, CREAM, tilt=(0, 66, 14), crown=.55)
pad(3.9, SY - .52, .53, .4, .4, .15, TERRA, tilt=(0, 60, -8), crown=.55)
pad(3.86, SY + .82, .56, .46, .46, .17, CREAM, tilt=(0, 66, -12), crown=.55)

bm = bmesh.new()
path = [(-.16, .33), (-.1, .45), (-.085, .6), (-.06, .632), (0, .64), (.06, .632), (.085, .6), (.095, .5), (.1, .3)]
rows = [[bm.verts.new((3.92 + (i / 40 - .5) * .52, -(SY - 1.03 - py + .006 * math.sin(i * 1.1 + k * .3)), pz + .004 * math.sin(i * .9 + k))) for i in range(41)] for k, (py, pz) in enumerate(path[1:])]
for a, b in zip(rows, rows[1:]):
    for i in range(40):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
me = bpy.data.meshes.new("throw"); bm.to_mesh(me); bm.free()
o = add(me, "throw", CREAM, smooth=True)
so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .022; so.offset = 0
ss = o.modifiers.new("ss", "SUBSURF"); ss.levels = ss.render_levels = 2

# --- ковёр, стол-трансформер (дуб, чёрная Х-опора) ----------------------------
box(5.05, 3.12, 0, 1.6, 2.3, .012, RUG, .004)
for y in (2.1, 2.16, 4.08, 4.14):
    box(5.05, y, .0125, 1.5, .018, .0012, SOFA, 0)
for i in range(9):
    for j in range(2):
        box(4.45 + i * .15, 2.3 + j * 1.64, .0125, .05, .05, .0012, TERRA, 0, rz=45)
SUN0 = mat("vol", "#B8473A", .6)
TX, TY = 5.13, 3.12
box(TX, TY, .37, .6, .6, .028, OAK, .004)   # 60×60, раскладывается до 120×80
box(TX, TY, .335, .6, .6, .028, OAK, .004); box(TX, TY, .305, .54, .54, .03, BLACK, .003)
for s in (-1, 1):
    for t in (-1, 1):
        o = box(TX + s * .22, TY, .155, .022, .54, .022, BLACK, .002)
        o.rotation_euler[0] = math.radians(31 * t)
    box(TX, TY + s * .24, .012, .46, .022, .022, BLACK, .002)
cyl(TX - .14, TY + .14, .398, .13, .018, CLAY); cyl(TX - .15, TY + .15, .416, .036, .075, WHITE, rad2=.041)
box(TX + .08, TY - .13, .398, .2, .27, .022, CREAM, .002, rz=12); box(TX + .08, TY - .13, .42, .13, .18, .016, SUN0, .002, rz=4)
gamepad(TX + .13, TY + .15, .398, WHITE, rz=25)

# --- бумажный светильник ---------------------------------------------------------
LX, LY, LZ, LR = 5.17, 3.12, 2.29, .2
bm = bmesh.new()
rings, segs = 88, 64
rows = []
for i in range(rings + 1):
    t = .16 + (math.pi - .32) * i / rings
    r = LR * math.sin(t) * (1 + .012 * abs(math.sin(i * math.pi / 4)))
    rows.append([bm.verts.new((r * math.cos(2 * math.pi * j / segs), r * math.sin(2 * math.pi * j / segs), LR * .8 * math.cos(t))) for j in range(segs)])
for a, b in zip(rows, rows[1:]):
    for j in range(segs):
        bm.faces.new((a[j], b[j], b[(j + 1) % segs], a[(j + 1) % segs]))
me = bpy.data.meshes.new("lantern"); bm.to_mesh(me); bm.free()
add(me, "lantern", PAPER, (LX, LY, LZ), smooth=True)
cyl(LX, LY, LZ + .15, .003, H - LZ - .15, BLACK, 8); cyl(LX, LY, H - .025, .05, .025, WHITE)

# --- витрина над диваном: меняй обложки и постеры -------------------------------------
span(3.43, 2.35, 3.53, 3.95, 1.2, 1.218, OAK, .002); span(3.522, 2.35, 3.532, 3.95, 1.218, 1.24, OAK, .002)


def cover(y, w, h, m, frame=None, x=3.45):
    box(x, y, 1.218, .014, w, h, frame or m, .001)
    if frame:
        box(x + .0072, y, 1.218 + .012, .002, w - .024, h - .024, m, 0)
    return x + .0086


SUN = mat("sun", "#C9503C", .7)
f = cover(2.68, .5, .7, CREAM, BLACK)  # постер
disc(2.68, 1.67, .15, SUN, f)
for i in range(5):
    box(f, 2.68, 1.33 + i * .032, .001, .38 - abs(i - 2) * .05, .012, GRAPH, 0)
f = cover(3.14, .315, .315, mat("lp1", "#2F4A5A", .6))  # пластинки
disc(3.14, 1.375, .1, SPINES[8], f); disc(3.14, 1.375, .065, mat("lp1b", "#2F4A5A", .6), f + .001)
f = cover(3.42, .315, .315, mat("lp2", "#B8573F", .6), x=3.468)
for i in range(4):
    disc(3.42, 1.22, .15 - i * .035, (CREAM, SPINES[5], CREAM, GRAPH)[i], f + i * .0008, True)
f = cover(3.74, .24, .32, SPINES[3])  # обложка игры / книг
disc(3.74, 1.42, .07, CREAM, f); box(f, 3.74, 1.27, .001, .16, .02, SUN, 0)

# бра для чтения
box(3.44, 4.12, 1.42, .02, .07, .1, BLACK, .008); cyl(3.52, 4.12, 1.47, .006, .1, BLACK, 12)
k = cyl(3.485, 4.12, 1.51, .006, .08, BLACK, 12); k.rotation_euler[1] = math.pi / 2
cyl(3.55, 4.12, 1.4, .06, .09, BLACK, 40, .03); cyl(3.55, 4.12, 1.402, .045, .006, WARM, 32)
light("SPOT", 3.55, 4.12, 1.395, 7 if EVENING else 1, size=.04, spot=110)

# --- рабочее место ----------------------------------------------------------------
DY = 1.08
box(3.81, DY, .715, .74, 1.6, .03, OAK, .004)
for s in (-1, 1):
    for dx in (-.33, .33):
        box(3.81 + dx, DY + s * .76, 0, .03, .03, .715, BLACK, .002)
    box(3.81, DY + s * .76, .685, .66, .03, .03, BLACK, .002)
for s in (-1, 1):
    box(3.62, DY + s * .31, .86, .02, .6, .35, BLACK, .004, rz=-6 * s)
    box(3.6315, DY + s * .31, .87, .003, .585, .33, SCREEN, 0, rz=-6 * s)
    box(3.6, DY + s * .31, .745, .03, .04, .2, BLACK); box(3.62, DY + s * .31, .745, .17, .22, .008, BLACK)
box(3.95, DY, .745, .13, .38, .016, WHITE, .004); box(3.96, DY - .3, .745, .1, .06, .028, WHITE, .012)
span(3.43, .4, 3.65, 1.86, 1.55, 1.58, OAK, .003)  # тонкая полка вместо шкафа
books(.45, 1.42, 3.54, 1.58, .15, .2, .24, (.018, .034), along="y")
cyl(3.54, 1.55, 1.58, .055, .11, CLAY, rad2=.07)
box(3.7, .47, .02, .45, .21, .44, BLACK, .006)  # системный блок
box(3.535, 2.0, 2.27, .2, .8, .28, WHITE, .03, seg=5)  # кондиционер
# кресло
CX, CY = 4.2, DY + .02
pad(CX, CY, .43, .48, .48, .1, CREAM, crown=.2, edge=8)
o = pad(CX + .25, CY, .74, .48, .46, .09, CREAM, tilt=(0, 98, 0), crown=.25, edge=6)
cyl(CX, CY, .1, .022, .35, BLACK, 20)
for i in range(5):
    a = math.radians(72 * i + 10)
    q = box(CX + .15 * math.cos(a), CY - .15 * math.sin(a), .075, .3, .035, .025, BLACK, .008); q.rotation_euler[2] = a
    cyl(CX + .29 * math.cos(a), CY - .29 * math.sin(a), 0, .026, .055, BLACK, 16)
box(CX + .25, CY, .46, .03, .05, .28, BLACK, .008)

# --- рейки ------------------------------------------------------------------------
for i in range(15):
    box(5.32 + i * .08, 4.33, 0, .04, .04, H, OAKV, .002)

# библиотека книг, вставленная в рейки
for k, z in enumerate((.86, 1.16, 1.46, 1.76)):
    span(5.32, 4.16, 6.46, 4.31, z, z + .02, OAK, .002)
    a, b = ((5.35, 6.1), (5.62, 6.44), (5.35, 6.44), (5.35, 5.95))[k]
    books(a, b, 4.235, z + .02, .13, fill=.98)
span(5.32, 4.352, 6.46, 4.36, .84, 2.0, LIGHTF)  # щит от кухонного пара
box(6.28, 4.235, .88, .1, .1, .1, TERRA, .02, seg=5); box(5.46, 4.235, 1.18, .13, .1, .15, BLACK, .01)
handheld(5.46, 4.17, 1.26, .12, WHITE, WHITE, rz=90, tilt=88)
cyl(6.1, 4.235, 1.78, .035, .16, CLAY, rad2=.02); cyl(6.27, 4.235, 1.78, .05, .09, SPINES[6], rad2=.04)

import kitchen  # noqa: E402,F401

BEFORE = set(bpy.data.objects)
# --- прихожая: шкаф --------------------------------------------------------------
span(2.17, 5.7, 2.75, 8.1, 0, H, WALL)
for i in range(5):
    span(2.75, 5.7 + i * .48 + .0015, 2.768, 5.7 + (i + 1) * .48 - .0015, .06, H - .01, WALL, .0015)
HALL = set(bpy.data.objects) - BEFORE

# --- климат: очиститель -------------------------------------------------
PX, PY = 5.42, .42  # не мешает дверцам шкафа
cyl(PX, PY, .0, .125, .03, GRAPH, 64); cyl(PX, PY, .03, .13, .5, WHITE, 64); cyl(PX, PY, .53, .12, .012, GRAPH, 64)
for i in range(16):
    cyl(PX, PY, .06 + i * .013, .1312, .004, GRAPH, 64)
cyl(PX, PY, .542, .06, .004, WARM, 48)

# --- свет ----------------------------------------------------------------------------
SPOTS = [(3.9, 4.9), (4.8, 5.4), (5.6, 5.4), (3.2, 5.4), (3.2, 6.8), (3.2, 8.3)]
for x, y in SPOTS:
    cyl(x, y, H - .004, .042, .006, BLACK); cyl(x, y, H - .006, .026, .004, WARM)
    light("SPOT", x, y, H - .03, 32 if EVENING else 14, size=.03, spot=95)
span(4.24, .9, 4.265, 4.1, H - .012, H, BLACK)  # встроенный магнитный трек
for y, rx, ry, e in ((1.1, 0, 14, 22), (2.75, 0, 32, 22), (3.55, 0, 32, 22)):
    o = cyl(4.2525, y, H - .15, .022, .13, BLACK, 24)
    o.rotation_euler = (0, math.radians(ry), 0)
    light("SPOT", 4.235, y, H - .16, e if EVENING else e * .3, size=.025, spot=70, rot=(rx, -ry, 0))
if EVENING:
    light("POINT", LX, LY, LZ - .3, 16, size=.2)

if not EVENING:
    light("AREA", 4.78, -.35, 1.45, 230, color=(1, .96, .9), size=1.95, size_y=1.9, rot=(-90, 0, 0))
    light("AREA", 4.9, 4.6, H - .02, 14, color=(1, .95, .88), size=2.2, size_y=2.2)  # мягкая подсветка глубины

# --- камеры -------------------------------------------------------------------------
CAMS = {"window": ((4.5, 4.95, 1.32), (5.1, 0, 1.05), 19), "cook": ((4.2, 4.42, 1.5), (5.62, 6.41, 1.1), 18), "kitchen": ((5.45, .95, 1.38), (4.82, 5.6, 1.1), 18)}
# перегородка со спальней сдвинута на 10 см: всё, что у этой стены, едет следом
shift(set(bpy.data.objects) - SHELL, -.1, lambda x, y: x < 4.55 and y < 4.5)
FLAT = os.environ.get("FLAT")  # в сборке всей квартиры прихожую ставит hall.py
if FLAT:
    for o in HALL:
        bpy.data.objects.remove(o)
finish("living", CAMS, (4.9, 3.1))
