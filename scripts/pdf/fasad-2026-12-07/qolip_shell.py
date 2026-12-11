"""Fasad qolip renderi — «qolip» (ichi bo'sh yupqa devorli ABS + orqada gardish), egasining namunasidek rakursda (2026-12-10).
Profil (qolip_profil.json: zw = mm dagi chiqish, W = eni) katalog betidagi chizmadan (qolip_profil_chiqar.py). Blender 5.x, Cycles CPU (python -m venv + pip install bpy).
  ORI=sec KEY=150 FILL=30 TOP=35 WORLD=0.5 CAMDIR=0.80,-0.58,0.22 LSF=3.4 LENS=50 SAMPLES=48 OUT=<papka> python qolip_shell.py -- KRN-005 KPL-008
Zw teskari olinadi (katta chiqish TEPADA — karniz kabi). Natija: <KOD>.png RGBA (fonsiz). Betga qo'yish: qolip_bet_qoyish.py."""
import sys, json, zlib, base64, math, time, os
import numpy as np, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'qolip_profil.json')))
OUT=os.environ.get('OUT','./qolip_shell')
args=sys.argv[sys.argv.index('--')+1:]
SAMPLES=int(os.environ.get('SAMPLES','48')); RESX=int(os.environ.get('RESX','1800'))
TILT=float(os.environ.get('TILT','0.36'))
VIEW=os.environ.get('VIEW','3q')

def Zof(code):
    v=D[code]
    if 'zw' in v:
        zw=np.array(v['zw'],float); W=float(v['W']); L=float(v['L']); R=len(zw); C=int(round(L))+1
        y=np.linspace(0,L,C); t=math.tan(math.radians(7.0)); lim=np.minimum(y/t,(L-y)/t)
        Z=np.minimum(zw[:,None],lim[None,:]); return Z,L,W
    return (np.frombuffer(zlib.decompress(base64.b64decode(v['b'])),dtype=np.uint16).reshape(v['R'],v['C']).astype(np.float64)/100.0), v['L'], v['W']
def up(Z,f):
    if f==1: return Z
    R,C=Z.shape; r=np.linspace(0,R-1,(R-1)*f+1); c=np.linspace(0,C-1,(C-1)*f+1)
    r0=np.floor(r).astype(int).clip(0,R-2); c0=np.floor(c).astype(int).clip(0,C-2); fr=(r-r0)[:,None]; fc=(c-c0)[None,:]
    return Z[r0][:,c0]*(1-fr)*(1-fc)+Z[r0+1][:,c0]*fr*(1-fc)+Z[r0][:,c0+1]*(1-fr)*fc+Z[r0+1][:,c0+1]*fr*fc

def mold_mesh(name, Z, L, W, mat, yoff=0.0, bort=15.0, devor=3.0):
    Z=Z[:, ::-1]
    dx0=L/(Z.shape[1]-1); f=2 if dx0>1.4 else 1
    A=up(Z,f); R,C=A.shape; dx=L/(C-1); dy=W/(R-1)
    mx=int(round(bort/dx)); my=int(round(bort/dy))
    Ap=np.pad(A,((my,my),(mx,mx))); Rp,Cp=Ap.shape
    xs=np.arange(Cp)*dx; ys=(np.arange(Rp)[::-1])*dy
    X,Y=np.meshgrid(xs,ys); top=-Ap
    V=np.stack([X,Y,top],-1).reshape(-1,3)
    # perimeter
    per=[(0,c) for c in range(Cp)]+[(r,Cp-1) for r in range(1,Rp)]+[(Rp-1,c) for c in range(Cp-2,-1,-1)]+[(r,0) for r in range(Rp-2,0,-1)]
    pi=np.array([r*Cp+c for r,c in per]); zb=-(Ap.max()+devor)
    Vb=V[pi].copy(); Vb[:,2]=zb
    nV=len(V); V=np.vstack([V,Vb])*0.001
    V[:,1]+=yoff
    rr,cc=np.meshgrid(np.arange(Rp-1),np.arange(Cp-1),indexing='ij'); i=(rr*Cp+cc).ravel()
    Fq=np.stack([i,i+Cp,i+Cp+1,i+1],1)
    n=len(pi); a=pi; b=np.roll(pi,-1); qa=nV+np.arange(n); qb=nV+(np.arange(n)+1)%n
    Fs=np.stack([a,b,qb,qa],1)
    quads=np.vstack([Fq,Fs]); bottom=nV+np.arange(n)
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel())
    nq=len(quads); nf=nq+1; nl=nq*4+n
    me.loops.add(nl); me.polygons.add(nf)
    me.loops.foreach_set('vertex_index',np.concatenate([quads.ravel(),bottom]).astype(np.int32))
    ls=np.concatenate([np.arange(nq)*4,[nq*4]]).astype(np.int32); lt=np.concatenate([np.full(nq,4),[n]]).astype(np.int32)
    me.polygons.foreach_set('loop_start',ls); me.polygons.foreach_set('loop_total',lt) if hasattr(me.polygons[0],'loop_total') else None
    me.update(calc_edges=True); me.validate()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    o.select_set(False)
    return o

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=SAMPLES; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=12; c.diffuse_bounces=4; c.glossy_bounces=4; c.sample_clamp_indirect=10.0
    s.view_settings.view_transform='Standard'; s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('W'); w.use_nodes=True; s.world=w
    bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs['Color'].default_value=(0.62,0.60,0.58,1); bg.inputs['Strength'].default_value=float(os.environ.get('WORLD','0.14'))
    for nm,loc,rot,size,en in (('Key',(-1.9,0.1,1.15),(1.0975,0,-1.369),1.3,float(os.environ.get('KEY','78'))),('Fill',(1.6,-1.4,1.3),(1.0644,0,0.588),2.2,float(os.environ.get('FILL','9'))),('Top',(0.4,0.9,2.4),(0.1505,0,2.8633),2.6,float(os.environ.get('TOP','13')))):
        ld=bpy.data.lights.new(nm,'AREA'); ld.shape='SQUARE'; ld.size=size; ld.energy=en
        o=bpy.data.objects.new(nm,ld); o.location=loc; o.rotation_euler=rot; s.collection.objects.link(o)
    cd=bpy.data.cameras.new('Cam'); cd.lens=55; cd.sensor_width=36; cd.clip_start=0.1; cd.clip_end=1000
    co=bpy.data.objects.new('Cam',cd); s.collection.objects.link(co); s.camera=co
    def mk(name,col,rough,coat,sss):
        m=bpy.data.materials.new(name); m.use_nodes=True; p=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
        p.inputs['Base Color'].default_value=col; p.inputs['Roughness'].default_value=rough
        p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=0.08
        p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Scale'].default_value=0.005
        p.inputs['Subsurface Radius'].default_value=(1.0,0.2,0.1); p.inputs['Specular IOR Level'].default_value=0.5
        return m
    return s, mk('SPS_ABS',(0.8,0.74,0.6,1),0.24,0.35,0.04), mk('SPS_PP',(0.012,0.012,0.013,1),0.38,0.25,0.0)

def fit(s, objs, aspect):
    co=s.camera; co.data.sensor_fit='HORIZONTAL'
    pts=[]
    for o in objs: pts+=[o.matrix_world@Vector(c) for c in o.bound_box]
    ctr=sum(pts,Vector())/len(pts); d=Vector(tuple(float(x) for x in os.environ.get('CAMDIR','-0.46,-0.70,0.80').split(','))).normalized() if VIEW=='3q' else Vector((0,-TILT,math.sqrt(1-TILT**2)))
    dist=2.0
    for _ in range(6):
        co.location=ctr+d*dist; co.rotation_euler=(ctr-co.location).to_track_quat('-Z','Y').to_euler(); bpy.context.view_layer.update()
        xs=[];ys=[]
        for p in pts:
            v=world_to_camera_view(s,co,p); xs.append(v.x); ys.append(v.y)
        ext=max((max(xs)-min(xs))/0.94,(max(ys)-min(ys))/0.94*aspect)
        dist*=ext
    cx=(max(xs)+min(xs))/2-0.5; cy=(max(ys)+min(ys))/2-0.5
    co.data.shift_x=cx; co.data.shift_y=cy



import bmesh
from mathutils import Matrix
def rdp(pts,eps):
    if len(pts)<3: return pts
    a=np.array(pts[0]);b=np.array(pts[-1]);d=b-a;n=np.hypot(*d)
    dist=[(abs(d[0]*(p[1]-a[1])-d[1]*(p[0]-a[0]))/n if n>0 else float(np.hypot(*(np.array(p)-a)))) for p in pts[1:-1]]
    i=int(np.argmax(dist))+1
    if dist[i-1]>eps: return rdp(pts[:i+1],eps)[:-1]+rdp(pts[i:],eps)
    return [pts[0],pts[-1]]
def prism(bm,poly,y0,y1):
    v0=[bm.verts.new((p*0.001,y0*0.001,w*0.001)) for p,w in poly]; v1=[bm.verts.new((p*0.001,y1*0.001,w*0.001)) for p,w in poly]
    k=len(poly)
    for i in range(k): bm.faces.new((v0[i],v0[(i+1)%k],v1[(i+1)%k],v1[i]))
    bm.faces.new(v0); bm.faces.new(list(reversed(v1)))
def shell(code,Ls,mat,t=7.0,eps=1.0):
    v=D[code]; zw=np.array(v['zw'],float)[::-1]; W=float(v['W']); n=len(zw)
    zp=np.pad(zw,1,mode='edge'); zw=np.median(np.stack([zp[:-2],zp[1:-1],zp[2:]]),0)
    w=np.linspace(0,W,n)
    floor=rdp([(float(p),float(x)) for p,x in zip(zw,w)],eps)
    k=int(round(t*(n-1)/W)) or 1
    zpad=np.pad(zw,k,mode='edge'); dil=np.max(np.stack([zpad[i:i+n] for i in range(2*k+1)]),0)
    off=rdp([(float(p+t),float(x)) for p,x in zip(dil,w)],1.0)
    # kesim: (p,w); p = chuqurlik (pastga), w = eni
    cup=[(0.0,-t)]+[(off[0][0],-t)]+off+[(off[-1][0],W+t),(0.0,W+t),(0.0,W)]+floor[::-1]+[(0.0,0.0)]
    cap=[(0.0,-t),(off[0][0],-t)]+off+[(off[-1][0],W+t),(0.0,W+t)]
    TC=float(os.environ.get('TC','22'))
    bm=bmesh.new(); prism(bm,cup,0.0,Ls)
    F=26.0; th=4.0
    for (w0,w1,y0,y1) in ((-F,-t,-F,Ls+F),(W+t,W+F,-F,Ls+F),(-t,W+t,-F,0.0),(-t,W+t,Ls,Ls+F)):
        prism(bm,[(-th,w0),(0.0,w0),(0.0,w1),(-th,w1)],y0,y1)
    bmc=bmesh.new(); prism(bmc,cup,-1.5,0.0); prism(bmc,cup,Ls,Ls+1.5)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bmc,faces=bmc.faces)
    mec=bpy.data.meshes.new(code+'_cap'); bmc.to_mesh(mec); bmc.free()
    oc=bpy.data.objects.new(code+'_cap',mec); bpy.context.scene.collection.objects.link(oc)
    mw=bpy.data.materials.new('CAP'); mw.use_nodes=True; pw=[n for n in mw.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; pw.inputs['Base Color'].default_value=(0.86,0.86,0.85,1); pw.inputs['Roughness'].default_value=0.85
    mec.materials.append(mw)
    me=bpy.data.meshes.new(code); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(code,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    bv=o.modifiers.new('Bevel','BEVEL'); bv.width=0.0008; bv.segments=2; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(28)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30)); o.select_set(False)
    # (p,y,w) -> dunyo: p pastga (-Z), w -> X, y uzunlik -> Y
    if os.environ.get('ORI','up')=='up': o.matrix_world=Matrix(((0,1,0,0),(0,0,1,0),(-1,0,0,0),(0,0,0,1)))
    return o,oc
os.makedirs(OUT,exist_ok=True)
LSF=float(os.environ.get('LSF','1.9'))
for code in args:
    t=time.time(); s,abs_m,pp_m=setup()
    v=D[code]; W=float(v['W'])
    Ls=float(os.environ.get('LS', min(1200.0,max(500.0,LSF*W))))
    o,oc=shell(code,Ls,abs_m)
    for ob in (o,oc):
        bpy.context.view_layer.objects.active=ob
    s.camera.data.lens=float(os.environ.get('LENS','50'))
    bpy.context.view_layer.update()
    s.render.resolution_x=1800; s.render.resolution_y=1500; s.render.resolution_percentage=100
    fit(s,[o,oc],1800/1500)
    s.render.filepath=f'{OUT}/{code}.png'; bpy.ops.render.render(write_still=True)
    print(code,'render',round(time.time()-t),'s',flush=True)
