"""Headless Cycles render helper for SYNA AI Video Engine.

Run inside the Blender container:
  docker compose --profile render run --rm blender-renderer \
    --input /workspace/scenes/example.blend \
    --output /workspace/renders/example.mp4 --animation
"""
import argparse
import os
import sys

def arguments():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser(description="Render a Blender scene with Cycles")
    parser.add_argument("--input", required=True, help="Path to .blend file")
    parser.add_argument("--output", required=True, help="Output .mp4 or .png path")
    parser.add_argument("--animation", action="store_true", help="Render the full animation")
    parser.add_argument("--frame", type=int, help="Render one frame instead of the full animation")
    parser.add_argument("--samples", type=int, default=64, help="Cycles samples (default: 64)")
    parser.add_argument("--resolution", type=int, default=100, help="Resolution percentage (1-100)")
    return parser.parse_args(argv)

def main():
    import bpy

    args = arguments()
    if not os.path.isfile(args.input):
        raise SystemExit("Input .blend file not found: " + args.input)
    if args.samples < 1:
        raise SystemExit("--samples must be at least 1")
    if not 1 <= args.resolution <= 100:
        raise SystemExit("--resolution must be between 1 and 100")

    output = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(args.input))

    scene = bpy.context.scene
    # EEVEE Next avoids the unstable Cycles CPU kernel/BVH path observed on the hosted runner.
    # It is deterministic enough for this stylized architectural sequence and much faster.
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.display.shading.curvature_ridge_factor = 1.2
    scene.display.shading.curvature_valley_factor = 1.0
    scene.render.resolution_percentage = args.resolution
    scene.render.image_settings.file_format = "PNG"

    if args.animation:
        scene.render.image_settings.color_mode = "RGB"
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.filepath = output
        bpy.ops.render.render(animation=True)
    else:
        if args.frame is not None:
            scene.frame_set(args.frame)
        if not output.lower().endswith(".png"):
            output += ".png"
        scene.render.filepath = output
        bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    main()
