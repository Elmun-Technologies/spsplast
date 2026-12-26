# Muqova relyefi — tepadan (ortografik) render, 307x220 mm (5 mm zaxira bilan). python3 cover3d.py <i> <out.png> <smp> <px/mm>
import bpy,sys,numpy as np,cv2,math,time
from mathutils import Vector
import spine as SP
i=int(sys.argv[1]); out=sys.argv[2]; smp=int(sys.argv[3]); PX=float(sys.argv[4]); REL={1:.95,2:.85,3:.8,4:.8}[i]
h=np.load('a/hmf.npz')[f'p{i}'].astype(np.float32); h=cv2.GaussianBlur(h,(0,0),{3:1.0}.get(i,.8)); h=h*REL; ny,nx=h.shape
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; mm=.001
x=np.linspace(-5,302,nx); y=np.linspace(215,-5,ny); X,Y=np.meshgrid(x,y); V=(np.stack([X,Y,h],-1).reshape(-1,3)*mm).astype(np.float32); ix=np.arange(nx*ny).reshape(ny,nx); F=np.stack([ix[1:,:-1],ix[1:,1:],ix[:-1,1:],ix[:-1,:-1]],-1).reshape(-1,4).astype(np.int32)
me=bpy.data.meshes.new('m'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
o=bpy.data.objects.new('m',me); S.collection.objects.link(o); m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; bg=SP.SB['A'][i]
l=lambda k:((int(bg[k:k+2],16)/255+.055)/1.055)**2.4; b.inputs['Base Color'].default_value=(l(1),l(3),l(5),1); b.inputs['Roughness'].default_value={1:.5}.get(i,.52); b.inputs['Specular IOR Level'].default_value={1:.45}.get(i,.3); me.materials.append(m)
def sun(d,p,a):
    q=bpy.data.lights.new('s','SUN'); q.energy=p; q.angle=math.radians(a); k=bpy.data.objects.new('s',q); S.collection.objects.link(k); k.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
sun((-1,.75,.72),3.0,3.0); w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; n=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground'); 
if not t.nodes.get('World Output'): t.links.new(n.outputs[0],t.nodes.new('ShaderNodeOutputWorld').inputs[0])
n.inputs[0].default_value=(1,1,1,1); n.inputs[1].default_value=.45
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=.307; c.clip_start=.001; k=bpy.data.objects.new('c',c); k.location=(.1485,.105,.2); S.collection.objects.link(k); S.camera=k
S.render.engine='CYCLES'; S.cycles.samples=smp; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.render.resolution_x=round(307*PX); S.render.resolution_y=round(220*PX); S.view_settings.view_transform='Raw'; S.render.image_settings.file_format='OPEN_EXR' if out.endswith('exr') else 'PNG'; S.render.image_settings.color_depth='16'; S.render.use_border=True; S.render.use_crop_to_border=False; S.render.border_min_x=0; S.render.border_max_x=1; S.render.border_min_y=0; S.render.border_max_y=1; S.render.filepath=out; tt=time.time(); bpy.ops.render.render(write_still=True); print('sek',round(time.time()-tt))
