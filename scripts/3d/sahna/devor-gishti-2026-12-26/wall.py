"""Devor sahnasi: g'ishtlar — qolip suratidan olingan relyef (H_*.npz), terilishi qolipdagidek. bpy, Cycles.  python3 wall.py <nom> <chiqish> <W> <H> <smp> [json]"""
import bpy,numpy as np,sys,json,math,cv2,time
from mathutils import Vector
N,OUT,W,HH,SMP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); O=json.loads(sys.argv[6]) if len(sys.argv)>6 else {}
CFG={'qatlamli':dict(c=[(.30,.112,.068),(.36,.150,.095),(.245,.085,.055),(.33,.13,.085)],j=(.36,.32,.27),r=.213,ch=3.05,jd=7,rel=1.),
'qoya':dict(c=[(.50,.385,.255),(.56,.44,.30),(.44,.33,.215),(.53,.40,.26)],j=(.40,.355,.29),r=.203,ch=3.03,jd=8,rel=1.15),
'panel':dict(c=[(.44,.415,.375),(.48,.455,.415),(.41,.385,.345)],j=(.37,.35,.315),r=.139,ch=3.49,jd=6,rel=0)}[N]
CFG.update(O.get('cfg',{})); BW=65.; BL=BW*CFG['ch']; J=BW*CFG['r']; MM=.001
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; rng=np.random.default_rng(7)
def mat(name,cols,rough=.88,rnd=True,bump=.35,scale=1.,spots=.12):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25
    L=t.links.new; tc=t.nodes.new('ShaderNodeTexCoord'); geo=t.nodes.new('ShaderNodeNewGeometry')
    oi=t.nodes.new('ShaderNodeObjectInfo'); cr=t.nodes.new('ShaderNodeValToRGB'); el=cr.color_ramp.elements
    cols=cols if len(cols)>1 else cols*2
    while len(el)<len(cols): el.new(.5)
    for i,c in enumerate(cols): el[i].position=i/max(len(cols)-1,1); el[i].color=(*c,1)
    L(oi.outputs['Random'],cr.inputs[0])
    def noise(sc,det):
        n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc*scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=.62; L(geo.outputs['Position'],n.inputs['Vector']); return n
    def mul(a,fac,lo,hi):
        mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=lo; mr.inputs[4].default_value=hi; L(fac,mr.inputs[0])
        x=t.nodes.new('ShaderNodeVectorMath'); x.operation='SCALE'; L(a,x.inputs[0]); L(mr.outputs[0],x.inputs['Scale']); return x.outputs[0]
    c=mul(cr.outputs[0],noise(5,4).outputs['Fac'],1-spots,1+spots); c=mul(c,noise(140,5).outputs['Fac'],.90,1.09); c=mul(c,noise(900,2).outputs['Fac'],.90,1.09); L(c,b.inputs['Base Color'])
    n=noise(1100,3); n2=noise(260,4); ad=t.nodes.new('ShaderNodeMath'); ad.operation='ADD'; L(n.outputs['Fac'],ad.inputs[0]); L(n2.outputs['Fac'],ad.inputs[1])
    bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.0009; L(ad.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def me(name,V,F,m,smooth=True):
    d=bpy.data.meshes.new(name); d.from_pydata([],[],[]); V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); d.vertices.add(len(V)); d.vertices.foreach_set('co',V.ravel()); d.loops.add(F.size); d.loops.foreach_set('vertex_index',F.ravel()); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start',np.arange(len(F))*4); d.polygons.foreach_set('loop_total',np.full(len(F),4)); d.update(calc_edges=True); d.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); d.materials.append(m); return d
def ob(d,loc=(0,0,0)): o=bpy.data.objects.new(d.name,d); o.location=loc; S.collection.objects.link(o); return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.004,name='b'):
    V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=ob(me(name,V,F,m,False))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def brick(H,m,st,name,keep=0):
    """bitta g'isht: relyef + yumaloq qirra + qiya yon devor; old tomoni -Y"""
    nx,nz=int(BL/st)+1,int(BW/st)+1; x=np.linspace(-BL/2,BL/2,nx); z=np.linspace(BW/2,-BW/2,nz); X,Z=np.meshgrid(x,z)
    h=np.zeros_like(X) if H is None else cv2.resize(cv2.GaussianBlur(H,(0,0),st*7.4*.33),(nx,nz),interpolation=cv2.INTER_AREA)*CFG['rel']
    d=np.minimum(BL/2-np.abs(X),BW/2-np.abs(Z)); r=O.get('r',2.6); e=np.clip(d/6,0,1); e=e*e*(3-2*e); y=h*(.3+.7*e)-(r-np.sqrt(np.maximum(r*r-np.clip(r-d,0,r)**2,0)))
    y=CFG['jd']+y; Y=-y; ring=np.arange(nx*nz).reshape(nz,nx); F=[np.stack([ring[:-1,:-1],ring[1:,:-1],ring[1:,1:],ring[:-1,1:]],-1).reshape(-1,4)]
    V=[np.stack([X,Y,Z],-1).reshape(-1,3)]; per=np.r_[ring[0,:-1],ring[:-1,-1],ring[-1,:0:-1],ring[:0:-1,0]]; P=V[0][per].copy(); n=len(per); c=np.arange(n)
    P[:,0]*=1+1.2/BL*2; P[:,2]*=1+1.2/BW*2; P[:,1]=1.5; V.append(P); F.append(np.stack([per,nx*nz+c,nx*nz+(c+1)%n,per[(c+1)%n]],-1)[:, ::-1])
    A=np.vstack(V)
    if keep: A[:,0]=np.maximum(A[:,0],J/2) if keep>0 else np.minimum(A[:,0],-J/2)
    return me(name,A*MM,np.vstack(F),m)
M=mat('gisht',CFG['c'],bump=.4); MJ=mat('chok',[CFG['j']],.95,bump=.6)
Q={}
st=O.get('st',.45)
HM={}
if N!='panel': z=np.load(f'H_{N}.npz'); HM={'UL':z['t1'],'LL':z['t0'],'RU':z['t2'],'LR':z['t4' if N=='qoya' else 't1']}
Q={(k,p):brick(HM.get(k),M,st if HM else 1.3,f'{k}{p}',p) for k in('UL','LL','RU','LR') for p in(0,1,-1)}
PX,PZ=(BL+J)*MM,(BW+J)*MM
X0,X1,Z0,Z1=-2.35,1.30,0.0,3.0; win=O.get('win',(-1.85,-.60,.86,2.55))   # deraza: x0,x1,z0,z1
rows=int((Z1-Z0)/PZ)+1; cnt=0
gx=X0
win=(X0+PX*round((win[0]-X0)/PX*2)/2,X0+PX*round((win[1]-X0)/PX*2)/2,PZ*round(win[2]/PZ),PZ*round(win[3]/PZ))
def cut(d,x0,x1,zc,keep):   # yarimta g'isht (deraza cheti)
    o=ob(d,(x0,0,zc)); return o
for j in range(rows):
    zc=(j+.5)*PZ; top=(rows-1-j)%2==0
    for i in range(-1,int((X1-X0)/PX)+2):
        xc=X0+(i+.5)*PX+(0 if top else PX/2); a,b=xc-BL/2*MM,xc+BL/2*MM
        k=('UL','LL')[i%2] if top else ('RU','LR')[i%2]
        if a<X0-.3 or b>X1+.12: continue
        if win[2]-1e-4<zc<win[3]:
            if a>win[0]-.02 and b<win[1]+.02: continue
            if a<win[1]-.02<b: ob(Q[k,1],(xc,0,zc)); continue
            if a<win[0]+.02<b: ob(Q[k,-1],(xc,0,zc)); continue
        ob(Q[k,0],(xc,0,zc)); cnt+=1
print('gisht',cnt)
# chok asosi (deraza o'rni ochiq)
wx0,wx1,wz0,wz1=win
for q in((X0-.4,wx0,Z0,Z1),(wx1,X1+.02,Z0,Z1),(wx0,wx1,Z0,wz0),(wx0,wx1,wz1,Z1)): box(q[0],q[1],0,.05,q[2],q[3],MJ,0)
PL=mat('suvoq',[(.62,.585,.52)],.9,bump=.25,spots=.05); CO=mat('beton',[(.27,.255,.235)],.85,bump=.3)
# deraza hoshiyasi (tekis suvoq), tokcha, rom, oyna
fr=.085; y0=-.034
box(wx0-.0,wx0+fr,y0,.16,wz0,wz1,PL); box(wx1-fr,wx1,y0,.16,wz0,wz1,PL); box(wx0+fr-.001,wx1-fr+.001,y0+.0015,.16,wz1-fr,wz1-.0005,PL); box(wx0-.03,wx1+.03,y0-.045,.16,wz0,wz0+.055,CO)
BK=mat('rom',[(.018,.018,.019)],.35,bump=0,spots=0); a0,a1,b0,b1=wx0+fr,wx1-fr,wz0+.055,wz1-fr
for q in((a0,a0+.055,b0,b1),(a1-.055,a1,b0,b1),(a0+.054,a1-.054,b0,b0+.055),(a0+.054,a1-.054,b1-.055,b1),((a0+a1)/2-.035,(a0+a1)/2+.035,b0+.054,b1-.054)): box(q[0],q[1],.09,.15,q[2],q[3],BK,.003)
gl=bpy.data.materials.new('oyna'); gl.use_nodes=True; g=gl.node_tree.nodes['Principled BSDF']; g.inputs['Base Color'].default_value=(.02,.024,.026,1); g.inputs['Roughness'].default_value=.02; g.inputs['Specular IOR Level'].default_value=.9; box(a0,a1,.125,.13,b0,b1,gl,0)
# o'ng burchak: tekis suvoq pilyastr; yer: SPS "Kirpich 10x20" bruschatkasi; sokol
box(X1,X1+.20,-.035,.5,0,Z1,PL,.006); box(X1+.17,X1+.20,.4,3.5,0,Z1,PL,0)
box(X0-.4,X1+.22,-.03,.05,-.05,.115,CO,.006)
PV=mat('brus',[(.33,.315,.295),(.40,.385,.36),(.28,.27,.25)],.92,bump=.5)
pv=box(-.0985,.0985,-.0485,.0485,-.05,0,PV,.004,'pv'); pm=pv.data; pv.hide_render=True
for j in range(-34,2):
    for i in range(-16,19):
        o=bpy.data.objects.new('p',pm); o.location=(i*.2+(.1 if j%2 else 0),j*.1-.08,-.055+rng.normal()*.0006); S.collection.objects.link(o); bb=o.modifiers.new('b','BEVEL'); bb.width=.004; bb.segments=2
gp=mat('qum',[(.24,.225,.20)]); box(-6,8,-7,6,-.12,-.066,gp,0)
def imp(n,loc,h,rot=0):
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'as/{n}/{n}.gltf'); new=[o for o in bpy.data.objects if o not in pre]; e=bpy.data.objects.new(n,None); S.collection.objects.link(e)
    bpy.context.view_layer.update(); c=np.array([o.matrix_world@Vector(v) for o in new if o.type=='MESH' for v in o.bound_box]); s=h/(c[:,2].max()-c[:,2].min()); 
    for o in new:
        if o.parent is None: o.parent=e
    e.scale=(s,)*3; e.rotation_euler=(0,0,math.radians(rot)); e.location=Vector(loc)-Vector((0,0,c[:,2].min()*s)); return e
for p in O.get('props',[['potted_plant_01',[.40,-.33,-.005],.66,20]]): imp(*p)
# yorug'lik
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground')
if not t.nodes.get('World Output'): ow=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(bg.outputs[0],ow.inputs[0])
en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load('/home/claude/w/dg/garden_nook_4k.hdr'); mp=t.nodes.new('ShaderNodeMapping'); tc=t.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2]=math.radians(O.get('env',200)); t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],en.inputs[0]); t.links.new(en.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=O.get('sky',.9)
sl=bpy.data.lights.new('s','SUN'); sl.energy=O.get('sun',4.2); sl.angle=math.radians(1.1); sl.color=(1,.945,.86); so=bpy.data.objects.new('s',sl); S.collection.objects.link(so); so.rotation_euler=(-Vector(O.get('sd',(-.80,-.36,.72)))).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=O.get('cam',(.80,-2.35,1.30)); tg=Vector(O.get('tg',(-.06,0,1.1))); co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=O.get('lens',46); cam.sensor_fit='VERTICAL'; cam.sensor_height=36
if O.get('vert',1): co.rotation_euler[0]=math.pi/2; cam.shift_y=O.get('sh',-.205)
S.render.resolution_x=W; S.render.resolution_y=HH; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.diffuse_bounces=3
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=O.get('exp',.25)
if 'crop' in O: S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=O['crop']
S.render.image_settings.file_format='PNG'; S.render.filepath=OUT; T0=time.time(); bpy.ops.render.render(write_still=True); print('sek',time.time()-T0)
