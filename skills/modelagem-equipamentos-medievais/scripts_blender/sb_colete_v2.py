
import bpy, bmesh, math
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
L={}; exec(bpy.data.texts['sb_roupas_lib.py'].as_string(), L); sstep=L['sstep']; mix=L['mix']; lin=L['lin']; ray_r=L['ray_r']
def phi(p): return math.atan2(p.x,-p.y)
def rxy(p): return math.hypot(p.x,p.y)
HEM=[(0,0.668),(0.42,0.600),(1.57,0.700),(math.pi,0.612)]
def hem(a):
    a=abs(a)
    for (x0,z0),(x1,z1) in zip(HEM,HEM[1:]):
        if a<=x1: return z0+(z1-z0)*(a-x0)/(x1-x0)
    return HEM[-1][1]
def slitw(z): return 0.004+0.030*sstep(0.945,0.62,z)
def F_hem(p): return p.z-hem(phi(p))
def F_slit(p): return max(abs(phi(p))*rxy(p)-slitw(p.z), p.z-0.945)
def front(p): return p.y< -0.035
VP=[((0.155,1.405),(0.0,1.215)),((-0.155,1.405),(0.0,1.215))]
def dV(p):
    q=(p.x,p.z); best=9
    for a,b in VP:
        ax,az=a; bx,bz=b; vx,vz=bx-ax,bz-az; t=max(0,min(1,((q[0]-ax)*vx+(q[1]-az)*vz)/(vx*vx+vz*vz)))
        best=min(best,math.hypot(q[0]-(ax+t*vx),q[1]-(az+t*vz)))
    return best
LAC=(1.20,1.425)
def classe(p,parte):
    ax=abs(p.x)
    if parte==1:
        if 0.468<ax<0.472 or 0.502<ax<0.506 or 0.566<ax<0.570 or 0.598<ax<0.602 or 0.630<ax<0.634: return 'cobre_m'
        if 0.472<=ax<=0.502: return 'couro_m'
        if ax>=0.570: return 'faixa'
        return 'corpo'
    if parte==2: return 'faixa' if p.z>1.462 else 'corpo'
    hz=F_hem(p)
    if hz<0.022: return 'faixa'
    if hz<0.026: return 'cobre'
    if front(p):
        if ax<0.012 and LAC[0]<p.z<LAC[1]: return 'escuro'
        if 0.030<=ax<0.034 or 0.084<=ax<0.088: return 'cobre'
        if 0.034<=ax<0.084: return 'faixa'
    if p.y>0.02 and p.z<0.950:
        if 0.030<=ax<0.034 or 0.084<=ax<0.088: return 'cobre_c'
        if 0.034<=ax<0.084: return 'faixa_c'
    if p.y>0.02:
        d=dV(p)
        if d<0.014: return 'faixa_c'
        if d<0.018: return 'cobre_c'
        if abs(ax-0.108)<0.0035 and 0.965<p.z<1.245: return 'cobre_c'
    return 'corpo'
OFF={'faixa_c':0.0004,'cobre_c':0.0007,'couro_m':0.0012,'cobre_m':0.0008,'faixa':0.0012,'cobre':0.0018,'couro':0.0028,'escuro':-0.0025,'corpo':0.0}
def pants_hull(z):
    return HULL.get(round(z,4))
HULL={}
def hull2d(pts):
    pts=sorted(set(pts))
    if len(pts)<3: return pts
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in pts:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def ray_hull(H,d):
    best=None
    for i in range(len(H)):
        a=Vector((*H[i],0)); b=Vector((*H[(i+1)%len(H)],0)); e=b-a
        den=d.x*(-e.y)-d.y*(-e.x)
        if abs(den)<1e-9: continue
        t=(a.x*(-e.y)-a.y*(-e.x))/den; s=(d.x*a.y-d.y*a.x)/den
        if t>0 and -1e-6<=s<=1+1e-6: best=t if best is None else max(best,t)
    return best

def casca_superior(bm, lp, lc):
    """tronco+ombros+mangas a partir da pele do corpo (contínua no ombro/axila)."""
    tmp=bmesh.new()
    for nm in ('SB_Corpo_Torso','SB_Corpo_Bracos','SB_Corpo_Antebracos','SB_Corpo_Punhos','SB_Corpo_Pescoco'):
        t=bmesh.new(); t.from_mesh(bpy.data.objects[nm].data); m=bpy.data.meshes.new('t'); t.to_mesh(m); t.free(); tmp.from_mesh(m); bpy.data.meshes.remove(m)
    bmesh.ops.remove_doubles(tmp, verts=tmp.verts, dist=0.0003)
    M_={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M_)
    Fz=lambda c: c.z-0.965
    Fx=lambda c: 0.660-abs(c.x)
    Fn=lambda c: 1.437-c.z
    for ff in (Fz,Fx,Fn): M_['cortar_por_campo'](tmp,ff)
    def fora(c): return Fz(c)<0 or Fx(c)<0 or Fn(c)<0
    bmesh.ops.delete(tmp, geom=[f for f in tmp.faces if fora(f.calc_center_median())], context='FACES')
    bmesh.ops.delete(tmp, geom=[v for v in tmp.verts if not v.link_faces], context='VERTS')
    for _ in range(2):
        bmesh.ops.subdivide_edges(tmp, edges=tmp.edges[:], cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(tmp, faces=[f for f in tmp.faces if len(f.verts)>4])
    bb=bmesh.new()
    for nm in ('SB_Corpo_Torso','SB_Corpo_Bracos','SB_Corpo_Antebracos','SB_Corpo_Punhos','SB_Corpo_Pescoco'):
        t=bmesh.new(); t.from_mesh(bpy.data.objects[nm].data); m=bpy.data.meshes.new('t'); t.to_mesh(m); t.free(); bb.from_mesh(m); bpy.data.meshes.remove(m)
    bvb=BVHTree.FromBMesh(bb); bb.free()
    def off(p): return 0.0055+0.008*sstep(0.630,0.660,abs(p.x))+0.002*sstep(1.10,1.0,p.z)
    inner=[v for v in tmp.verts if not v.is_boundary]
    for it in range(40):
        new={}
        for v in inner:
            nb=[e.other_vert(v).co for e in v.link_edges]; new[v]=v.co.lerp(sum(nb,Vector())/len(nb),0.5)
        for v,q in new.items(): v.co=q
        for v in tmp.verts:
            h=bvb.find_nearest(v.co)
            if h[0] is None: continue
            o=off(v.co)
            if (v.co-h[0]).dot(h[1])<o or it==13 and False: v.co=h[0]+h[1]*o
    for v in tmp.verts:
        h=bvb.find_nearest(v.co)
        if h[0] is not None and (v.co-h[0]).dot(h[1])<off(v.co)-0.001: v.co=h[0]+h[1]*off(v.co)
    # cintura (z<1.08): superfície radial suave (sem dobras no degrau do short)
    bt=bmesh.new(); tt=bmesh.new(); tt.from_mesh(bpy.data.objects['SB_Corpo_Torso'].data); mm=bpy.data.meshes.new('t'); tt.to_mesh(mm); tt.free(); bt.from_mesh(mm); bpy.data.meshes.remove(mm)
    bvt=BVHTree.FromBMesh(bt); bt.free()
    def rr(z,d):
        o=Vector((0,0.0,z))+d*0.4; h=bvt.ray_cast(o,-d,0.6); return (0.4-h[3]) if h[0] else None
    for v in tmp.verts:
        z=v.co.z
        if z>1.10: continue
        d=Vector((v.co.x,v.co.y,0))
        if d.length<1e-4: continue
        d.normalize()
        rs=[rr(z+dz,d) for dz in (-0.03,-0.015,0,0.015,0.03)]
        rs=[x for x in rs if x]
        if not rs: continue
        R=sum(rs)/len(rs)+0.0075
        R=max(R, (rr(z,d) or 0)+0.0055)
        w=sstep(1.10,1.06,z)
        cur=Vector((v.co.x,v.co.y,0)).length
        r=cur*(1-w)+R*w
        v.co.x=d.x*r; v.co.y=d.y*r
    # punho: borda dobra para dentro até a pele
    # borda do punho lisa: alinha o anel da borda numa seção reta em |x| 0.660 e suaviza
    bnd0=[v for v in tmp.verts if v.is_boundary and abs(v.co.x)>0.64]
    for _ in range(6):
        new={}
        for v in bnd0:
            nb=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb)==2: new[v]=v.co*0.5+(nb[0]+nb[1])*0.25
        for v,q in new.items(): v.co=q
    for v in bnd0: v.co.x=math.copysign(0.660,v.co.x)
    tmp.normal_update()
    bnd=[e for e in tmp.edges if e.is_boundary and all(abs(x.co.x)>0.64 for x in e.verts)]
    ring=list({v for e in bnd for v in e.verts})
    novos={}
    for v in ring:
        h=bvb.find_nearest(v.co+Vector((math.copysign(0.002,v.co.x),0,0)))
        novos[v]=tmp.verts.new(h[0]+h[1]*0.0012 if h[0] else v.co)
    for e in bnd:
        a,b=e.verts; tmp.faces.new((a,b,novos[b],novos[a]))
    m=bpy.data.meshes.new('casca'); tmp.to_mesh(m); tmp.free()
    n0=len(bm.verts); bm.from_mesh(m); bpy.data.meshes.remove(m)
    bm.verts.ensure_lookup_table()
    for i in range(n0,len(bm.verts)):
        v=bm.verts[i]; v[lc]=1; v[lp]=1 if (abs(v.co.x)>0.215 and v.co.z>1.15) else 0
def build_colete():
    M={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M); lib=M['criar_biblioteca']()
    rig=bpy.data.objects['Rig_Shadowbound']; rig.data.pose_position='REST'
    btor=L['body_bvh'](['SB_Corpo_Torso','SB_Corpo_Cabeca'], lambda c: c.z<1.47)
    bdel=L['body_bvh'](['SB_Corpo_Bracos'], lambda c: abs(c.x)<0.215)
    bsh=L['body_bvh'](['SB_Corpo_Torso','SB_Corpo_Bracos','SB_Corpo_Antebracos'], lambda c: c.x>0 and c.z>1.2)
    bneck=L['body_bvh'](['SB_Corpo_Cabeca','SB_Corpo_Pescoco','SB_Corpo_Torso'], lambda c: c.z<1.50)
    barm=L['body_bvh'](['SB_Corpo_Bracos','SB_Corpo_Antebracos','SB_Corpo_Punhos','SB_Corpo_Maos'], lambda c: c.x>0 and c.x<0.70)
    cal=bpy.data.objects['Item_Calca_Sombria_SB']; pa=cal.data.attributes['parte']
    bbody=L['body_bvh'](['SB_Corpo_Torso','SB_Corpo_Pernas'])
    PV=[(v.co.x,v.co.y,v.co.z) for v in cal.data.vertices if pa.data[v.index].value in (0,2,3)]
    bm=bmesh.new(); lp=bm.verts.layers.int.new('parte')
    # ---- tronco + saia
    Z=[0.59+0.0075*i for i in range(int((1.4575-0.59)/0.0075)+1)]
    HULL.clear()
    for z in Z:
        if z<0.975: HULL[round(z,4)]=hull2d([(round(x,4),round(y,4)) for x,y,zz in PV if abs(zz-z)<0.006])
    def r_tor(i,j,c,d,th):
        z=c.z; rt=ray_r(btor,c,d,0.4,0.0)+0.006
        if z>1.21 and abs(d.x)>0.6:     # ombro/axila: cobre a raiz do braço (até |x| 0,215)
            rd=ray_r(bdel,c,d,0.4,0.0)
            if rd>0.05: rt=max(rt, rd+0.0075)
        r=rt
        if z<0.975:
            H=HULL.get(round(z,4))
            rh=(ray_hull(H,d) or 0)+0.006 if H and len(H)>2 else 0
            w=sstep(0.975,0.93,z)
            r=max(rt*(1-w), rh) if rt>0.01 else rh
            r+=0.010*sstep(0.93,0.62,z)
            q=c+d*r; rn=1-abs(noise.noise(Vector((q.x*7,q.y*7,q.z*3))))
            r+=0.006*sstep(0.92,0.80,z)*rn**3
        wz=sstep(0.915,0.94,z)*sstep(1.06,1.035,z)   # justo no cinto
        if wz>0:
            rbd=ray_r(bbody,c,d,0.4,0.0)
            if rbd>0.02: r=r*(1-wz)+(rbd+0.0075)*wz
        return max(r,0.05)
    frames=[(Vector((0,0.0,z)),Vector((1,0,0)),Vector((0,1,0))) for z in Z]
    Gt,_,_=L['tube'](bm,frames,r_tor,NA=72,smooth=3)
    def ate_gola(p):
        d=Vector((p.x,p.y-0.015,0)); d=d.normalized() if d.length>1e-5 else Vector((0,-1,0))
        c=Vector((0,0.015,1.432)); r=ray_r(bneck,c,d,0.3,0.07)+0.0035
        return Vector((c.x+d.x*r,c.y+d.y*r,1.432))
    mid=L['fold_rim'](bm, Gt[-1], lambda p: (p+ate_gola(p))*0.5+Vector((0,0,0.006)), 0)
    L['fold_rim'](bm, mid, ate_gola, 0)
    # alisa o topo do tronco (ombros/yoke) e mantém por fora do corpo
    bmb=bmesh.new()
    for nm in ('SB_Corpo_Torso','SB_Corpo_Pescoco','SB_Corpo_Bracos'):
        tt=bmesh.new(); tt.from_mesh(bpy.data.objects[nm].data); mm=bpy.data.meshes.new('t'); tt.to_mesh(mm); tt.free(); bmb.from_mesh(mm); bpy.data.meshes.remove(mm)
    bvb=BVHTree.FromBMesh(bmb); bmb.free()
    top=[v for v in bm.verts if v.co.z>1.34 and not v.is_boundary]
    for it in range(20):
        new={}
        for v in top:
            nb=[e.other_vert(v).co for e in v.link_edges]
            new[v]=v.co.lerp(sum(nb,Vector())/len(nb),0.5)
        for v,q in new.items(): v.co=q
        for v in top:
            h=bvb.find_nearest(v.co)
            if h[0] is not None:
                dd=(v.co-h[0]).dot(h[1])
                if dd<0.005: v.co=h[0]+h[1]*0.005
    nT=len(bm.verts)
    # ---- gola em pé, justa ao pescoço
    Zc=[1.395+0.0042*i for i in range(15)]
    fr=[(Vector((0,0.015,z)),Vector((1,0,0)),Vector((0,1,0))) for z in Zc]
    def r_gola(i,j,c,d,th): return ray_r(bneck,c,d,0.3,0.07)+0.0075
    Gc,_,_=L['tube'](bm,fr,r_gola,NA=56,smooth=2)
    for row in Gc:      # gola baixa na frente (não encosta no queixo), alta atrás
        for v in row:
            k=0.42+0.58*sstep(-0.05,0.05,v.co.y)
            if v.co.z>1.43: v.co.z=1.43+(v.co.z-1.43)*k
    L['fold_rim'](bm, Gc[-1], lambda p: Vector((p.x*0.93,0.015+(p.y-0.015)*0.93,p.z+0.003)), 0)
    bm.verts.ensure_lookup_table(); nC=len(bm.verts)
    for k in range(nT,nC): bm.verts[k][lp]=2
    # ---- manga (justa até o punho)
    X=[0.140+0.0066*i for i in range(int((0.662-0.140)/0.0066)+1)]
    frm=[(Vector((x,0.035,1.361-0.012*sstep(0.22,0.13,x))),Vector((0,0,1)),Vector((0,-1,0))) for x in X]
    def r_arm(i,j,c,d,th):
        x=c.x; r=min(ray_r(barm,c,d,0.15,0.045),0.056)+0.0055
        if x>0.575: r=ray_r(barm,c,d,0.15,0.04)+0.0050+0.008*sstep(0.630,0.662,x)
        r+=0.0012*sstep(0.30,0.36,x)*sstep(0.46,0.40,x)*max(0,math.sin(x*2*math.pi/0.03+th*2+2*noise.noise(c*20)))
        return r
    Ga,_,_=L['tube'](bm,frm,r_arm,NA=36,smooth=3)
    def ate_pulso(p):
        cc=Vector((p.x+0.002,0.035,1.361)); d=Vector((0,p.y-0.035,p.z-1.361)); d=d.normalized()
        r=ray_r(barm,cc,d,0.12,0.03)+0.001
        return cc+d*r
    L['fold_rim'](bm, Ga[-1], ate_pulso, 0)
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
    sv=[v for v in bm.verts if v.index>=nC]; sf=[f for f in bm.faces if all(v.index>=nC for v in f.verts)]
    for v in sv: v[lp]=1
    g=bmesh.ops.duplicate(bm, geom=sv+sf)
    for e in g['geom']:
        if isinstance(e,bmesh.types.BMVert): e.co.x*=-1
    # troca tronco alto + mangas pela casca contínua
    lc=bm.verts.layers.int.new('casca')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v[lp]==1 for v in f.verts) or (all(v[lp]==0 for v in f.verts) and f.calc_center_median().z>0.975)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    casca_superior(bm, lp, lc)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # ---- recortes: barra em ponta e abertura da frente
    for f in (F_hem,F_slit): M['cortar_por_campo'](bm,f)
    bm.faces.ensure_lookup_table()
    dele=[f for f in bm.faces if all(v[lp]==0 for v in f.verts) and (F_hem(f.calc_center_median())<0 or F_slit(f.calc_center_median())<0)]
    bmesh.ops.delete(bm, geom=dele, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # ---- recortes decorativos (bordas nítidas)
    def frente_lim(a): return lambda p: max(abs(p.x)-a, p.y+0.035)
    def costas_lim(a): return lambda p: max(abs(p.x)-a, 0.02-p.y, p.z-0.950)
    campos=[lambda p:F_hem(p)-0.022, lambda p:F_hem(p)-0.026]
    campos+=[frente_lim(a) for a in (0.030,0.034,0.084,0.088)]
    campos+=[costas_lim(a) for a in (0.030,0.034,0.084,0.088)]
    campos+=[lambda p:max(abs(abs(p.x)-0.108)-0.0035, 0.965-p.z, p.z-1.245, 0.02-p.y)]
    campos+=[lambda p:max(abs(p.x)-0.012, LAC[0]-p.z, p.z-LAC[1], p.y+0.035)]
    campos+=[lambda p:max(dV(p)-0.014, 0.02-p.y), lambda p:max(dV(p)-0.018, 0.02-p.y)]
    campos+=[(lambda a:(lambda p:abs(p.x)-a))(a) for a in (0.468,0.472,0.502,0.506,0.566,0.570,0.598,0.602,0.630,0.634)]
    campos+=[lambda p: p.z-1.462 if abs(p.x)<0.12 else 1.0]
    for f in campos: M['cortar_por_campo'](bm,f)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>4])
    bm.normal_update()
    # partes dos vértices novos dos cortes
    for v in bm.verts:
        if v[lp]==0:
            if abs(v.co.x)>0.15 and abs(v.co.z-1.361)<0.09 and abs(v.co.x)>0.2: v[lp]=1
            elif v.co.z>1.41 and rxy(v.co)<0.11 and any(u[lp]==2 for e in v.link_edges for u in e.verts): v[lp]=2
    def vpart(v): return v[lp]
    def fpart(f):
        ps=[v[lp] for v in f.verts]; return max(set(ps),key=ps.count)
    # degraus
    for v in bm.verts:
        c=classe(v.co,v[lp]); o=OFF[c]
        if o: v.co+=v.normal*o
    MAT={'cobre':1,'cobre_c':1,'cobre_m':1,'couro':2,'couro_m':2}
    me=bpy.data.meshes.new('Item_Colete_Sombrio_SB'); 
    fcls=[]
    for f in bm.faces:
        c=classe(f.calc_center_median(),fpart(f)); fcls.append(c); f.material_index=MAT.get(c,0)
    bm.to_mesh(me); bm.free()
    old=bpy.data.objects.get('Item_Colete_Sombrio_SB')
    if old:
        bk=bpy.data.collections['Shadowbound · Backup (não usar)']
        for c in list(old.users_collection): c.objects.unlink(old)
        bk.objects.link(old); n=1
        while bpy.data.objects.get(f'Item_Colete_Sombrio_SB_v{n}'): n+=1
        old.name=f'Item_Colete_Sombrio_SB_v{n}'
    ob=bpy.data.objects.new('Item_Colete_Sombrio_SB',me); bpy.data.collections['Shadowbound · Personagem'].objects.link(ob)
    ref=bpy.data.objects['SB_Corpo_Torso']; ob.location=ref.location
    me.materials.clear()
    for k in ('tecido','metal','couro'): me.materials.append(lib[k])
    for f,c in zip(me.polygons,fcls): f.material_index=MAT.get(c,0)
    COR={'couro_m':(0.30,0.19,0.11),'cobre_m':(0.55,0.38,0.17),'faixa_c':(0.30,0.29,0.315),'cobre_c':(0.55,0.38,0.17),'corpo':(0.165,0.155,0.185),'faixa':(0.30,0.29,0.315),'cobre':(0.55,0.38,0.17),'couro':(0.30,0.19,0.11),'escuro':(0.06,0.055,0.07)}
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for f,c in zip(me.polygons,fcls):
        for li in f.loop_indices:
            p=me.vertices[me.loops[li].vertex_index].co; n=noise.noise(p*7)
            col=COR[c]
            if c=='corpo': col=mix(col,(0.205,0.195,0.225),0.5+0.5*n)
            if c in ('faixa','faixa_c'): col=mix(col,(0.25,0.245,0.27),0.5+0.5*n)
            ca.data[li].color=(*lin(col),1)
    def cost(p):
        return (F_hem(p)-0.010, max(abs(abs(p.x)-0.059)-0.019, p.y+0.035) , 1)
    M['atributos_padrao'](ob,cost)
    return ob

def add_lacos(ob):
    M={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M)
    me=ob.data; bvh=BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    def surf(x,z):
        h=bvh.ray_cast(Vector((x,-0.5,z)),Vector((0,1,0)),1.0); return h[0], h[1]
    bm=bmesh.new(); bm.from_mesh(me); n0=len(bm.verts); f0=len(bm.faces)
    lp=bm.verts.layers.int.get('parte')
    metal=[]; couro=[]
    def beam(a,b,w=0.0032,t=0.0022,mat=None):
        d=(b-a); L_=d.length; fw=d.normalized(); up=Vector((0,-1,0))
        rt=fw.cross(up).normalized(); upv=rt.cross(fw).normalized()
        vs=[]
        for base in (a,b):
            for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)): vs.append(bm.verts.new(base+rt*w*0.5*sx+upv*t*0.5*sy))
        for q in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]:
            f=bm.faces.new([vs[i] for i in q]); mat.append(f)
    def ilhos(c,n,r=0.0042,ri=0.0022):
        up=Vector((0,0,1)); tg=n.cross(up).normalized(); up=tg.cross(n).normalized()
        O=[];I=[];Ob=[];Ib=[]
        for k in range(12):
            a=2*math.pi*k/12; d=tg*math.cos(a)+up*math.sin(a)
            O.append(bm.verts.new(c+d*r+n*0.0022)); I.append(bm.verts.new(c+d*ri+n*0.0022))
            Ob.append(bm.verts.new(c+d*r+n*0.0006)); Ib.append(bm.verts.new(c+d*ri+n*0.0006))
        for k in range(12):
            m=(k+1)%12
            for q in ((O[k],O[m],I[m],I[k]),(Ob[m],Ob[k],Ib[k],Ib[m]),(Ob[k],Ob[m],O[m],O[k]),(I[k],I[m],Ib[m],Ib[k])):
                metal.append(bm.faces.new(q))
    for zt,zb in ((1.395,1.335),(1.315,1.255)):
        pts={}
        for sx in (-1,1):
            for z in (zt,zb):
                p,n=surf(sx*0.018,z); pts[(sx,z)]=(p,n); ilhos(p,n)
        for (sa,za),(sb,zb2) in (((-1,zt),(1,zb)),((1,zt),(-1,zb))):
            pa_,na=pts[(sa,za)]; pb_,nb=pts[(sb,zb2)]
            mid=(pa_+pb_)/2+((na+nb)/2)*0.004
            k=0.0012 if sa<0 else 0.0
            beam(pa_+na*(0.0030+k),mid+Vector((0,-k,0)),mat=couro); beam(mid+Vector((0,-k,0)),pb_+nb*(0.0030+k),mat=couro)
    for v in bm.verts[n0:] if False else []: pass
    bm.verts.ensure_lookup_table()
    for i in range(n0,len(bm.verts)): bm.verts[i][lp]=3
    for f in metal: f.material_index=1
    for f in couro: f.material_index=2
    nf=len(bm.faces); bm.to_mesh(me); bm.free()
    ca=me.color_attributes['Col']
    for f in me.polygons:
        if f.index>=f0:
            c=(0.55,0.38,0.17) if f.material_index==1 else (0.20,0.13,0.08)
            for li in f.loop_indices: ca.data[li].color=(*lin(c),1)
    def cost(p): return (F_hem(p)-0.010, max(abs(abs(p.x)-0.059)-0.019, p.y+0.035), 1)
    M['atributos_padrao'](ob,cost)
def add_ombreiras(ob):
    M={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M)
    me=ob.data; bvh=BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    bm=bmesh.new(); bm.from_mesh(me); f0=len(bm.faces); lp=bm.verts.layers.int.get('parte')
    rimF=[]; bodyF=[]; rivF=[]
    PLACAS=[((0.185,0.015),(0.080,0.078),0.007,0.0),((0.255,0.020),(0.050,0.070),0.011,-0.006)]
    for sx in (1,-1):
        for (cx,cy),(rx,ry),lift,dz in PLACAS:
            NR=9; NA=44; G=[]
            hc=bvh.ray_cast(Vector((sx*cx,cy,1.9)),Vector((0,0,-1)),1.0)
            z0=hc[0].z if hc[0] else 1.36
            for i in range(NR+1):
                rho=0.0001+ (i/NR)
                row=[]
                for j in range(NA):
                    a=2*math.pi*j/NA
                    x=cx+rx*rho*math.cos(a); y=cy+ry*rho*math.sin(a)
                    h=bvh.ray_cast(Vector((sx*x,y,1.9)),Vector((0,0,-1)),1.0)
                    if h[0] is None: h=(Vector((sx*x,y,1.30)),Vector((0,0,1)))
                    n=Vector(h[1]); n=n if n.z>0 else -n
                    p=h[0]+n*(lift+0.006*(1-rho*rho))+Vector((0,0,dz*rho*rho))
                    zmin=z0+lift-0.040*rho*rho-0.008*rho     # cúpula: não desce pelo peito/costas
                    if p.z<zmin: p.z=zmin
                    row.append(bm.verts.new(p))
                G.append(row)
            for i in range(NR):
                for j in range(NA):
                    k=(j+1)%NA
                    f=bm.faces.new((G[i][j],G[i][k],G[i+1][k],G[i+1][j]))
                    (rimF if i>=NR-1 else bodyF).append(f)
            # rebites de bronze
            for j in (4,15,26,37):
                v=G[NR-2][j]; c=v.co
                t=bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=5,radius=0.0035)
                for w in t['verts']: w.co=Vector((w.co.x,w.co.y,w.co.z*0.5))+c+Vector((0,0,0.0015))
                rivF+=list({f for w in t['verts'] for f in w.link_faces})
    bm.verts.ensure_lookup_table()
    for f in bodyF+rimF+rivF:
        for v in f.verts: v[lp]=5
    for f in bodyF: f.material_index=2
    for f in rimF+rivF: f.material_index=1
    bmesh.ops.recalc_face_normals(bm, faces=bodyF+rimF+rivF)
    for f in bodyF+rimF+rivF:
        if f.normal.z<0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    ca=me.color_attributes['Col']
    for f in me.polygons:
        if f.index>=f0:
            for li in f.loop_indices:
                p=me.vertices[me.loops[li].vertex_index].co
                c=(0.55,0.38,0.17) if f.material_index==1 else mix((0.19,0.135,0.10),(0.25,0.18,0.13),0.5+0.5*noise.noise(p*9))
                ca.data[li].color=(*lin(c),1)
    def cost(p): return (F_hem(p)-0.010, max(abs(abs(p.x)-0.059)-0.019, p.y+0.035), 1)
    M['atributos_padrao'](ob,cost)

def add_filetes_costas(ob):
    M={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M)
    me=ob.data; bvh=BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    bm=bmesh.new(); bm.from_mesh(me); f0=len(bm.faces); lp=bm.verts.layers.int.get('parte'); novas=[]
    for sx in (1,-1):
        N=60; rowL=[]; rowR=[]
        for i in range(N+1):
            z=0.975+(1.245-0.975)*i/N
            pts=[]
            for dx in (-0.0035,0.0035):
                h=bvh.ray_cast(Vector((sx*(0.108+dx),0.6,z)),Vector((0,-1,0)),1.0)
                pts.append(h[0]+Vector(h[1])*0.0042 if h[0] else None)
            if None in pts: continue
            rowL.append(bm.verts.new(pts[0])); rowR.append(bm.verts.new(pts[1]))
        for i in range(len(rowL)-1):
            q=(rowL[i],rowR[i],rowR[i+1],rowL[i+1])
            f=bm.faces.new(q if sx>0 else q[::-1]); novas.append(f)
    lf=bm.verts.layers.int.get('fita') or bm.verts.layers.int.new('fita')
    for f in novas:
        f.material_index=1
        for v in f.verts: v[lp]=0; v[lf]=1
        f.normal_update()
        if f.normal.y<0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    ca=me.color_attributes['Col']
    for f in me.polygons:
        if f.index>=f0:
            for li in f.loop_indices: ca.data[li].color=(*lin((0.55,0.38,0.17)),1)
    def cost(p): return (F_hem(p)-0.010, max(abs(abs(p.x)-0.059)-0.019, p.y+0.035), 1)
    M['atributos_padrao'](ob,cost)

def wt(z,ax,s):
    w={}
    sp1=sstep(1.12,1.02,z); sp3=sstep(1.18,1.28,z); sp2=max(0,1-sp1-sp3)
    pv=sstep(1.0,0.96,z); w['pelvis']=pv; sp1*=(1-pv); sp2*=(1-pv); sp3*=(1-pv)
    w['spine_01']=sp1; w['spine_02']=sp2; w['spine_03']=sp3
    nk=sstep(1.40,1.44,z)
    for k in list(w): w[k]*=(1-nk)
    w['neck_01']=nk
    cl=sstep(1.30,1.38,z)*sstep(0.07,0.14,ax)*(1-nk)
    for k in list(w): w[k]*=(1-cl)
    w['clavicle'+s]=w.get('clavicle'+s,0)+cl
    ua=0.35*sstep(0.12,0.17,ax)*sstep(1.05,1.22,z)
    for k in list(w): w[k]*=(1-ua)
    w['upperarm'+s]=ua
    return w
def wa(ax,s):
    a=sstep(0.11,0.20,ax); b=sstep(0.34,0.46,ax); h=sstep(0.600,0.650,ax)
    return {'clavicle'+s:(1-a)*0.7,'spine_03':(1-a)*0.3,'upperarm'+s:a*(1-b),'lowerarm'+s:a*b*(1-h),'hand'+s:a*b*h}
CHZ=[0.93,0.82,0.71,0.60]
def criar_ossos(ob):
    rig=bpy.data.objects['Rig_Shadowbound']
    bvh=BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    def inner(a,z):
        d=Vector((math.sin(a),-math.cos(a),0)); h=bvh.ray_cast(Vector((0,0,z))+d*0.6,-d,0.8)
        return (h[0]-d*0.012) if h[0] else d*0.2+Vector((0,0,z))
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); eb=rig.data.edit_bones
    for nm,a,par in (('l',0.55,'thigh_l'),('r',-0.55,'thigh_r'),('tras',math.pi,'pelvis')):
        P=[inner(a,z) for z in CHZ]
        for k in range(3):
            n=f'colete_saia_{nm}_{k+1}'
            b=eb.get(n) or eb.new(n)
            b.use_connect=False; b.head=P[k]; b.tail=P[k+1]; b.roll=0
            b.parent=eb[par] if k==0 else eb[f'colete_saia_{nm}_{k}']
            if k>0: b.use_connect=True
    bpy.ops.object.mode_set(mode='OBJECT')
    for nm in ('l','r','tras'):
        for k in (1,2,3): rig.data.bones[f'colete_saia_{nm}_{k}'].use_deform=True
def chain(nm,z):
    t12=sstep(0.86,0.78,z); t23=sstep(0.75,0.67,z)
    return {f'colete_saia_{nm}_1':(1-t12), f'colete_saia_{nm}_2':t12*(1-t23), f'colete_saia_{nm}_3':t12*t23}
def pesos(ob):
    global CB,CF,CW
    cal=bpy.data.objects['Item_Calca_Sombria_SB']; cp=cal.data.attributes['parte']
    gn={g.index:g.name for g in cal.vertex_groups}
    CW=[{gn[g.group]:g.weight for g in v.groups} for v in cal.data.vertices]
    bp=bmesh.new(); bp.from_mesh(cal.data)
    bmesh.ops.delete(bp, geom=[f for f in bp.faces if any(cp.data[v.index].value!=0 for v in f.verts)], context='FACES')
    bp.faces.ensure_lookup_table(); CF=[[v.index for v in f.verts] for f in bp.faces]
    CB=BVHTree.FromBMesh(bp); bp.free()
    me=ob.data; pa=me.attributes['parte']
    ob.vertex_groups.clear(); G={}
    for v in me.vertices:
        p=v.co; part=pa.data[v.index].value; ax=abs(p.x); s='_l' if p.x>=0 else '_r'; z=p.z
        if part==2: w={'neck_01':0.6,'spine_03':0.4}
        elif part==3: w={'spine_03':0.6,'spine_02':0.4}
        elif part==5:
            a=sstep(0.15,0.27,ax); w={'clavicle'+s:(1-a)*0.7,'spine_03':(1-a)*0.3,'upperarm'+s:a}
        else:
            f=sstep(0.14,0.20,ax)*sstep(1.08,1.18,z) if part!=1 else 1.0
            A=wt(z,ax,s); B=wa(ax,s); w={}
            for k,x in A.items(): w[k]=w.get(k,0)+x*(1-f)
            for k,x in B.items(): w[k]=w.get(k,0)+x*f
            if part==0 and z<0.95:
                g=sstep(0.95,0.90,z)
                a=abs(phi(p)); back=sstep(2.0,2.6,a)
                leg=sstep(0.93,0.80,z)*(1-0.7*back)
                wl=sstep(-0.04,0.04,p.x); wr=1-wl
                sk={}
                for k,x in chain('l',z).items(): sk[k]=x*leg*wl
                for k,x in chain('r',z).items(): sk[k]=x*leg*wr
                for k,x in chain('tras',z).items(): sk[k]=x*(1-leg)*back*sstep(0.92,0.84,z)
                sk['pelvis']=(1-leg)*(1-back*sstep(0.92,0.84,z))
                w={k:x*(1-g) for k,x in w.items()}
                for k,x in sk.items(): w[k]=w.get(k,0)+x*g
        t=sum(w.values())
        for k,x in w.items():
            if x/t<0.004: continue
            if k not in G: G[k]=ob.vertex_groups.new(name=k)
            G[k].add([v.index],x/t,'REPLACE')
    # ombro/axila/manga alta: copia os pesos do CORPO (pele deforma limpo aqui) — tronco e manga juntos
    from mathutils import kdtree as _kd
    src=[]
    CAS=[x.value for x in me.attributes['casca'].data] if 'casca' in me.attributes else [0]*len(me.vertices)
    for nm in ('SB_Corpo_Torso','SB_Corpo_Bracos','SB_Corpo_Antebracos','SB_Corpo_Punhos'):
        so=bpy.data.objects[nm]; gn={g.index:g.name for g in so.vertex_groups}
        for v in so.data.vertices:
            if v.co.z>0.95: src.append((v.co.copy(),{gn[g.group]:g.weight for g in v.groups}))
    kdb=_kd.KDTree(len(src))
    for k,(c,_) in enumerate(src): kdb.insert(c,k)
    kdb.balance()
    for v in me.vertices:
        p=v.co; part=pa.data[v.index].value; ax=abs(p.x)
        if part not in (0,1): continue
        f=sstep(1.03,1.12,p.z)*(1-sstep(0.27,0.33,ax)) if CAS[v.index]==1 else sstep(1.16,1.26,p.z)*sstep(0.09,0.15,ax)*(1-sstep(0.30,0.38,ax))
        if f<=0: continue
        sd='_l' if p.x>=0 else '_r'; acc={}
        for co,k,dd in kdb.find_n(p,8):
            for n_,w_ in src[k][1].items():
                if n_.endswith(('_l','_r')) and not n_.endswith(sd): continue
                acc[n_]=acc.get(n_,0)+w_/(dd+0.004)
        tt=sum(acc.values()) or 1; acc={n_:w_/tt for n_,w_ in acc.items()}
        cur={ob.vertex_groups[g.group].name:g.weight for g in v.groups}
        new={}
        for n_,w_ in cur.items(): new[n_]=new.get(n_,0)+w_*(1-f)
        for n_,w_ in acc.items(): new[n_]=new.get(n_,0)+w_*f
        for g in list(v.groups): ob.vertex_groups[g.group].remove([v.index])
        for n_,w_ in new.items():
            if w_<0.004: continue
            vg=ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_); vg.add([v.index],w_,'REPLACE')
    # suaviza pesos do ombro/clavícula (frente e costas), lado consistente
    bmw=bmesh.new(); bmw.from_mesh(me); bmw.verts.ensure_lookup_table()
    nbw=[[e.other_vert(v).index for e in v.link_edges] for v in bmw.verts]; bmw.free()
    CA2=[x.value for x in me.attributes['casca'].data] if 'casca' in me.attributes else [0]*len(me.vertices)
    reg=[v.index for v in me.vertices if pa.data[v.index].value in (0,1) and v.co.z>1.03 and abs(v.co.x)<0.36]
    def gw(i): return {ob.vertex_groups[g.group].name:g.weight for g in me.vertices[i].groups}
    W={i:gw(i) for i in range(len(me.vertices))}
    for _ in range(10):
        NW={}
        for i in reg:
            sd='_l' if me.vertices[i].co.x>=0 else '_r'; acc=dict(W[i])
            for j in nbw[i]:
                for n_,w_ in W[j].items():
                    if n_.endswith(('_l','_r')) and not n_.endswith(sd): continue
                    acc[n_]=acc.get(n_,0)+w_
            tt=sum(acc.values()) or 1; NW[i]={n_:w_/tt for n_,w_ in acc.items()}
        W.update(NW)
    for i in reg:
        for g in list(me.vertices[i].groups): ob.vertex_groups[g.group].remove([i])
        for n_,w_ in W[i].items():
            if w_<0.004: continue
            vg=ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_); vg.add([i],w_,'REPLACE')
    # raiz da manga copia os pesos do tronco mais próximo (deformam juntos, sem tampa)
    from mathutils import kdtree
    tor=[v for v in me.vertices if pa.data[v.index].value==0 and v.co.z>1.15]
    kd=kdtree.KDTree(len(tor))
    for k,v in enumerate(tor): kd.insert(v.co,k)
    kd.balance()
    def gw(v): return {ob.vertex_groups[g.group].name:g.weight for g in v.groups}
    TW=[gw(v) for v in tor]
    for v in me.vertices:
        if pa.data[v.index].value!=1: continue
        ax=abs(v.co.x); f=0.0
        if f<=0: continue
        acc={}
        for co,k,dd in kd.find_n(v.co,6):
            for n_,w_ in TW[k].items(): acc[n_]=acc.get(n_,0)+w_/(dd+0.003)
        tt=sum(acc.values()); acc={n_:w_/tt for n_,w_ in acc.items()}
        cur=gw(v); new={}
        for n_,w_ in cur.items(): new[n_]=new.get(n_,0)+w_*(1-f)
        for n_,w_ in acc.items(): new[n_]=new.get(n_,0)+w_*f
        for g in list(v.groups): ob.vertex_groups[g.group].remove([v.index])
        for n_,w_ in new.items():
            if w_<0.004: continue
            vg=ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_); vg.add([v.index],w_,'REPLACE')
    # fitas das costas seguem exatamente o tecido embaixo (não afundam)
    if 'fita' in me.attributes:
        FI=[x.value for x in me.attributes['fita'].data]
        from mathutils import kdtree as _k2
        base=[v for v in me.vertices if FI[v.index]==0 and pa.data[v.index].value==0]
        kd2=_k2.KDTree(len(base))
        for k,v in enumerate(base): kd2.insert(v.co,k)
        kd2.balance()
        for v in me.vertices:
            if FI[v.index]!=1: continue
            acc={}
            for co,k,dd in kd2.find_n(v.co,8):
                for g in base[k].groups:
                    n_=ob.vertex_groups[g.group].name; acc[n_]=acc.get(n_,0)+g.weight/(dd+0.001)
            tt=sum(acc.values()) or 1
            for g in list(v.groups): ob.vertex_groups[g.group].remove([v.index])
            for n_,w_ in acc.items():
                if w_/tt<0.004: continue
                (ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_)).add([v.index],w_/tt,'REPLACE')
    rig=bpy.data.objects['Rig_Shadowbound']; ref=bpy.data.objects['SB_Corpo_Torso']
    ob.parent=rig; ob.matrix_parent_inverse=ref.matrix_parent_inverse.copy(); ob.location=ref.location
    am=ob.modifiers.get('Armature') or ob.modifiers.new('Armature','ARMATURE'); am.object=rig
def finalizar(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    so=ob.modifiers.new('E','SOLIDIFY'); so.thickness=0.0025; so.offset=-1
    bpy.ops.object.modifier_apply(modifier='E')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(55))
def tudo():
    ob=build_colete(); add_lacos(ob); finalizar(ob)
    criar_ossos(ob); pesos(ob)
    bpy.data.objects['Rig_Shadowbound'].data.pose_position='POSE'
    return ob
