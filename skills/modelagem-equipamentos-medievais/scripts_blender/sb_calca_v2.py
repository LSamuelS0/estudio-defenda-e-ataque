
import bpy, bmesh, math
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
B0,B1=0.950,1.020            # cinto
X0,X1=0.024,0.148; ZT,ZB=0.985,0.50   # abas
BORDA=0.012; FIL=0.0035      # borda cinza e filete de bronze
def sstep(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def lin(c): return tuple(((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
FUV=[]; OSSOS={}
def build_calca_v2():
    M={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M); lib=M['criar_biblioteca']()
    rig=bpy.data.objects['Rig_Shadowbound']; rig.data.pose_position='REST'
    name='Item_Calca_Sombria_SB'
    old=bpy.data.objects.get(name)
    if old:
        bk=bpy.data.collections['Shadowbound · Backup (não usar)']
        for c in list(old.users_collection): c.objects.unlink(old)
        bk.objects.link(old); n=1
        while bpy.data.objects.get(f'{name}_v{n}'): n+=1
        old.name=f'{name}_v{n}'
    C={}; exec(bpy.data.texts['sb_calca.py'].as_string(),C)
    ob=C['build_calca'](name); me=ob.data
    # barra ENTRA na bota: abaixo da boca da bota fica por dentro do cano; acima afunila até a boca (sem ressalto)
    bb=bmesh.new(); bb.from_mesh(bpy.data.objects['Item_Bota_Sombria_SB'].data)
    bvb=BVHTree.FromBMesh(bb); bb.free()
    def r_bota(cx,cy,z,d):
        o=Vector((cx,cy,z))+d*0.25; h=bvb.ray_cast(o,-d,0.3)
        return (0.25-h[3]) if h[0] else None
    TOPB=0.365
    for v in me.vertices:
        z=v.co.z
        if z>0.47: continue
        cx=0.141 if v.co.x>0 else -0.141; cy=0.035
        d=Vector((v.co.x-cx,v.co.y-cy,0))
        if d.length<1e-5: continue
        r=d.length; d.normalize()
        rb=r_bota(cx,cy,min(z,TOPB-0.004),d)
        if rb is None: continue
        lim=rb-0.012                                  # 12 mm por dentro da parede da bota
        if z>TOPB-0.004: lim+= (rb-0.012)*0.0 + max(0,(z-TOPB))*0.9   # sobe abrindo suave a partir da boca
        if r>lim:
            w=1.0 if z<TOPB+0.02 else max(0.0,1-(z-TOPB-0.02)/0.08)
            v.co=Vector((cx,cy,z))+d*(r+(lim-r)*w)
        if z<0.30: v.co.z=0.30
    me.update()
    # costura do meio suave e borda de cima encostada na túnica
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    vs=[v for v in bm.verts if abs(v.co.x)<0.035 and 0.70<v.co.z<0.96]
    for _ in range(6):
        new={}
        for v in vs:
            c=sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges); p=v.co.lerp(c,0.5)
            if abs(v.co.x)<0.0004: p.x=0.0
            new[v]=p
        for v,p in new.items(): v.co=p
    # frente/trás do gancho e da cintura: encosta no corpo (sem V afundado no meio)
    bb=bmesh.new()
    for nm in ('SB_Corpo_Pernas','SB_Corpo_Torso'):
        tt=bmesh.new(); tt.from_mesh(bpy.data.objects[nm].data); mm=bpy.data.meshes.new('t'); tt.to_mesh(mm); tt.free(); bb.from_mesh(mm); bpy.data.meshes.remove(mm)
    bvb=BVHTree.FromBMesh(bb); bb.free()
    reg=[]
    for v in bm.verts:
        p=v.co
        if p.z<0.74 or abs(p.x)>0.09: continue
        sg=-1 if p.y<0.0 else 1
        h=bvb.ray_cast(Vector((p.x,sg*0.5,p.z)),Vector((0,-sg,0)),1.0)
        if h[0] is None: continue
        target=h[0].y+sg*0.005
        w=sstep(0.09,0.05,abs(p.x))*sstep(0.74,0.80,p.z)
        if sg*p.y<sg*target: p.y=p.y+(target-p.y)*w; reg.append(v)
    for _ in range(3):
        new={}
        for v in reg:
            c=sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges); q=v.co.lerp(c,0.4)
            if abs(v.co.x)<0.0004: q.x=0.0
            new[v]=q
        for v,q in new.items(): v.co=q
    # frente central sem volume alto: achata o relevo entre as abas
    flat=[]
    for v in bm.verts:
        p=v.co
        if p.y>=0 or abs(p.x)>0.10 or not (0.79<p.z<0.975): continue
        alvo=-0.106-0.005*max(0,1-(p.x/0.09)**2)
        w=sstep(0.10,0.07,abs(p.x))*sstep(0.79,0.83,p.z)*sstep(0.975,0.955,p.z)
        if p.y<alvo: p.y=p.y+(alvo-p.y)*w; flat.append(v)
    for _ in range(4):
        new={}
        for v in flat:
            c=sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges); q=v.co.lerp(c,0.35)
            if abs(v.co.x)<0.0004: q.x=0.0
            new[v]=q
        for v,q in new.items(): v.co=q
    col=bpy.data.objects['Item_Colete_Sombrio_SB']; b0=bmesh.new(); b0.from_mesh(col.data); cb=BVHTree.FromBMesh(b0); b0.free()
    for v in bm.verts:
        if v.co.z>1.0125:
            h=cb.find_nearest(v.co)
            if h[0] is not None: v.co=h[0]+h[1]*0.0015
    # cinto: corte nítido e degrau de 4 mm
    for f in (lambda c:c.z-B0, lambda c:c.z-B1): M['cortar_por_campo'](bm,f)
    bm.normal_update()
    # CINTO = faixa própria, por cima da calça E da túnica (raio = o maior dos dois + 4 mm, em toda a altura)
    def r_tunica(z,n):
        o=Vector((0,0.01,z))+n*0.5; h=cb.ray_cast(o,-n,0.6)
        return (0.5-h[3]) if h[0] else 0.0
    bvp=BVHTree.FromBMesh(bm)
    def r_calca(z,n):
        o=Vector((0,0.01,z))+n*0.5; h=bvp.ray_cast(o,-n,0.6)
        return (0.5-h[3]) if h[0] else 0.0
    NB=96
    bbd=bmesh.new()
    for nm in ('SB_Corpo_Pernas','SB_Corpo_Torso'):
        tt=bmesh.new(); tt.from_mesh(bpy.data.objects[nm].data); mm=bpy.data.meshes.new('t'); tt.to_mesh(mm); tt.free(); bbd.from_mesh(mm); bpy.data.meshes.remove(mm)
    bvbody=BVHTree.FromBMesh(bbd); bbd.free()
    def r_body(z,n):
        o=Vector((0,0.01,z))+n*0.5; h=bvbody.ray_cast(o,-n,0.6)
        return (0.5-h[3]) if h[0] else 0.0
    ZS=[B0+(B1-B0)*q/8 for q in range(9)]
    RBZ=[]
    for z in ZS:
        row=[]
        for k in range(NB):
            a=2*math.pi*k/NB; n=Vector((math.sin(a),-math.cos(a),0))
            row.append(max(r_body(z,n)+0.0115, r_tunica(z,n)+0.0035))
        for _ in range(4): row=[(row[k-1]+2*row[k]+row[(k+1)%NB])/4 for k in range(NB)]
        RBZ.append(row)
    for _ in range(2):   # suaviza na altura
        RBZ=[RBZ[0]]+[[(RBZ[q-1][k]+2*RBZ[q][k]+RBZ[q+1][k])/4 for k in range(NB)] for q in range(1,8)]+[RBZ[8]]
    def RBa(n,z):
        a=math.atan2(n.x,-n.y)%(2*math.pi); f=a/(2*math.pi)*NB; k=int(f)%NB; t_=f-int(f)
        q=max(0,min(7.999,(z-B0)/(B1-B0)*8)); qi=int(q); u=q-qi
        def at(r): return RBZ[r][k]*(1-t_)+RBZ[r][(k+1)%NB]*t_
        return at(qi)*(1-u)+at(min(8,qi+1))*u
    # calça na zona do cinto fica por dentro
    for v in bm.verts:
        if v.co.z>B0-0.003:
            n=Vector((v.co.x,v.co.y-0.01,0))
            if n.length<1e-5: continue
            r=n.length; n.normalize(); lim=RBa(n,min(B1,max(B0,v.co.z)))-0.0075
            if r>lim: v.co=Vector((0,0.01,v.co.z))+n*lim
            if v.co.z>B1-0.002: v.co.z=B1-0.002
    # faixa: face externa segue o corpo altura por altura; bordas fecham até a roupa de baixo
    def r_in(n,z): return max(r_tunica(z,n), r_calca(z,n), r_body(z,n)+0.0045)+0.0008
    ring=[]
    for k in range(NB):
        a=2*math.pi*k/NB; n=Vector((math.sin(a),-math.cos(a),0)); o0=Vector((0,0.01,0))
        P=[(min(RBZ[0][k]-0.002, r_in(n,B0-0.002)),B0+0.004),(RBZ[0][k]-0.0012,B0)]
        P+=[(RBZ[q][k],ZS[q]) for q in range(1,8)]
        P+=[(RBZ[8][k]-0.0012,B1),(min(RBZ[8][k]-0.002, r_in(n,B1+0.002)),B1-0.004)]
        ring.append([bm.verts.new(o0+Vector((0,0,z))+n*r) for r,z in P])
    np_=len(ring[0])
    for k in range(NB):
        A=ring[k]; Bq=ring[(k+1)%NB]
        for q in range(np_):
            q2=(q+1)%np_
            bm.faces.new((A[q],Bq[q],Bq[q2],A[q2]))
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    nbase=len(me.vertices)
    bvh=BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    def front_y(x,z):
        h=bvh.ray_cast(Vector((x,-0.5,z)),Vector((0,1,0)),1.0); return h[0].y if h[0] else 0
    bm=bmesh.new(); bm.from_mesh(me)
    # ---- abas LATERAIS (Folha de Equipamento): envolvem o quadril, encostadas na calça
    center=C['center']
    AA0,AA1=math.radians(-28),math.radians(100); RREF=0.105
    arc=RREF*(AA1-AA0)
    offs=[0.0,FIL,BORDA]+[BORDA+(arc-BORDA)*(i+1)/12 for i in range(12)]
    ZTOP,ZBOT=B0+0.006,0.645
    FUV.clear(); OSSOS.clear()
    def surf1(side,a,z):
        z=min(z,B0-0.004)
        c=center(z); c=Vector((side*c.x,c.y,z))
        d=Vector((side*math.sin(a),-math.cos(a),0))
        h=bvh.ray_cast(c+d*0.45,-d,0.6)
        if h[0] is None: return None
        n=Vector(h[1])
        if n.dot(d)<0: n=-n
        return h[0],n,(h[0]-c).dot(d)
    def surf(side,a,z):
        # ponto mais saliente em volta (cobre as dobras entre amostras)
        c=center(z); c=Vector((side*c.x,c.y,z)); d=Vector((side*math.sin(a),-math.cos(a),0))
        best=None; base=surf1(side,a,z)
        if base is None: return None
        for da in (-0.05,-0.025,0.025,0.05):
            for dz in (-0.008,0,0.008):
                r=surf1(side,a+da,z+dz)
                if r and (best is None or r[2]>best): best=r[2]
        p,n,rr=base
        rr=max(rr,best or rr)
        return c+d*rr+Vector((0,0,0)), (n*0.4+d*0.6).normalized()
    for side in (1,-1):
        angs=[AA0+o/RREF for o in offs]
        zb=[ZBOT+0.006*noise.noise(Vector((a*3,side*2,0.5)))+0.003*abs(math.sin(i*2.7)) for i,a in enumerate(angs)]
        NR=30; F=[]; Bk=[]; prev=None
        for k in range(NR+3):
            rF=[]; rB=[]
            for i,a in enumerate(angs):
                if k<=NR: z=ZTOP-(ZTOP-(zb[i]+BORDA))*k/NR
                elif k==NR+1: z=zb[i]+FIL
                else: z=zb[i]
                r=surf(side,a,z) or prev
                prev=r; p,n=r
                of=0.0025 if z>B0-0.003 else 0.0040
                rF.append(bm.verts.new(p+n*of)); FUV.append((offs[i],z-zb[i],1))
                rB.append(bm.verts.new(p+n*0.0010)); FUV.append((offs[i],z-zb[i],0))
            F.append(rF); Bk.append(rB)
        fs=[]; nx=len(angs)-1; nz=NR+2
        for k in range(nz):
            for i in range(nx):
                fs.append(bm.faces.new((F[k][i],F[k][i+1],F[k+1][i+1],F[k+1][i])))
                fs.append(bm.faces.new((Bk[k][i],Bk[k+1][i],Bk[k+1][i+1],Bk[k][i+1])))
        ring=[(0,i) for i in range(nx)]+[(k,nx) for k in range(nz)]+[(nz,i) for i in range(nx,0,-1)]+[(k,0) for k in range(nz,0,-1)]
        for a in range(len(ring)):
            (k1,i1),(k2,i2)=ring[a],ring[(a+1)%len(ring)]
            fs.append(bm.faces.new((F[k1][i1],Bk[k1][i1],Bk[k2][i2],F[k2][i2])))
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        am=(AA0+AA1)/2; P=[]
        for z in (0.95,0.84,0.745,0.655):
            p,n=surf(side,am,z); P.append(p-n*0.012)
        OSSOS[side]=P
    bm.verts.index_update(); npan=len(bm.verts)
    # ---- fivela hexagonal de bronze
    zc=(B0+B1)/2; yb=min(front_y(x*0.005,zc+dz) for x in range(-6,7) for dz in (-0.015,0,0.015))-0.0040
    def hexa(r,rot=math.radians(30)): return [(r*math.cos(rot+i*math.pi/3), r*0.95*math.sin(rot+i*math.pi/3)) for i in range(6)]
    O=hexa(0.027); I=hexa(0.017)
    def ring(pts,y): return [bm.verts.new((x,y,zc+z)) for x,z in pts]
    Of,If,Ob,Ib=ring(O,yb-0.002),ring(I,yb-0.002),ring(O,yb+0.003),ring(I,yb+0.003); fs=[]
    for a in range(6):
        b=(a+1)%6
        fs+=[bm.faces.new((Of[a],Of[b],If[b],If[a])),bm.faces.new((Ob[b],Ob[a],Ib[a],Ib[b])),bm.faces.new((Ob[a],Ob[b],Of[b],Of[a])),bm.faces.new((If[a],If[b],Ib[b],Ib[a]))]
    pv=[bm.verts.new(p) for p in [(x,y,zc+z) for y in (yb-0.003,yb+0.002) for x,z in ((-0.0022,-0.016),(0.0022,-0.016),(0.0022,0.016),(-0.0022,0.016))]]
    for f in [(0,1,2,3),(5,4,7,6),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]: fs.append(bm.faces.new([pv[i] for i in f]))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    bm.to_mesh(me); bm.free()
    for nm in ('aba_u','aba_v','aba_f'):
        if nm in me.attributes: me.attributes.remove(me.attributes[nm])
        me.attributes.new(nm,'FLOAT','POINT')
    AU=me.attributes['aba_u'].data; AV=me.attributes['aba_v'].data; AF=me.attributes['aba_f'].data
    for k,(u,v_,f_) in enumerate(FUV):
        AU[nbase+k].value=u; AV[nbase+k].value=v_; AF[nbase+k].value=f_
    # parte: 0 calça, 1 cinto, 2/3 abas, 4 fivela
    pa=me.attributes.get('parte') or me.attributes.new('parte','INT','POINT')
    for v in me.vertices:
        i=v.index
        pa.data[i].value=(1 if B0-1e-5<=v.co.z<=B1+1e-5 else 0) if i<nbase else ((2 if v.co.x>0 else 3) if i<npan else 4)
    me.materials.clear()
    for k in ('tecido','couro','metal'): me.materials.append(lib[k])
    for f in me.polygons:
        vi=f.vertices[0]
        if vi>=npan: f.material_index=2
        elif vi>=nbase: f.material_index=0
        else: f.material_index=1 if (B0<f.center.z<B1) else 0
    # tampa do cinto (borda dobrada por dentro): couro fosco escuro, sem brilho de céu
    me.materials.append(lib['sola'])
    for f in me.polygons:
        if f.material_index==1 and abs(f.normal.z)>0.5: f.material_index=3
    pintar(ob,nbase,npan)
    # degrau da borda + filete de bronze como material próprio
    AU=me.attributes['aba_u'].data; AV=me.attributes['aba_v'].data; AF=me.attributes['aba_f'].data
    me.update()
    for v in me.vertices:
        i=v.index
        if nbase<=i<npan and AF[i].value>0.5 and min(AU[i].value,AV[i].value)<=BORDA+1e-5:
            v.co+=v.normal*0.0013
    for f in me.polygons:
        vs=list(f.vertices)
        if nbase<=vs[0]<npan and all(AF[x].value>0.5 for x in vs):
            u=sum(AU[x].value for x in vs)/len(vs); vv=sum(AV[x].value for x in vs)/len(vs)
            if min(u,vv)<FIL: f.material_index=2
    M['atributos_padrao'](ob,None)
    S=me.attributes['Costura'].data; AU=me.attributes['aba_u'].data; AV=me.attributes['aba_v'].data
    for v in me.vertices:
        p=v.co; i=v.index
        if i<nbase and B0-0.001<=p.z<=B1+0.001 and abs(v.normal.z)<0.5: S[i].vector=(p.z-(B0+0.005),p.z-(B1-0.005),1)
        elif i<nbase and B0-0.001<=p.z<=B1+0.001: S[i].vector=(1,1,1)
        elif nbase<=i<npan: S[i].vector=(min(AU[i].value,AV[i].value)-(BORDA+0.003),1,1)
        else: S[i].vector=(1,1,1)
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    criar_ossos()
    pesos(ob)
    rig.data.pose_position='POSE'
    bpy.data.objects['SB_Corpo_Pernas'].hide_viewport=True
    return ob
def pintar(ob,nbase,npan):
    me=ob.data
    if 'Col' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Col'])
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    AU=me.attributes['aba_u'].data; AV=me.attributes['aba_v'].data; AF=me.attributes['aba_f'].data
    PANT=(0.165,0.155,0.185); PANT2=(0.205,0.195,0.225)
    BELT=(0.34,0.215,0.125); BELTE=(0.14,0.085,0.05)
    PC=(0.30,0.295,0.32); PB=(0.47,0.47,0.49); FILC=(0.55,0.38,0.17); VERSO=(0.07,0.065,0.08); BZ=(0.50,0.34,0.16)
    for f in me.polygons:
        c0=f.center; vs=list(f.vertices); vi=vs[0]
        if nbase<=vi<npan:
            u=sum(AU[x].value for x in vs)/len(vs); vv=sum(AV[x].value for x in vs)/len(vs)
            front=all(AF[x].value>0.5 for x in vs)
        for li in f.loop_indices:
            p=me.vertices[me.loops[li].vertex_index].co; n=noise.noise(p*7)
            if vi>=npan: c=BZ
            elif vi>=nbase:
                if not front: c=VERSO
                elif u<FIL or vv<FIL: c=FILC
                elif u<BORDA or vv<BORDA: c=mix(PB,(0.32,0.32,0.34),0.5+0.5*n)
                else: c=mix(PC,(0.25,0.245,0.27),0.5+0.5*n)
                if front: c=mix(c,(0.05,0.05,0.06),0.45*sstep(0.92,0.955,c0.z))
            elif f.material_index==3: c=(0.10,0.065,0.04)
            elif B0<c0.z<B1:
                e=min(c0.z-B0,B1-c0.z); c=mix(BELTE,BELT,sstep(0,0.005,e)); c=mix(c,(0.28,0.18,0.10),0.35+0.35*n)
            else:
                c=mix(PANT,PANT2,0.5+0.5*n)
                if c0.z>B1: c=mix(c,(0.04,0.04,0.045),0.6)
            ca.data[li].color=(*lin(c),1)
def criar_ossos():
    rig=bpy.data.objects['Rig_Shadowbound']
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); eb=rig.data.edit_bones
    for side,sd in ((1,'l'),(-1,'r')):
        P=OSSOS[side]; nm=[f'calca_aba_{sd}_{k}' for k in (1,2,3)]
        for x in nm:
            if x not in eb: eb.new(x)
        th=eb['thigh_'+sd]; tgt=th.head.lerp(th.tail,0.5)
        b1,b2,b3=(eb[x] for x in nm)
        b1.use_connect=False; b1.head=P[0]; b1.tail=P[1]; b1.parent=eb['thigh_'+sd]
        b2.head=P[1]; b2.tail=P[2]; b2.parent=b1; b2.use_connect=True
        b3.head=P[2]; b3.tail=P[3]; b3.parent=b2; b3.use_connect=True
        for b in (b1,b2,b3): b.roll=0
    bpy.ops.object.mode_set(mode='OBJECT')
    for sd in ('l','r'):
        for k in (1,2,3): rig.data.bones[f'calca_aba_{sd}_{k}'].use_deform=True
        pb=rig.pose.bones[f'calca_aba_{sd}_1']
        for c in list(pb.constraints): pb.constraints.remove(c)
def pesos(ob):
    me=ob.data; pa=me.attributes['parte']
    W=[]
    for v in me.vertices:
        p=v.co; part=pa.data[v.index].value; s='_l' if p.x>=0 else '_r'; ax=abs(p.x)
        if part in (1,4): w={'pelvis':0.7,'spine_01':0.3}
        elif part in (2,3): w={'pelvis':1.0}
        else:
            z=p.z; th=sstep(0.96,0.74,z); th*=1-(1-sstep(0.0,0.075,ax))*sstep(0.66,0.76,z); kn=sstep(0.62,0.36,z)
            w={'pelvis':1-th,'thigh'+s:th*(1-kn),'calf'+s:th*kn}
        W.append({k:x for k,x in w.items() if x>0.005})
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); nb=[[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]; bm.free()
    for _ in range(4):
        NW=list(W)
        for i in range(len(W)):
            if pa.data[i].value!=0: continue
            acc=dict(W[i]); side='_l' if me.vertices[i].co.x>=0 else '_r'
            for j in nb[i]:
                if pa.data[j].value!=0: continue
                for k,x in W[j].items():
                    if k.endswith(('_l','_r')) and not k.endswith(side): continue
                    acc[k]=acc.get(k,0)+x
            t=sum(acc.values()); NW[i]={k:x/t for k,x in acc.items()}
        W=NW
    from mathutils.bvhtree import BVHTree
    bp=bmesh.new(); bp.from_mesh(me)
    keep=set(v.index for v in bp.verts if pa.data[v.index].value in (0,1))
    bmesh.ops.delete(bp, geom=[f for f in bp.faces if not all(v.index in keep for v in f.verts)], context='FACES')
    bp.faces.ensure_lookup_table(); fidx=[[v.index for v in f.verts] for f in bp.faces]
    # bmesh.ops.delete preserva os índices originais nos vértices restantes? usa o mapa salvo antes
    vmap={}
    for f,ids in zip(bp.faces,fidx): pass
    bvhp=BVHTree.FromBMesh(bp)
    orig=[v.index for v in bp.verts]
    for v in me.vertices:
        pt=pa.data[v.index].value
        if pt not in (2,3): continue
        sd='l' if pt==2 else 'r'
        h=bvhp.find_nearest(v.co)
        if h[0] is None: continue
        acc={}
        for x in fidx[h[2]]:
            for k,val in W[x].items(): acc[k]=acc.get(k,0)+val
        tt=sum(acc.values()); acc={k:val/tt for k,val in acc.items()}
        thw=acc.pop('thigh_'+sd,0.0)
        z=v.co.z; t12=sstep(0.87,0.81,z); t23=sstep(0.775,0.715,z)
        acc[f'calca_aba_{sd}_1']=thw*(1-t12); acc[f'calca_aba_{sd}_2']=thw*t12*(1-t23); acc[f'calca_aba_{sd}_3']=thw*t12*t23
        W[v.index]={k:val for k,val in acc.items() if val>0.003}
    bp.free()
    ob.vertex_groups.clear(); G={}
    for i,w in enumerate(W):
        t=sum(w.values())
        for k,x in w.items():
            if x/t<0.005: continue
            if k not in G: G[k]=ob.vertex_groups.new(name=k)
            G[k].add([i],x/t,'REPLACE')
    rig=bpy.data.objects['Rig_Shadowbound']; ref=bpy.data.objects['SB_Corpo_Pernas']
    ob.parent=rig; ob.matrix_parent_inverse=ref.matrix_parent_inverse.copy(); ob.location=ref.location
    am=ob.modifiers.get('Armature') or ob.modifiers.new('Armature','ARMATURE'); am.object=rig
