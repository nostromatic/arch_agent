"""
Configurable Cycles Interior Render Script (Blender 5.x).

Automatically selects the fastest available Cycles compute backend in priority order:
  OPTIX (NVIDIA RTX) -> CUDA -> HIP (AMD) -> ONEAPI (Intel) -> METAL (Apple Silicon) -> CPU
and enables OpenImageDenoise (RGB_ALBEDO_NORMAL + ACCURATE) so fine 4K wood, plaster,
and textile micro-detail are preserved cleanly.

Usage (headless CLI):
  Windows PowerShell:
    $env:OPTIX_CACHE_PATH = $env:TEMP
    & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background blender/scene.blend --python scripts/render_interior.py -- --camera Cam_Hero --samples 128 --width 1600 --height 1066 --out renders/hero.png

  macOS / Linux:
    OPTIX_CACHE_PATH=/tmp blender --background blender/scene.blend --python scripts/render_interior.py -- --camera Cam_Hero --samples 128 --width 1600 --height 1066 --out renders/hero.png
"""

import argparse
import os
import sys
import bpy


def configure_cycles_device(scene, force_cpu=False):
    """Auto-detect the best Cycles compute backend (OPTIX -> CUDA -> HIP -> ONEAPI -> METAL -> CPU)."""
    scene.render.engine = "CYCLES"
    if force_cpu:
        scene.cycles.device = "CPU"
        return "CPU", ["CPU"]

    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
        except Exception:
            continue
        matched = []
        for d in prefs.devices:
            use_it = (d.type == backend)
            d.use = use_it
            if use_it:
                matched.append(d.name)
        if matched:
            scene.cycles.device = "GPU"
            return backend, matched

    prefs.compute_device_type = "NONE"
    scene.cycles.device = "CPU"
    return "CPU", ["CPU"]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description="Render an architectural interior camera with Blender Cycles.")
    p.add_argument("--camera", default="", help="Camera object name (defaults to active scene camera)")
    p.add_argument("--samples", type=int, default=128, help="Cycles path-tracing samples (default: 128)")
    p.add_argument("--width", type=int, default=1500, help="Output width in pixels (default: 1500)")
    p.add_argument("--height", type=int, default=1000, help="Output height in pixels (default: 1000)")
    p.add_argument("--exposure", type=float, default=None, help="Optional AgX exposure override")
    p.add_argument("--cpu", action="store_true", help="Force CPU rendering even if a GPU is available")
    p.add_argument("--out", default="renders/render.png", help="Output PNG path")
    return p.parse_args(argv)


def main():
    args = parse_args()
    scene = bpy.context.scene

    if args.camera:
        cam = bpy.data.objects.get(args.camera)
        if cam is None or cam.type != "CAMERA":
            cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
            raise ValueError(f"Camera '{args.camera}' not found. Available: {cams}")
        scene.camera = cam
    elif scene.camera is None:
        cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
        if not cams:
            raise ValueError("No camera found in scene.")
        scene.camera = cams[0]

    backend, devices = configure_cycles_device(scene, force_cpu=args.cpu)
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    if hasattr(scene.cycles, "denoising_input_passes"):
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(scene.cycles, "denoising_prefilter"):
        scene.cycles.denoising_prefilter = "ACCURATE"
    if hasattr(scene.cycles, "denoising_use_gpu"):
        scene.cycles.denoising_use_gpu = (backend != "CPU")

    print(f"[render_interior] Backend: {backend} {devices} | Denoiser: {scene.cycles.denoiser}")

    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    if args.exposure is not None:
        scene.view_settings.exposure = args.exposure

    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(
        f"[render_interior] Rendered {scene.camera.name} "
        f"({args.width}x{args.height}, {args.samples} spp) -> {out_path}"
    )


if __name__ == "__main__":
    main()
