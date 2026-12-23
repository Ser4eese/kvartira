"""Вся квартира сразу: файл для просмотра и план сверху. Запуск — см. common.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["FLAT"] = "1"
import common
from common import *

real, common.finish = common.finish, lambda *a, **k: None
import living, bedroom, hall, bath  # noqa: E402,F401

if VIEW != "none":  # снимаем потолок и всё, что на нём
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type == "MESH" and ((o.data.materials and o.data.materials[0] == CEIL) or (o.location.z > 2.45 and o.dimensions.z < .16)):
            o.hide_render = True
        if o.type == "LIGHT" and o.data.type == "AREA" and o.location.z > 2.4:
            o.data.energy *= .3
real("flat", {"top": ((3.25, 4.65, 14), (3.25, 4.65, 0), 12.4)}, (3.25, 4.65), (-.6, .3), alpha=True)
