"""Сцена квартиры → flat.glb для сайта. Запуск: blender -b out/flat-view.blend -P web.py
Всё объединяется по материалам; стены и то, что на них висит, — в отдельных узлах W*, сайт их опускает."""
import bpy, math, os, re
import numpy as np
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "out", "web"); os.makedirs(TMP, exist_ok=True)
# имя: (ось нормали, координата, от, до) по плану, y вниз от окон
WALLS = {"N": ("y", -.1, -.2, 6.7), "W": ("x", -.1, -.2, 4.65), "S1": ("y", 4.55, -.2, 2.17), "PD": ("y", 4.55, 2.07, 3.33),
         "W2": ("x", 2.07, 4.45, 9.5), "S": ("y", 9.4, 1.97, 6.7), "E": ("x", 6.6, -.2, 9.5), "P": ("x", 3.23, -.2, 4.65),
         "B1": ("y", 6.51, 3.84, 6.7), "B2": ("x", 3.94, 6.41, 9.5)}
# высокая мебель опускается целиком вместе со своей стеной: x0, x1, y0, y1, от какой высоты
TALL = [("S1", -.1, 2.2, 3.78, 4.5, 0), ("W2", 2.1, 2.85, 5.6, 8.16, 0), ("B1", 3.8, 4.47, 5.7, 6.45, 0), ("E", 5.8, 6.55, 4.5, 5.22, 0),
        ("E", 5.95, 6.55, .25, 1.72, 0), ("B1", 4.2, 4.9, 6.55, 7.0, 0), ("S", 4.0, 5.3, 8.64, 9.35, 0), ("B1", 4.4, 6.0, 5.95, 6.45, 1.4),
        ("E", 6.0, 6.55, 5.2, 6.45, 1.4), ("R", 5.25, 6.55, 4.12, 4.42, 0)]
DENSE = {"cloth": .1, "throw": .15, "lantern": .2, "pad": .35, "curtain": .6}


def group(name, x0, x1, y0, y1, z0, z1):
    if name.startswith("curtain"):
        return "N"
    for k, a0, a1, b0, b1, h in TALL:
        if x0 >= a0 and x1 <= a1 and y0 >= b0 and y1 <= b1 and z0 >= h and z1 > .03:
            return k
    best = None
    for k, (ax, c, a, b) in WALLS.items():
        lo, hi, m = (x0, x1, (y0 + y1) / 2) if ax == "x" else (y0, y1, (x0 + x1) / 2)
        length = (y1 - y0) if ax == "x" else (x1 - x0)
        far = max(abs(lo - c), abs(hi - c))
        if not a <= m <= b:
            continue
        flat = far < .16 and z1 > .15                      # сама стена, краска, плитка, дверь
        hung = z0 > .6 and far < .56 and length > .01        # висит на стене
        if flat or hung:
            if best is None or far < best[0]:
                best = (far, k)
    return best[1] if best else "base"


def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)
def linear(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def simple(m):
    """Простой материал для веба + (масштаб, поворот), если есть текстура."""
    nt = m.node_tree; by = {}
    for n in nt.nodes:
        by.setdefault(n.type, n)
    new = bpy.data.materials.new("w_" + m.name); new.use_nodes = True
    b = next(n for n in new.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); uv = None
    src = by.get("BSDF_PRINCIPLED")
    if src:
        col = list(src.inputs["Base Color"].default_value)
        for k in ("Base Color", "Roughness", "Metallic"):
            b.inputs[k].default_value = src.inputs[k].default_value
        if by.get("TEX_IMAGE"):
            hs, mx, mp = by["HUE_SAT"], by["MIX_RGB"], by["MAPPING"]
            im = by["TEX_IMAGE"].image.copy(); im.scale(512, 512)
            px = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4); c = linear(px[:, :3])
            top = c.max(1, keepdims=True); c = (top - (top - c) * hs.inputs["Saturation"].default_value) * hs.inputs["Value"].default_value
            t = mx.inputs[0].default_value; c = c * (1 - t) + np.array(mx.inputs[2].default_value[:3]) * t
            px[:, :3] = np.clip(srgb(np.clip(c, 0, 1)), 0, 1)
            out = bpy.data.images.new("t_" + re.sub(r"\W", "_", m.name), 512, 512); out.pixels = px.ravel().tolist()
            out.filepath_raw = os.path.join(TMP, out.name + ".png"); out.file_format = "PNG"; out.save()
            tn = new.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = out
            new.node_tree.links.new(tn.outputs[0], b.inputs["Base Color"])
            uv = (np.array(mp.inputs["Scale"].default_value), np.array(Euler(mp.inputs["Rotation"].default_value).to_matrix()))
        if m.name.startswith("mirror"):
            b.inputs["Base Color"].default_value = (.62, .68, .7, 1); b.inputs["Roughness"].default_value = .15
    elif by.get("EMISSION"):
        c = by["EMISSION"].inputs["Color"].default_value
        b.inputs["Base Color"].default_value = c; b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = .7
    if not src and not by.get("EMISSION") or m.name.startswith(("glass", "tulle")) and "glassk" not in m.name.lower():
        c = next((n.inputs["Color"].default_value for n in nt.nodes if n.type in ("BSDF_DIFFUSE", "BSDF_TRANSLUCENT")), (1, 1, 1, 1))
        b.inputs["Base Color"].default_value = c; b.inputs["Alpha"].default_value = .18 if m.name.startswith("glass") else .45
        new.surface_render_method = "BLENDED"
    return new, uv


bpy.context.view_layer.update()
hidden = set(bpy.data.collections["Потолок"].objects)
for o in bpy.data.objects:
    r = DENSE.get(o.name.split(".")[0])
    if r and o.type == "MESH":
        o.modifiers.new("web", "DECIMATE").ratio = r
dg = bpy.context.evaluated_depsgraph_get()
mats, parts, seen = {}, {}, {}
for o in [o for o in bpy.data.objects if o.type == "MESH" and o not in hidden]:
    e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
    if not len(me.loop_triangles) or not o.material_slots:
        continue
    n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); w = co @ M[:3, :3].T + M[:3, 3]
    lo, hi = w.min(0), w.max(0)
    g = group(o.name, lo[0], hi[0], -hi[1], -lo[1], lo[2], hi[2]); seen.setdefault(g, []).append(o.name)
    T = len(me.loop_triangles); vi = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get("vertices", vi)
    li = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get("loops", li); mi = np.empty(T, np.int32); me.loop_triangles.foreach_get("material_index", mi)
    fn = np.empty(T * 3, np.float32); me.loop_triangles.foreach_get("normal", fn); fn = fn.reshape(-1, 3)
    cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3)[li]
    N = np.linalg.inv(M[:3, :3]).T; cn = cn @ N.T; cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-9)
    if np.linalg.det(M[:3, :3]) < 0:
        vi = vi.reshape(-1, 3)[:, ::-1].ravel(); cn = cn.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)
    for k in set(mi.tolist()):
        src = o.material_slots[min(k, len(o.material_slots) - 1)].material
        if src is None: continue
        if src.name not in mats: mats[src.name] = simple(src)
        sel = np.repeat(mi == k, 3); p = co[vi[sel]]; uvs = np.zeros((len(p), 2), np.float32)
        if mats[src.name][1]:
            sc, R = mats[src.name][1]; q = (p * sc) @ R.T; ax = np.repeat(np.abs(fn[mi == k]).argmax(1), 3)
            uvs = np.where((ax == 0)[:, None], q[:, [1, 2]], np.where((ax == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]]))
        parts.setdefault((g, src.name), []).append((w[vi[sel]], cn[sel], uvs))
    e.to_mesh_clear()
for k, v in sorted(seen.items()): print("GROUP", k, len(v))

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for (g, mn), ps in parts.items():
    v, nn, uv = (np.concatenate([p[i] for p in ps]) for i in range(3))
    me = bpy.data.meshes.new("m"); T = len(v) // 3
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(v)); me.loops.foreach_set("vertex_index", np.arange(len(v), dtype=np.int32))
    me.polygons.add(T); me.polygons.foreach_set("loop_start", np.arange(0, len(v), 3, dtype=np.int32))
    if mats[mn][1]: me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.materials.append(mats[mn][0]); me.update(); me.validate()
    me.normals_split_custom_set(nn.tolist())
    root = bpy.data.objects.get(g) or bpy.data.objects.new(g, None)
    if root.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(root)
    o = bpy.data.objects.new(f"{g}_{mn}", me); o.parent = root; bpy.context.scene.collection.objects.link(o)
print("TRIS", sum(len(p[0]) for ps in parts.values() for p in ps) // 3, "MESHES", len(parts))
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "..", "flat.glb"), export_format="GLB", export_image_format="WEBP", export_image_quality=75,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
                          export_draco_normal_quantization=8, export_draco_texcoord_quantization=12, export_lights=False, export_cameras=False)
