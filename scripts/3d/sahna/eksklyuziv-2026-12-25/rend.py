import bpy,numpy as np,sys,cv2,time
from mathutils import Matrix
SC=float(sys.argv[1]);SMP=int(sys.argv[2]);OUT=sys.argv[3]
u=.1  # 1 mm = .1 bl. birlik
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
half=147.;leg=50.;dg=half*2-leg   # x+y=dg diagonal
def mesh(name,V,F,mat,smooth=True):
    m=bpy.data.meshes.new(name);V=np.asarray(V,np.float32);F=np.asarray(F,np.int32)
    m.vertices.add(len(V));m.vertices.foreach_set('co',(V*u).ravel());m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel())
    m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(len(F))*4);m.polygons.foreach_set('loop_total',np.full(len(F),4))
    m.update(calc_edges=True);m.polygons.foreach_set('use_smooth',np.full(len(F),smooth));m.materials.append(mat);o=bpy.data.objects.new(name,m);S.collection.objects.link(o);return o
mat=bpy.data.materials.new('pp');mat.use_nodes=True;nt=mat.node_tree;b=nt.nodes.get('Principled BSDF')
b.inputs['Base Color'].default_value=(.016,.0165,.018,1);b.inputs['Roughness'].default_value=.36;b.inputs['Specular IOR Level'].default_value=.5
ns=nt.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=9;ns.inputs['Detail'].default_value=3
bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.05;bp.inputs['Distance'].default_value=.02;nt.links.new(ns.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
# tub
H=np.load('floor.npy').astype(np.float32);st=2 if SC>=1 else 3;H=H[::st,::st];n=H.shape[0]
ax=np.linspace(-150,150,n,dtype=np.float32);X,Y=np.meshgrid(ax,-ax)
D=np.maximum(np.maximum(np.abs(X),np.abs(Y))-half,(np.abs(X)+np.abs(Y)-dg)/np.sqrt(2))
r=1.6;dd=np.clip(D+r,0,None);Zz=H+np.where(D>-r,np.minimum(dd*dd/(4*r)+0*dd,99),0);Zz=np.where(D>r,D,Zz)
idx=np.arange(n*n).reshape(n,n);ok=(D<3.2);q=ok[:-1,:-1]&ok[1:,:-1]&ok[:-1,1:]&ok[1:,1:]
F=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1)[q]
mesh('tub',np.stack([X,Y,Zz],-1).reshape(-1,3),F,mat)
# devor+gardish profili (d tashqariga, z)
pr=[(2.3,2.3)];pr+=[(2.9,5)]
pr+=[(2.9+(3.6)*(k/14),5+31.5*(k/14)) for k in range(1,15)]
R=1.5;pr+=[(6.5+R-R*np.cos(a),36.5+R*np.sin(a)) for a in np.linspace(0,np.pi/2,8)[1:]]
pr+=[(12,38),(20,38)];pr+=[(20+1.2*np.sin(a),36.8+1.2*np.cos(a)) for a in np.linspace(0,np.pi/2,6)[1:]];pr+=[(21.2,34.5),(19.6,34.4),(9,34.2),(6,4),(4,-2)]
def ring(d,m=48):
    a=half+d;l=leg+d*(2-np.sqrt(2));rc=1.2+max(d,0)*.12   # burchak yumaloqligi
    V=[(a-l,a),(a,a-l),(a,-a+l),(a-l,-a),(-a+l,-a),(-a,-a+l),(-a,a-l),(-a+l,a)];o=[]
    for i in range(8):
        A,B,C=map(np.array,(V[i-1],V[i],V[(i+1)%8]));e1=(A-B)/np.linalg.norm(A-B);e2=(C-B)/np.linalg.norm(C-B);t=rc*np.tan(np.pi/8)*1.
        for s in np.linspace(0,1,9): o.append((1-s)**2*(B+e1*t)+2*s*(1-s)*B+s*s*(B+e2*t))
    return np.array(o)
rs=[ring(d) for d,z in pr];K=len(rs[0]);V=np.vstack([np.c_[q,np.full(K,z)] for q,(d,z) in zip(rs,pr)]);F=[]
for i in range(len(pr)-1):
    for j in range(K): F.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
o=mesh('devor',V,F,mat);md=o.modifiers.new('e','EDGE_SPLIT');md.split_angle=.6
# itargich izlari (8 ta)
a=half+13.5;l=leg+13.5*(2-np.sqrt(2))
for x,y in[(s*(a-l+1),t*a) for s in(1,-1) for t in(1,-1)]+[(s*a,t*(a-l+1)) for s in(1,-1) for t in(1,-1)]:
    m=64;th=np.arange(m)*2*np.pi/m;V=[];F=[]
    for rr,z in((4.3,38.0),(4.15,38.22),(3.95,38.22),(3.8,38.0)): V+= [(x+rr*np.cos(q),y+rr*np.sin(q),z) for q in th]
    for i in range(3): F+=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for j in range(m)]
    mesh('iz',V,F,mat)
# kamera
c=np.load('cam.npz');Rm=c['R'];t=c['t'].ravel();f=float(c['f'])
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
W=1700;Hh=1023;cam.sensor_width=36;cam.lens=f/W*36;cam.clip_end=10000
Rcv=np.diag([1,-1,-1.])@Rm;pos=-Rm.T@t
M=np.eye(4);M[:3,:3]=Rcv.T;M[:3,3]=(pos+np.array([0,0,38]))*u;co.matrix_world=Matrix(M.tolist())
S.render.resolution_x=int(W*SC);S.render.resolution_y=int(Hh*SC);S.render.resolution_percentage=100
S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x=0;S.render.border_max_x=.66;S.render.border_min_y=0;S.render.border_max_y=1
# yorug'lik
def area(p,tg,sx,sy,e):
    L=bpy.data.lights.new('a','AREA');L.shape='RECTANGLE';L.size=sx*u;L.size_y=sy*u;L.energy=e;o=bpy.data.objects.new('a',L);S.collection.objects.link(o)
    from mathutils import Vector
    o.location=Vector(p)*u;o.rotation_euler=(Vector(tg)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
import json
cfg=json.load(open('light.json'))
for A in cfg['area']: area(*A)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background')
if bg is None: bg=w.node_tree.nodes.new('ShaderNodeBackground');ow=w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(bg.outputs[0],ow.inputs[0])
bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=cfg['world']
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SMP;S.cycles.use_denoising=True;S.cycles.max_bounces=6
S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.exposure=cfg.get('exp',0)
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=OUT
T=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-T)
