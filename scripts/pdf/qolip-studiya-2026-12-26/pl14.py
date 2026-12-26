import sys,json,math; sys.path.insert(0,'.')
import bpy,bmesh; from mathutils import Vector
R='/home/claude/spsplast/'
src=open(R+'scripts/pdf/fasad-2026-12-07/blender_qolip.py').read().split('def fluted')[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.materials.new('SPS_ABS'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.80,.795,.77,1); b.inputs['Roughness'].default_value=.34
exec(src)
import numpy as np
z=np.array(json.load(open(R+'scripts/pdf/fasad-2026-12-07/qolip_profil.json'))['PL-014']['zw']); x=np.linspace(0,400,len(z))
print(len(z),[(round(a),round(c,1)) for a,c in zip(x,z)][::6][-16:])
# soddalashtirish: Douglas-Peucker
def dp(P,e):
    a,b=np.array(P[0]),np.array(P[-1]); d=b-a; L=np.hypot(*d); 
    if len(P)<3: return P
    q=np.array(P); dist=abs(d[0]*(q[:,1]-a[1])-d[1]*(q[:,0]-a[0]))/L; i=int(dist.argmax())
    return P if False else (dp(P[:i+1],e)[:-1]+dp(P[i:],e) if dist[i]>e else [P[0],P[-1]])
pts=dp(list(zip(x,z)),.5); 
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
P=[(0,0),(400,0)]+[(a,c*K) for a,c in reversed(pts)]
print(P)
o=mold('PL014',P,1200)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=160; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.40
c=Vector((.2,.6,.02))
def area(n,loc,e,s):
    l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=s; q=bpy.data.objects.new(n,l); sc.collection.objects.link(q); q.location=c+Vector(loc); q.rotation_euler=(c-q.location).to_track_quat('-Z','Y').to_euler()
area('key',(-1.7,.3,1.3),30,.8); area('fill',(1.4,-1.2,1.4),4,1.2)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=48
co.location=c+Vector((.62,-1.35,1.25)); co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=1800; sc.render.resolution_y=1600; sc.render.filepath='/home/claude/w/qs/pl14.png'; sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=int(sys.argv[2]) if len(sys.argv)>2 else 40; bpy.ops.render.render(write_still=True)
