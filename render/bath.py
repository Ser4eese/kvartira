"""Санузел: тёплый бетон ровной сеткой, дуб, оливковая полоса в душе. Запуск — см. common.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

TILE = mat("tile", "#B9B1A6", .5, noise=.12)
FTILE = mat("ftile", "#A39B90", .55, noise=.12)
GROUT = mat("grout", "#8F887E", .9)
GREEN = [mat(f"kit{i}", c, .22) for i, c in enumerate(("#6C7358", "#747B5F", "#636A51", "#7B8166"))]
MIRROR = mat("mirror", "#F2F2F2", .02, metal=1)
CERAM = mat("ceramic", "#F5F3EF", .12)
TOWEL = mat("towel", "#A8765A", 1, tex="rough_linen", size=.12, tint=.85, bump=1.2)
TOWEL2 = mat("towel2", "#E6DDCD", 1, tex="rough_linen", size=.12, tint=.85, bump=1.2)
GLASS = sheer("glass", "#FFFFFF", .94)
g = GLASS.node_tree  # стекло: почти прозрачное с отражением
gl = g.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .01
mx = [n for n in g.nodes if n.type == "MIX_SHADER" and n.outputs[0].links and n.outputs[0].links[0].to_node.type == "OUTPUT_MATERIAL"][0]
g.links.new(gl.outputs[0], mx.inputs[1])
X0, X1, Y0, Y1 = 4.04, 6.5, 6.61, 9.3


def tiles(axis, face, p0, p1, z0, z1, w, h, m, side, gap=.0015, t=.008):
    """Плитка ровной сеткой. axis — вдоль какой оси идёт стена, side — куда смотрит."""
    a = p0
    while a < p1 - .005:
        b, z = min(a + w, p1), z0
        while z < z1 - .005:
            c = min(z + h, z1); mm = random.choice(m) if isinstance(m, list) else m
            lo, hi = sorted((face, face + side * t))
            span(*((a + gap, lo, b - gap, hi) if axis == "x" else (lo, a + gap, hi, b - gap)), z + gap, c - gap, mm, .001 if w > .1 else .003)
            z = c
        a = b


for args in (("x", Y0, X0, X1, 1), ("x", Y1, X0, X1, -1), ("y", X0, Y0, Y1, 1)):
    ax, f, a, b, s = args
    lo, hi = sorted((f, f + s * .004)); span(*((a, lo, b, hi) if ax == "x" else (lo, a, hi, b)), 0, H, GROUT)
    if ax == "x":
        tiles(ax, f, a, b, 0, H, 1.8, .9, TILE, s)
tiles("y", X0, Y0, 6.91, 0, H, 1.8, .9, TILE, 1); tiles("y", X0, 7.81, Y1, 0, H, 1.8, .9, TILE, 1); tiles("y", X0, 6.91, 7.81, 2.1, H, 1.8, .9, TILE, 1)
span(X0, 6.914, X0 + .008, 7.806, .005, 2.096, WALL, .002); box(X0 + .03, 7.0, 1.0, .02, .12, .02, BLACK)  # дверь
span(X1 - .004, Y0, X1, Y1, 0, H, GROUT)
tiles("y", X1, 7.52, Y1, 0, H, 1.8, .9, TILE, -1)
tiles("y", X1, Y0, 7.52, 0, H, .03, .2, GREEN, -1)   # оливковая полоса в душе
span(X0, Y0, X1, Y1, 0, .003, GROUT)
for i in range(3):
    for j in range(3):
        a, b = X0 + i * .9, Y0 + j * .9
        if a < X1 and b < Y1:
            span(a + .001, b + .001, min(a + .9, X1) - .001, min(b + .9, Y1) - .001, 0, .008, FTILE, .001)
span(X0, Y0, X1, Y1, 2.5, 2.52, CEIL)

# --- душ: без поддона, стекло перед раковиной ---
span(5.0, 7.44, 6.4, 7.47, .0082, .0095, BLACK)  # линейный трап
span(5.55, 7.51, 6.49, 7.518, .01, 2.05, GLASS, 0)
for z in (.008, 2.045):
    span(5.55, 7.505, 6.49, 7.523, z, z + .014, BLACK)
span(5.545, 7.505, 5.557, 7.523, .01, 2.05, BLACK); box(5.55, 7.06, 2.04, .014, .9, .014, BLACK)
cyl(6.42, 7.06, 1.0, .011, 1.15, BLACK, 20); box(6.27, 7.06, 2.14, .32, .022, .022, BLACK, .008); cyl(6.13, 7.06, 2.105, .125, .012, BLACK, 64)
box(6.46, 7.06, 1.0, .05, .28, .05, BLACK, .012); cyl(6.4, 7.2, 1.45, .035, .02, BLACK, 32); box(6.41, 7.2, 1.25, .018, .018, .2, BLACK, .006)
span(5.7, 6.62, 6.1, 6.73, 1.1, 1.115, BLACK)  # полочка
for x, h, m in ((5.78, .19, CLAY), (5.87, .16, TERRA), (5.97, .21, GRAPH)):
    cyl(x, 6.675, 1.115, .03, h, m)

# --- тумба с раковиной, зеркальный шкаф с подсветкой ---
span(6.03, 7.7, 6.49, 8.5, .42, .84, OAK, .004); span(6.022, 7.7, 6.03, 8.5, .628, .634, BLACK, 0)
for z0, z1 in ((.424, .626), (.636, .836)):
    span(6.012, 7.703, 6.03, 8.497, z0, z1, OAK, .003)
span(6.0, 7.69, 6.49, 8.51, .84, .86, STONE, .003)
cyl(6.24, 8.1, .86, .19, .11, CERAM, 72, .2); cyl(6.24, 8.1, .971, .185, .0015, mat("basin", "#D8D5CF", .2), 72)
cyl(6.44, 8.1, .86, .013, .24, BLACK, 20); box(6.37, 8.1, 1.09, .16, .022, .018, BLACK, .007)
span(6.36, 7.72, 6.488, 8.48, 1.22, 2.02, OAK, .003); span(6.352, 7.722, 6.36, 8.478, 1.222, 2.018, MIRROR, 0)
span(6.38, 7.74, 6.47, 8.46, 1.212, 1.22, WARM); span(6.38, 7.74, 6.47, 8.46, 2.02, 2.028, WARM)
light("AREA", 6.42, 8.1, 1.2, 9, size=.08, size_y=.7); light("AREA", 6.42, 8.1, 2.04, 9, size=.08, size_y=.7, rot=(180, 0, 0))
light("AREA", 6.2, 8.1, .41, 3, size=.3, size_y=.7)
cyl(6.37, 7.8, .86, .032, .13, GRAPH); cyl(6.33, 8.42, .86, .035, .1, CLAY)

# --- унитаз, инсталляция и шкаф с бойлером над ней ---
span(6.36, 8.52, 6.49, 9.29, .008, 1.1, TILE); span(6.35, 8.52, 6.49, 9.29, 1.1, 1.12, OAK, .003)
pad(6.115, 8.905, .14, .49, .37, .3, CERAM, crown=.05, edge=5); box(6.27, 8.905, .15, .18, .35, .26, CERAM, .05, seg=6); pad(6.115, 8.905, .395, .48, .37, .045, CERAM, crown=.05, edge=6)
box(6.355, 8.905, .92, .01, .22, .14, BLACK, .004)
span(6.14, 8.53, 6.49, 9.285, 1.45, 2.5, OAKV, .003)
for a, b in ((8.532, 8.906), (8.909, 9.283)):
    span(6.122, a, 6.14, b, 1.452, 2.498, OAKV, .002)
light("AREA", 6.3, 8.9, 1.44, 3, size=.03, size_y=.7)
cyl(6.42, 8.62, 1.12, .035, .1, TERRA); box(6.42, 9.1, 1.12, .1, .14, .05, SPINES[6], .002); box(6.42, 9.1, 1.17, .1, .13, .02, CREAM, .002)

BEFORE = set(bpy.data.objects)
# --- стирально-сушильная машина в раме под орех: над ней зазор, открытая полка и шкаф ---
span(4.72, 8.68, 4.74, 9.29, 0, 2.5, OAKV); span(5.34, 8.68, 5.36, 9.29, 0, 2.5, OAKV)
span(4.74, 9.27, 5.34, 9.29, .98, 1.42, OAK)
span(4.74, 8.7, 5.34, 9.29, .96, .98, OAK, .002)   # полка держится на раме, не на машине
span(4.74, 8.7, 5.34, 9.29, 1.4, 2.5, OAK)
for a, b in ((4.742, 5.039), (5.041, 5.338)):
    span(a, 8.682, b, 8.7, 1.402, 2.498, OAKV, .002)
box(5.04, 9.0, .02, .59, .57, .85, WHITE, .01, seg=4)
for q, t, m in ((.2, .02, GRAPH), (.17, .03, GLASSK)):
    k = cyl(5.04, 8.712 - t / 2, .42 - t / 2, q, t, m, 72); k.rotation_euler[0] = math.pi / 2
box(5.12, 8.713, .77, .3, .004, .06, GLASSK, .001); k = cyl(4.84, 8.708, .79, .028, .02, STEEL, 40); k.rotation_euler[0] = math.pi / 2
for n, m in enumerate((TOWEL2, TOWEL, TOWEL2)):
    box(4.92, 8.98, .98 + n * .07, .28, .36, .066, m, .02, seg=5)
for x, h, m in ((5.16, .2, CREAM), (5.26, .15, CLAY)):
    cyl(x, 8.9, .98, .04, h, m)
light("AREA", 5.04, 8.95, 1.39, 2, size=.5, size_y=.03)

shift(set(bpy.data.objects) - BEFORE, -.11, lambda x, y: True)  # ближе к стояку: перед унитазом 62 см

# --- короб стояка, станция робота, полотенца ---
tiles("x", 8.85, 4.04, 4.6, 0, 2.5, 1.8, .9, TILE, -1); span(4.04, 8.85, 4.6, 9.3, 0, 2.5, TILE); 
box(4.28, 8.6, .008, .4, .4, .46, WHITE, .03, seg=5); box(4.28, 8.42, .008, .33, .05, .1, BLACK, .01)
for i in range(6):
    box(4.1, 8.1, .75 + i * .15, .02, .5, .02, BLACK, .008)
for y in (7.86, 8.34):
    box(4.085, y, .68, .025, .025, .9, BLACK, .008)
box(4.105, 8.18, .86, .05, .28, .5, TOWEL, .02, seg=5); box(4.105, 7.98, 1.1, .045, .16, .35, TOWEL2, .018, seg=5)
# узкий шкаф для полотенец
span(4.25, 6.62, 4.85, 6.96, 0, 2.5, OAKV, .003); span(4.548, 6.96, 4.552, 6.978, .06, 2.49, BLACK, 0)
for a, b in ((4.252, 4.548), (4.552, 4.848)):
    span(a, 6.96, b, 6.978, .06, 2.49, OAKV, .002)
box(5.55, 8.05, .008, .5, .75, .016, TOWEL2, .006, seg=3)

# --- свет ---
for x, y, e in ((4.8, 7.7, 26), (5.45, 8.4, 30), (5.8, 7.05, 30)):
    cyl(x, y, 2.496, .042, .006, BLACK); cyl(x, y, 2.494, .026, .004, WARM)
    light("SPOT", x, y, 2.47, e, color=(1, .84, .66), size=.03, spot=110)
light("AREA", 5.2, 7.9, 2.48, 26, color=(1, .88, .74), size=1.8, size_y=1.8)

CAMS = {"sink": ((4.3, 8.02, 1.5), (6.5, 7.75, 1.08), 17), "laundry": ((4.45, 7.2, 1.5), (5.95, 9.3, 1.1), 16)}
finish("bath", CAMS, (5.3, 8), (.1, .15))
