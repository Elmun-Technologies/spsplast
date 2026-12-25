import bpy,sys,json,math,numpy as np,cv2,os,time
from mathutils import Vector,Euler
CON,SHOT,OUT=sys.argv[1:4]; O=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; mm=.001; AD='/home/claude/w/cov/art/'
hexc=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))
def mat(n,col=None,img=None,rough=.45,spec=.4,coat=0,bump=None,bs=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.25
    if img:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); i.interpolation='Cubic'; i.extension='EXTEND'; t.links.new(i.outputs[0],b.inputs['Base Color'])
    elif col: b.inputs['Base Color'].default_value=(*(hexc(col) if isinstance(col,str) else col),1)
    if bump:
        x=t.nodes.new('ShaderNodeTexCoord'); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=bump; nz.inputs['Detail'].default_value=8; bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bs; bp.inputs['Distance'].default_value=.0004; t.links.new(x.outputs['Object'],nz.inputs[0]); t.links.new(nz.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
def mesh(n,V,F,m,uv=None,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V] if len(V)<9999 else [],[],[tuple(f) for f in F] if len(V)<9999 else [])
    if len(V)>=9999:
        V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.update(calc_edges=True)
        if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if uv is not None:
        l=me.uv_layers.new(); vi=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,np.float32)[vi].ravel())
    me.materials.append(m); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); return o
def rbox(n,x0,x1,y0,y1,z0,z1,m,r=.4):
    V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=mesh(n,[(a*mm,b*mm,c*mm) for a,b,c in V],F,m)
    if r: b=o.modifiers.new('b','BEVEL'); b.width=r*mm; b.segments=3
    return o
import spine as SP
HM=dict(np.load('a/hm.npz')) if CON=='A' else {}
PG=mat('varaq','#f3efe6',rough=.85,spec=.1)
def pages():
    t=PG.node_tree; b=t.nodes['Principled BSDF']; x=t.nodes.new('ShaderNodeTexCoord'); w=t.nodes.new('ShaderNodeTexNoise'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(4,4,9000); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.62,.60,.55,1); r.color_ramp.elements[1].position=.6; r.color_ramp.elements[1].color=(.90,.88,.83,1); w.inputs['Scale'].default_value=1; t.links.new(x.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],w.inputs[0]); t.links.new(w.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
pages()
TH={1:11,2:9,3:10,4:7}
def book(i,th=None,sc=1):
    """297x210 (old tomoni +Z, koreshok -X tomonda), markaz pastki burchakda; ota Empty qaytaradi"""
    th=th or TH[i]; W,H=297,210; e=bpy.data.objects.new(f'k{i}',None); S.collection.objects.link(e); bg=SP.SB[CON][i]; mc=mat(f'm{i}',bg,rough=.42,spec=.35)
    P=[rbox('blok',1.2,W-.3,.3,H-.3,.35,th-.35,PG,0),rbox('orqa',0,W,0,H,0,.35,mc,.12)]
    if CON=='A':
        h=HM[f'p{i}'][::2,::2]; h=h*O.get('rel',.62); ny,nx=h.shape; x=np.linspace(0,W,nx); y=np.linspace(H,0,ny); X,Y=np.meshgrid(x,y); V=np.stack([X,Y,th+h],-1).reshape(-1,3)*mm; ix=np.arange(nx*ny).reshape(ny,nx); F=np.stack([ix[1:,:-1],ix[1:,1:],ix[:-1,1:],ix[:-1,:-1]],-1).reshape(-1,4)
        im=cv2.imread(f'{AD}A{i}.png',-1).astype(np.float32); a=im[...,3:]/255; c=np.array([int(bg[k:k+2],16) for k in(5,3,1)],np.float32); cv2.imwrite(f'{AD}Ac{i}.png',im[...,:3]*a+c*(1-a)); mf=mat(f'f{i}',img=f'{AD}Ac{i}.png',rough=.5,spec=.35)
        P.append(mesh('old',V,F,mf,uv=np.stack([X/W,Y/H],-1).reshape(-1,2),smooth=True))
        for a0,a1,b0,b1 in((0,W,0,.05),(0,W,H-.05,H),(W-.05,W,0,H)): pass
        per=np.r_[ix[-1,:],ix[::-1,-1][1:],ix[0,::-1][1:],ix[:,0][1:]]; Q=V[per]; n=len(per); lo=Q.copy(); lo[:,2]=(th-.35)*mm; c_=np.arange(n-1); P.append(mesh('chet',np.vstack([lo,Q]),np.stack([c_,c_+1,n+c_+1,n+c_],-1),mc))
    else:
        mf=mat(f'f{i}',img=f'{AD}{CON}{i}.png',rough=.36,spec=.4,coat=.12); P.append(rbox('muq',0,W,0,H,th-.35,th-.01,mc,.12)); P.append(mesh('old',[(0,0,th*mm),(W*mm,0,th*mm),(W*mm,H*mm,th*mm),(0,H*mm,th*mm)],[(0,1,2,3)],mf,uv=[(0,0),(1,0),(1,1),(0,1)]))
    ms=mat(f's{i}',img=f'{AD}{CON}s{i}.png',rough=.42,spec=.35); tt=th-.02; P.append(rbox('kor',-.35,1.1,0,H,.0,tt,mc,.3)); P.append(mesh('kort',[(-.36*mm,H*mm-.0003,.0003),(-.36*mm,.0003,.0003),(-.36*mm,.0003,tt*mm-.0003),(-.36*mm,H*mm-.0003,tt*mm-.0003)],[(0,1,2,3)],ms,uv=[(0,0),(1,0),(1,1),(0,1)]))
    for p in P: p.parent=e
    e.scale=(sc,)*3; return e
def put(e,x,y,z,rx=0,ry=0,rz=0): e.location=(x*mm,y*mm,z*mm); e.rotation_euler=Euler([math.radians(a) for a in(rx,ry,rz)],'XYZ'); return e
def area(loc,at,sz,pw,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sz; l.size_y=sy or sz; l.energy=pw; l.color=col; o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sun(d,pw,ang=1.5,col=(1,.95,.88)):
    l=bpy.data.lights.new('s','SUN'); l.energy=pw; l.angle=math.radians(ang); l.color=col; o=bpy.data.objects.new('s',l); S.collection.objects.link(o); o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
def world(c,s):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; b=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground')
    if not t.nodes.get('World Output'): t.links.new(b.outputs[0],t.nodes.new('ShaderNodeOutputWorld').inputs[0])
    b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
def camera(loc,at,lens,fs=None,foc=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o; o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.clip_start=.01
    if fs: c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=(Vector(foc or at)-Vector(loc)).length
def floor(col,rough=.8,bump=700,bs=.25,wall=None):
    m=mat('pol',col,rough=rough,spec=.2,bump=bump,bs=bs); mesh('pol',[(-6,-6,0),(6,-6,0),(6,6 if wall is None else wall,0),(-6,6 if wall is None else wall,0)],[(0,1,2,3)],m)
    if wall is not None: mesh('dev',[(-6,wall,0),(6,wall,0),(6,wall,5),(-6,wall,5)],[(0,1,2,3)],m)
FL={'A':'#cfc9bf','B':'#d9d6d0','C':'#e7e3db','D':'#c9ccce'}[CON]
if SHOT=='grid':      # tepadan 2x2
    floor(FL); g=O.get('gap',5)
    for i,(x,y) in {1:(0,1),2:(1,1),3:(0,0),4:(1,0)}.items(): put(book(i,9),-297-g/2+x*(297+g),-210-g/2+y*(210+g),0)
    world((.86,.91,1),O.get('w',.42)); sun(O.get('sd',(-.8,.7,.8)),O.get('sun',2.4),1.0); camera((.0,-O.get('tilt',.30),1.10 if not O.get('cz') else O['cz']),(0,-.012,0),50)
if SHOT=='row':       # devorga tik suyangan
    floor(FL,wall=.0,bump=500); 
    pos={1:(-640,-46,-9),2:(-318,-46,0),3:(4,-46,0),4:(326,-46,0)}
    for i,(x,y,_) in pos.items(): put(book(i),x+2,-34,0,rx=81,rz=0)
    sun((-1.0,-.38,.62),O.get('sun',2.9),.9); world((.85,.9,1),.42); camera((.10,-2.0,.30),(-.004,0,.11),51)
if SHOT=='lean':      # bitta qiya yaqin plan, qolganlari orqada dasta
    floor(FL,bump=600)
    a,b,c,d=O.get('ord',[2,1,3,4])
    z=0
    for k,(i,r,x,y) in enumerate(((d,-7,-40,60),(c,5,-28,34),(b,-2,-46,40))): put(book(i),x,y,z,rz=r); z+=TH[i]+(3.2 if CON=='A' else .3)
    put(book(a),30,-150,0,rx=0,rz=0) if False else put(book(a),-150,-196,0,rz=9)
    sun((-.95,.35,.75),3.0,1.0); world((.8,.88,1),.5); camera((.06,-.66,.50),(.062,-.02,.0),50,9,(-.02,-.1,.01))
if SHOT=='macro':
    floor(FL); i=O.get('i',1); put(book(i),-148,-105,0); 
    sun((-.95,.35,.42),3.4,.8); world((.8,.88,1),.38); camera(tuple(O.get('cam',(.17,-.33,.20))),tuple(O.get('at',(.03,-.005,.01))),50,O.get('fs',4.5),tuple(O.get('foc',(.02,-.03,.012))))
if SHOT=='fan':       # ustma-ust yelpig'ich, tepadan qiya
    floor(FL,bump=600); z=0
    for i,x,y,r in((4,150,96,-11),(3,40,20,-4),(2,-110,-40,4),(1,-300,-70,12)): put(book(i),x-150,y-90,z,rz=r); z+=TH[i]*.0+0; z+=11
    sun((-.8,.6,.95),2.7,1.4); world((.85,.9,1),.55); camera((-.085,-.78,.98),(-.09,.008,0),50)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=O.get('smp',96); S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02; S.cycles.use_denoising=True; S.cycles.max_bounces=5
S.render.resolution_x,S.render.resolution_y=O.get('sz',[2400,1600]); S.render.resolution_percentage=O.get('pct',100); S.view_settings.view_transform='Standard' if O.get('std',1) else 'AgX'; S.view_settings.exposure=O.get('exp',0); S.render.filepath=OUT; S.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('sek',round(time.time()-t))
