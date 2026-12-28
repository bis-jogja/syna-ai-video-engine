"""Create an original FBX character asset for the Rocketbox-compatible FBX loading stage.
This is a procedural stand-in, NOT a Microsoft Rocketbox library model.
"""
import bpy, os
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(name, color, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=metallic
    return m
suit=mat("SYNA explorer suit",(.025,.16,.23),.35); accent=mat("Amber trim",(.95,.38,.05),.55); visor=mat("Visor",(.015,.32,.48),.8)
def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material); return o
def limb(name,a,b,r,material):
    mid=((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2); length=((a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2)**.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=length, location=mid)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); o.rotation_euler[1]=__import__("math").atan2(a[0]-b[0],a[2]-b[2])
uv("Explorer torso",(0,0,1.35),(.38,.24,.58),suit)
uv("Explorer head",(0,0,2.12),(.28,.25,.31),suit)
uv("Explorer visor",(0,-.205,2.14),(.21,.07,.16),visor)
uv("Chest insignia",(0,-.245,1.55),(.11,.035,.12),accent)
for side in [-1,1]:
    limb("Upper arm",(side*.32,0,1.72),(side*.48,0,1.25),.12,suit)
    limb("Forearm",(side*.48,0,1.25),(side*.5,-.02,.92),.095,accent)
    uv("Glove",(side*.5,-.02,.88),(.11,.11,.12),suit)
    limb("Thigh",(side*.17,0,.95),(side*.19,0,.48),.15,suit)
    limb("Shin",(side*.19,0,.48),(side*.2,-.04,.12),.11,suit)
    uv("Boot",(side*.2,-.1,.1),(.14,.25,.11),accent)
out=os.path.abspath("assets/rocketbox-compatible-explorer.fbx"); os.makedirs(os.path.dirname(out),exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, add_leaf_bones=False, bake_anim=False)
print("FBX_AVATAR_EXPORTED",out)
