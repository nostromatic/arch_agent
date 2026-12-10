"""
Non-Destructive SketchCraft -> Blender 5.3 Sync Script.

Safely replaces ONLY the `01_Architecture_FBX` collection from the latest SketchCraft FBX export,
preserving all other collections (Site, Interior Entourage, Lighting, Cameras).

Automatic Interior ArchViz fixes applied on every sync:
1. Removes opaque backing polygons from SketchCraft built-in `Window*` components so daylight enters.
2. Upgrades all imported SketchCraft materials via `material_library.py`.
3. Applies subtle micro-bevels (3-4mm) to cabinetry, walls, and stairs for realistic highlight catch.
4. Optionally auto-generates Cycles Portal lights outside every window opening.

Usage (headless CLI):
  $env:OPTIX_CACHE_PATH = $env:TEMP
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background blender/project.blend --python scripts/sync_sketchcraft.py -- --fbx exports/test_project.fbx --save blender/project.blend
"""

import argparse
import os
import sys
import bmesh
import bpy
import mathutils

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import material_library as matlib

ARCH_COLLECTION_NAME = "01_Architecture_FBX"
PORTAL_COLLECTION_NAME = "04_Window_Portals"


def get_or_create_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target = parent if parent else bpy.context.scene.collection
        target.children.link(col)
    return col


def clear_collection_objects(col):
    objs = list(col.objects)
    for obj in objs:
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if data and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Light):
                bpy.data.lights.remove(data)


def strip_window_opaque_backing(obj):
    """
    SketchCraft's built-in `insert {asset: "window"}` exports with 2 large opaque triangles
    sealing the back of the window box. Strip any non-Glass polygon whose area >= 0.45 * glass_area
    so natural daylight and exterior views pass cleanly through the glass.
    """
    if obj.type != "MESH":
        return 0

    glass_indices = {
        i for i, m in enumerate(obj.data.materials) if m and "glass" in m.name.lower()
    }
    if not glass_indices:
        return 0

    glass_areas = [p.area for p in obj.data.polygons if p.material_index in glass_indices]
    if not glass_areas:
        return 0
    threshold = max(glass_areas) * 0.55

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    to_remove = [
        f for f in bm.faces
        if f.material_index not in glass_indices and f.calc_area() >= threshold
    ]
    removed = len(to_remove)
    if removed:
        bmesh.ops.delete(bm, geom=to_remove, context="FACES")
        bm.to_mesh(obj.data)
        obj.data.update()
    bm.free()
    return removed


def generate_world_meter_uvs(obj):
    """
    Generate a clean, distortion-free 1:1 world-meter Triplanar UV map ('UVMap') on SketchCraft
    FBX meshes (which export with 0 UV layers).
    CRITICAL for photorealism: Cycles ShaderNodeNormalMap REQUIRES a valid tangent-space UV map!
    Without UVs, 4K Poly Haven normal maps silently fail and surfaces render flat/plastic.

    Convention (1.0 UV unit = 1.0 real-world meter):
      - Horizontal faces (|nz| >= |nx|,|ny|): U = world_x, V = world_y
      - X-facing vertical faces (|nx| >= |ny|): U = world_y, V = world_z
      - Y-facing vertical faces: U = world_x, V = world_z
    """
    if obj.type != "MESH" or not obj.data.polygons:
        return
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    mw = obj.matrix_world
    nmat = mw.to_3x3()

    for face in bm.faces:
        wn = (nmat @ face.normal).normalized()
        ax, ay, az = abs(wn.x), abs(wn.y), abs(wn.z)
        if az >= ax and az >= ay:
            mode = 0  # horizontal (floor, ceiling, countertop)
        elif ax >= ay:
            mode = 1  # X-facing wall / kitchen cabinet doors
        else:
            mode = 2  # Y-facing wall / island front/back
        for loop in face.loops:
            wp = mw @ loop.vert.co
            if mode == 0:
                loop[uv_layer].uv = (wp.x, wp.y)
            elif mode == 1:
                loop[uv_layer].uv = (wp.y, wp.z)
            else:
                loop[uv_layer].uv = (wp.x, wp.z)

    bm.to_mesh(mesh)
    mesh.update()
    bm.free()


def add_subtle_arch_bevel(obj):
    """Add size-appropriate architectural edge micro-bevels so sharp CAD edges catch realistic highlights."""
    if obj.type != "MESH":
        return
    name_l = obj.name.lower()
    if any(k in name_l for k in ("window", "driveway", "front walk", "roof", "drain", "burner")):
        return
    if any(k in name_l for k in ("pull", "handle", "faucet", "knob", "slat", "espresso", "baffle", "tray", "strip")):
        width = 0.0012
    else:
        width = 0.0025
    mod = obj.modifiers.new(name="ArchBevel", type="BEVEL")
    mod.width = width
    mod.segments = 2
    mod.limit_method = "ANGLE"
    mod.angle_limit = 0.523599  # 30 degrees
    mod.harden_normals = False


def rebuild_window_portals(arch_col):
    """Place Cycles Portal Area lights on the exterior side of every Window* mesh."""
    portal_col = get_or_create_collection(PORTAL_COLLECTION_NAME)
    clear_collection_objects(portal_col)

    created = 0
    for obj in arch_col.objects:
        if obj.type != "MESH" or not obj.name.lower().startswith("window"):
            continue
        # Compute world bounding box
        corners = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
        mn = mathutils.Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
        mx = mathutils.Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
        size = mx - mn
        center = (mn + mx) * 0.5

        # Determine thin axis (window normal)
        ldata = bpy.data.lights.new(name=f"Portal_{obj.name}", type="AREA")
        ldata.shape = "RECTANGLE"
        if hasattr(ldata, "cycles") and hasattr(ldata.cycles, "is_portal"):
            ldata.cycles.is_portal = True
        lobj = bpy.data.objects.new(name=f"Portal_{obj.name}", object_data=ldata)

        if size.x < size.y:
            # East or West facing window (normal along X)
            ldata.size = size.y
            ldata.size_y = size.z
            # Offset slightly outside toward exterior (+X if x > 3.5 else -X)
            sign = 1.0 if center.x > 3.35 else -1.0
            lobj.location = (center.x + sign * 0.12, center.y, center.z)
            # Point light inward (-sign, 0, 0)
            inward = mathutils.Vector((-sign, 0.0, 0.0))
            lobj.rotation_euler = inward.to_track_quat("-Z", "Y").to_euler()
        else:
            # North or South facing window (normal along Y)
            ldata.size = size.x
            ldata.size_y = size.z
            sign = 1.0 if center.y > 7.0 else -1.0
            lobj.location = (center.x, center.y + sign * 0.12, center.z)
            inward = mathutils.Vector((0.0, -sign, 0.0))
            lobj.rotation_euler = inward.to_track_quat("-Z", "Y").to_euler()

        portal_col.objects.link(lobj)
        created += 1
    return created


def sync_fbx(fbx_path, rebuild_portals=True):
    fbx_path = os.path.abspath(fbx_path)
    if not os.path.exists(fbx_path):
        raise FileNotFoundError(f"FBX not found: {fbx_path}")

    arch_col = get_or_create_collection(ARCH_COLLECTION_NAME)
    clear_collection_objects(arch_col)

    before_objs = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    imported = [o for o in bpy.data.objects if o not in before_objs]

    # Move imported objects exclusively into 01_Architecture_FBX
    for obj in imported:
        for col in list(obj.users_collection):
            col.objects.unlink(obj)
        arch_col.objects.link(obj)

    # Heal built-in SketchCraft Window opaque backings, generate real 1m world UVs, & add micro-bevels
    stripped_faces = 0
    for obj in imported:
        if obj.name.lower().startswith("window"):
            stripped_faces += strip_window_opaque_backing(obj)
        generate_world_meter_uvs(obj)
        add_subtle_arch_bevel(obj)

    # Upgrade all imported materials via material_library
    seen_mats = set()
    for obj in imported:
        if obj.type == "MESH":
            for m in obj.data.materials:
                if m and m.name not in seen_mats:
                    matlib.upgrade_material_in_place(m)
                    seen_mats.add(m.name)

    # Apply smart role-based overrides for legacy hex-only objects (Foundation, Second floor, Counters, Windows)
    matlib.apply_object_material_overrides(arch_col)

    portals = rebuild_window_portals(arch_col) if rebuild_portals else 0

    print(
        f"[sync_sketchcraft] Synced {len(imported)} objects from {os.path.basename(fbx_path)} "
        f"| Stripped {stripped_faces} opaque window backing faces | Upgraded {len(seen_mats)} materials "
        f"| Portals: {portals}"
    )
    return imported


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--fbx", default="exports/test_project.fbx")
    p.add_argument("--save", default="")
    p.add_argument("--no-portals", action="store_true")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    sync_fbx(args.fbx, rebuild_portals=not args.no_portals)
    if args.save:
        os.makedirs(os.path.dirname(os.path.abspath(args.save)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save))
        print(f"[sync_sketchcraft] Saved: {os.path.abspath(args.save)}")
