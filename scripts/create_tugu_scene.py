"""Procedurally build a cinematic, stylized Yogyakarta Tugu scene for Blender.
Run: blender --background --python scripts/create_tugu_scene.py -- --output renders/tugu.blend
"""
import bpy, math, random, os, sys
from mathutils import Vector

def args():
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--output",default="renders/tugu.blend")
    return p.parse_args(a)

def mat(name,color,metal=0.0,rough=.5, emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links
    bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metal; bs.inputs["Roughness"].default_value=rough
    # Procedural micro-surface response: avoids the plastic/flat appearance of plain diffuse blocks.
    if "stone" in name.lower() or "asphalt" in name.lower():
        noise=nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=7.5
        noise.inputs["Detail"].default_value=5.0; noise.inputs["Roughness"].default_value=.72
        noise.inputs["Distortion"].default_value=.18
        bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.22
        bump.inputs["Distance"].default_value=.065 if "stone" in name.lower() else .035
        links.new(noise.outputs["Fac"],bump.inputs["Height"])
        links.new(bump.outputs["Normal"],bs.inputs["Normal"])
        ramp=nodes.new("ShaderNodeValToRGB")
        if "stone" in name.lower():
            ramp.color_ramp.elements[0].position=.18
            ramp.color_ramp.elements[0].color=(.31,.27,.20,1)
            ramp.color_ramp.elements[1].position=.82
            ramp.color_ramp.elements[1].color=(.82,.76,.63,1)
        else:
            ramp.color_ramp.elements[0].color=(.006,.009,.014,1)
            ramp.color_ramp.elements[1].color=(.065,.085,.105,1)
        links.new(noise.outputs["Fac"],ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"],bs.inputs["Base Color"])
    if emission:
        bs.inputs["Emission Color"].default_value=(*color,1); bs.inputs["Emission Strength"].default_value=emission
    return m

def cube(name,loc,scale,material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name
    o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Soft architectural edges","BEVEL"); mod.width=bevel; mod.segments=3
    return o

def cyl(name,loc,radius,depth,material,vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

def key(obj,frame,loc):
    obj.location=loc; obj.keyframe_insert(data_path="location",frame=frame)

def main():
    a=args(); random.seed(19); bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    # Palette
    asphalt=mat("Rain soaked asphalt",(0.018,.035,.055),.72,.18)
    stone=mat("Warm ivory Tugu stone",(.72,.67,.52),.02,.78)
    dark=mat("Midnight architecture",(.018,.045,.075),.35,.38)
    glass=mat("Blue glass",(.025,.15,.22),.65,.12)
    gold=mat("Mission amber",(.95,.42,.055),.45,.24,2.0)
    cyan=mat("HUD cyan",(.02,.65,.85),.25,.22,2.5)
    white=mat("Text white",(.8,.92,1),.05,.35,1.0)
    # Wet ground and road markings
    cube("Wet city plaza",(0,0,-.35),(90,90,.5),asphalt)
    for y in [-7,7]:
        cube("Road lane",(0,y,-.08),(80,.12,.025),gold)
    # Tugu Yogyakarta landmark: tiered pedestal and tapered central shaft
    cyl("Tugu lower plinth",(0,0,.05),3.0,.45,stone)
    cyl("Tugu upper plinth",(0,0,.38),2.35,.25,stone)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.65, radius2=.78, depth=3.1, location=(0,0,2.05))
    bpy.context.object.name="Tugu tapered body"; bpy.context.object.data.materials.append(stone)
    cyl("Tugu neck",(0,0,3.8),.8,.38,stone,8)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.85,radius2=.12,depth=1.45,location=(0,0,4.7))
    bpy.context.object.name="Tugu crown"; bpy.context.object.data.materials.append(stone)
    cyl("Tugu top finial",(0,0,5.55),.12,.55,gold,12)
    # Architectural detailing: carved plinth courses, stepped crown, inset panels and uplights.
    for z,r in [(0.18,2.82),(0.48,2.58),(0.92,2.12),(3.55,1.08),(3.82,.94)]:
        cyl("Tugu carved stone course",(0,0,z),r,.10,stone,8)
    cyl("Crown collar",(0,0,4.05),.82,.22,stone,8)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.86,radius2=.16,depth=1.0,location=(0,0,4.65))
    bpy.context.object.name="Tugu stepped crown"; bpy.context.object.data.materials.append(stone)
    cyl("Crown gold detail",(0,0,5.18),.20,.08,gold,16)
    for i in range(8):
        ang=i*math.tau/8
        x,y=1.15*math.cos(ang),1.15*math.sin(ang)
        panel=cube("Inset vertical stone panel",(x,y,2.15),(.08,.18,1.5),dark,.025)
        panel.rotation_euler[2]=ang
        bpy.ops.object.light_add(type="POINT",location=(x*1.3,y*1.3,.8))
        lamp=bpy.context.object; lamp.name="Warm Tugu uplight"; lamp.data.energy=75
        lamp.data.color=(1,.48,.2); lamp.data.shadow_soft_size=.8
    # Foreground wet-street reflections and warm street lamps.
    for i in range(22):
        x=random.uniform(-16,16); y=random.uniform(-17,-7)
        cube("Wet pavement reflection",(x,y,-.075),(random.uniform(.4,2.2),.12,.012),glass,.035)
    for x in (-6,6):
        cyl("Street lamp post",(x,-4,2.0),.055,4.0,dark,16)
        cube("Street lamp glow",(x,-4,4.0),(.38,.32,.12),gold,.05)
    # Surrounding city blocks, windows and glowing signs
    for i in range(18):
        x=random.choice([-1,1])*random.uniform(8,34); y=random.uniform(-25,28)
        h=random.uniform(5,19); w=random.uniform(3,7); d=random.uniform(3,8)
        b=cube("Yogyakarta night building",(x,y,h/2-.1),(w,d,h),dark,.15)
        for z in range(2,int(h),3):
            for side in [-1,1]:
                cube("Lit window",(x+side*(w/2+.015),y,z),(0.035,d*.58,.7),glass)
    # Angkringan stall on right foreground
    cube("Angkringan counter",(7,-5,1.0),(4,1.2,1.8),dark,.12)
    cube("Angkringan canopy",(7,-5,2.25),(4.8,2.2,.22),gold,.08)
    for x in [5.2,8.8]:
        cube("Stall leg",(x,-5,.7),(.12,.12,1.4),stone)
    # Rain streaks, animated
    rainmat=mat("Rain streaks",(.25,.55,.7),.15,.1,1.3)
    for i in range(140):
        x=random.uniform(-28,28); y=random.uniform(-25,25); z=random.uniform(2,30)
        drop=cube("Rain streak",(x,y,z),(.018,.018,random.uniform(.18,.48)),rainmat)
        drop.rotation_euler[0]=.12
        key(drop,1,(x,y,z+3)); key(drop,360,(x-.8,y,z-22))
    # Camera move: aerial push-in and gentle descent
    bpy.ops.object.camera_add(location=(17,-30,18)); cam=bpy.context.object; bpy.context.scene.camera=cam
    def look(frame,loc,target):
        cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame)
    look(1,(17,-30,18),(0,0,2)); look(120,(8,-19,11),(0,0,2)); look(240,(4,-12,7),(0,0,2)); look(360,(2,-10,6),(0,0,2))
    cam.data.lens=38
    # Lighting
    bpy.ops.object.light_add(type="AREA",location=(1,-5,18)); keylight=bpy.context.object; keylight.data.energy=2400; keylight.data.shape="DISK"; keylight.data.size=18
    bpy.ops.object.light_add(type="AREA",location=(-12,8,10)); fill=bpy.context.object; fill.data.energy=1700; fill.data.color=(.05,.35,1); fill.data.size=14
    bpy.ops.object.light_add(type="AREA",location=(9,5,8)); rim=bpy.context.object; rim.data.energy=1300; rim.data.color=(1,.25,.06); rim.data.size=10
    # Text plates in scene
    def txt(body,loc,size,material):
        c=bpy.data.curves.new("HUD typography","FONT"); c.body=body; c.size=size; c.extrude=.002
        o=bpy.data.objects.new(body,c); bpy.context.collection.objects.link(o); o.location=loc; o.data.materials.append(material)
        o.rotation_euler=(math.radians(90),0,0); return o
    txt("YOGYAKARTA  /  CENTRAL JAVA",( -9,-7,7.2),.52,cyan)
    txt("MISSION 07  //  SEARCH ZONE",( -9,-7,6.4),.34,white)
    txt("TARGET SIGNAL  :  LOCKED",(4,-7,4.8),.32,gold)
    # Render settings
    s=bpy.context.scene; s.frame_start=1; s.frame_end=360; s.render.fps=24
    s.render.resolution_x=1920; s.render.resolution_y=1080; s.render.resolution_percentage=100
    s.render.engine="CYCLES"; s.cycles.samples=32
    s.world.color=(.012,.018,.035)
    s.view_settings.view_transform="AgX"
    s.render.image_settings.file_format="PNG"
    s.render.filepath="//frames/"
    os.makedirs(os.path.dirname(os.path.abspath(a.output)),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.output))
    print("SAVED_SCENE",os.path.abspath(a.output))
if __name__=="__main__": main()
