"""Скачивает бесплатные (CC0) текстуры, модели и небо с Poly Haven в render/assets."""
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
TEX = ["laminate_floor_02", "laminate_floor_03", "plank_flooring_04", "oak_veneer_01", "oak_veneer_03", "rough_linen", "wool_boucle", "poly_wool_herringbone"]
MODELS = ["potted_plant_02", "ceramic_vase_01", "throw_pillows_01"]
HDRIS = ["kloofendal_48d_partly_cloudy_puresky"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read()


def safe(rel):
    p = os.path.realpath(os.path.join(OUT, rel))
    if not p.startswith(os.path.realpath(OUT) + os.sep):
        raise ValueError(rel)
    return p


def jobs(name, kind):
    key = {"hdri": "hdri", "tex": "Diffuse", "model": "gltf"}[kind]
    for attempt in range(4):  # API под нагрузкой иногда отвечает не тем
        f = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
        if key in f:
            break
        time.sleep(1 + attempt)
    else:
        raise RuntimeError(f"{name}: нет {key}, пришло {str(f)[:200]}")
    if kind == "hdri":
        return [(f["hdri"]["2k"]["hdr"]["url"], f"{name}/{name}.hdr")]
    if kind == "tex":
        return [(f[m]["2k"]["jpg"]["url"], f"{name}/{m}.jpg") for m in ("Diffuse", "Rough", "nor_gl") if m in f]
    g = f["gltf"]["1k"]["gltf"]
    return [(g["url"], f"{name}/{name}.gltf")] + [(v["url"], f"{name}/{k}") for k, v in g["include"].items()]


def save(job):
    url, rel = job
    p = safe(rel)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        data = get(url)
        with open(p, "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    items = [(n, "tex") for n in TEX] + [(n, "model") for n in MODELS] + [(n, "hdri") for n in HDRIS]
    with ThreadPoolExecutor(8) as ex:
        todo = [j for js in ex.map(lambda a: jobs(*a), items) for j in js]
        list(ex.map(save, todo))
    print(len(todo), "files")
