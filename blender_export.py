"""Blender background worker. Run via apartment.py."""

from pathlib import Path

import bpy

dest = Path(__file__).resolve().parent / "build"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(dest / "model.obj"), forward_axis="Y", up_axis="Z")
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
for obj in list(scene.objects):
    category, element, material = obj.name.split("__")
    parent = bpy.data.collections.get(category) or bpy.data.collections.new(category)
    if category not in scene.collection.children:
        scene.collection.children.link(parent)
    key = category + "__" + element
    child = bpy.data.collections.get(key) or bpy.data.collections.new(key)
    if key not in parent.children:
        parent.children.link(child)
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    child.objects.link(obj)
    obj.hide_set(category in ("Rooms", "Ceiling"))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(dest / "apartment.blend"))
for obj in scene.objects:
    obj.hide_set(False)
bpy.ops.export_scene.fbx(
    filepath=str(dest / "model.fbx"), object_types={"MESH"}, use_selection=False
)
