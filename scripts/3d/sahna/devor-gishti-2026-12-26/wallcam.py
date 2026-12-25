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

# egasining asl renderidagi kameraga mos g'isht devor: python3 wallcam.py <nom> <chiqish> 0 0 <smp> '{"cam":"pl-009"}'
from mathutils import Matrix
PX,PZ=(BL+J)*MM,(BW+J)*MM; c=json.load(open('cams.json'))[O['cam']]; W,HH=c['sz']; Rm=np.array(c['R']); tv=np.array(c['t'])
X0,X1,Z0,Z1=O.get('rng',[-.25,c['W']+.25,-2.7,1.0]); oz=O.get('oz',0); ox=O.get('ox',0); cnt=0
j=0; z=Z1+oz
while z>Z0:
    top=j%2==0; i=-1; x=X0+ox+(0 if top else PX/2)-PX
    while x<X1:
        k=('UL','LL')[i%2] if top else ('RU','LR')[i%2]; ob(Q[k,0],(x,0,z)); x+=PX; i+=1; cnt+=1
    z-=PZ; j+=1
print('gisht',cnt); box(X0-.5,X1+.5,0,.05,Z0-.3,Z1+.3,MJ,0)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground')
if not t.nodes.get('World Output'): ow=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(bg.outputs[0],ow.inputs[0])
bg.inputs[0].default_value=(*O.get('skyc',(.86,.90,1)),1); bg.inputs[1].default_value=O.get('sky',.62)
sl=bpy.data.lights.new('s','SUN'); sl.energy=O.get('sun',3.6); sl.angle=math.radians(1.2); sl.color=(1,.93,.80); so=bpy.data.objects.new('s',sl); S.collection.objects.link(so); so.rotation_euler=(-Vector(O.get('sd',(-.95,-.72,.80)))).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=c['f']/W*36
M_=np.eye(4); Rcv=np.diag([1,-1,-1.])@Rm; M_[:3,:3]=Rcv.T; M_[:3,3]=-Rm.T@tv; co.matrix_world=Matrix(M_.tolist())
S.render.resolution_x=W; S.render.resolution_y=HH; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02; S.cycles.use_denoising=True; S.cycles.max_bounces=4
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=O.get('exp',.25)
if 'pct' in O: S.render.resolution_percentage=O['pct']
if 'crop' in O: S.render.use_border=True; S.render.use_crop_to_border=False; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=O['crop']
S.render.image_settings.file_format='PNG'; S.render.filepath=OUT; T0=time.time(); bpy.ops.render.render(write_still=True); print('sek',time.time()-T0)
