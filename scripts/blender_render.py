"""Production Blender render helper for SYNA.

Uses Eevee Next with real material shading, temporal anti-aliasing and
animation rendering. Workbench is intentionally not used: it is a modelling
preview renderer and flattens the lighting/material response.
"""
import argparse
import os
import sys

def arguments():
    argv=sys.argv
    argv=argv[argv.index("--")+1:] if "--" in argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--animation",action="store_true")
    p.add_argument("--frame",type=int)
    p.add_argument("--samples",type=int,default=64)
    p.add_argument("--resolution",type=int,default=100)
    p.add_argument("--strip-text-objects",action="store_true",help="Remove scene-embedded FONT objects so editorial typography stays in the 2D composition layer.")
    return p.parse_args(argv)

def main():
    import bpy
    a=arguments()
    if not os.path.isfile(a.input):
        raise SystemExit("Input .blend file not found: "+a.input)
    if a.samples<1:
        raise SystemExit("--samples must be at least 1")
    if not 1<=a.resolution<=100:
        raise SystemExit("--resolution must be between 1 and 100")
    out=os.path.abspath(a.output)
    os.makedirs(os.path.dirname(out),exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    s=bpy.context.scene
    if a.strip_text_objects:
        removed = 0
        for obj in list(bpy.data.objects):
            if obj.type == "FONT":
                bpy.data.objects.remove(obj, do_unlink=True)
                removed += 1
        print("SYNA_STRIPPED_TEXT_OBJECTS", removed)
    # Select the best physically shaded Eevee engine supported by this Blender build.
    available={item.identifier for item in s.bl_rna.properties["render"].fixed_type.properties["engine"].enum_items}
    if "BLENDER_EEVEE_NEXT" in available:
        s.render.engine="BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available:
        s.render.engine="BLENDER_EEVEE"
    else:
        s.render.engine="CYCLES"
    if hasattr(s,"eevee"):
        if hasattr(s.eevee,"taa_render_samples"):
            s.eevee.taa_render_samples=a.samples
        if hasattr(s.eevee,"taa_samples"):
            s.eevee.taa_samples=a.samples
    s.render.resolution_percentage=a.resolution
    s.render.image_settings.color_mode="RGB"
    s.render.image_settings.color_depth="8"
    s.view_settings.view_transform="AgX"
    s.render.image_settings.file_format="PNG"
    s.render.film_transparent=False
    s.render.use_file_extension=True
    # Keep color management deterministic across hosted workers.
    s.render.image_settings.compression=15
    if a.animation:
        s.render.image_settings.file_format="FFMPEG"
        s.render.ffmpeg.format="MPEG4"
        s.render.ffmpeg.codec="H264"
        s.render.ffmpeg.constant_rate_factor="HIGH"
        s.render.ffmpeg.ffmpeg_preset="GOOD"
        s.render.filepath=out
        bpy.ops.render.render(animation=True)
    else:
        if a.frame is not None:
            s.frame_set(a.frame)
        if not out.lower().endswith(".png"):
            out+=".png"
        s.render.filepath=out
        bpy.ops.render.render(write_still=True)
    print("SYNA_BLENDER_RENDER_OK",out,"engine",s.render.engine,"samples",a.samples)

if __name__=="__main__":
    main()
