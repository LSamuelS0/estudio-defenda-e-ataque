
import bpy, bmesh, math, statistics
from mathutils import Vector, noise, kdtree, Matrix
L={}; exec(bpy.data.texts['sb_roupas_lib.py'].as_string(), L); sstep=L['sstep']; mix=L['mix']; lin=L['lin']
TOP=0.365; CUFF0=0.272; ST0,ST1=0.150,0.188; SOLE_F,SOLE_H=0.020,0.032
def smooth(vs,it,f=0.5):
    for _ in range(it):
        new={}
        for v in vs:
            if v.link_edges: new[v]=v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),f)
        for v,c in new.items(): v.co=c
def sole_h(y): return SOLE_F+(SOLE_H-SOLE_F)*sstep(0.0,0.05,y)
AX={}
def axis(z):
    k=round(z*50)
    while k not in AX and k>-5: k-=1
    return AX.get(k,(0.15,0.03))
def ez(co):
    cx,cy=axis(co.z); th=math.atan2(co.y-cy,co.x-cx)
    return CUFF0+0.012*noise.noise(Vector((math.cos(th)*2.2,math.sin(th)*2.2,0.3)))+0.004*abs(math.sin(th*6))
def toe_f(co): return co.y+0.100-3.2*(co.x-0.165)**2
def costura(co):
    sh=sole_h(co.y)
    a=co.z-sh-0.0045
    zc=(ST0+ST1)/2; b=abs(co.z-zc)-((ST1-ST0)/2-0.0035)
    c=toe_f(co)
    if co.z<sh+0.012 or co.z>0.12: c=math.copysign(1.0,c)
    return (a,b,c)
def build_bota():
    M={}; exec(bpy.data.texts['sb_materiais.py'].as_string(),M); lib=M['criar_biblioteca']()
    rig=bpy.data.objects['Rig_Shadowbound']; rig.data.pose_position='REST'
    col=bpy.data.collections['Shadowbound · Personagem']
    bm=bmesh.new()
    for n,zmax in (('SB_Corpo_Pes',9),('SB_Corpo_Canelas',0.45),('SB_Corpo_Pernas',0.45)):
        t=bmesh.new(); t.from_mesh(bpy.data.objects[n].data)
        bmesh.ops.delete(t, geom=[f for f in t.faces if not (f.calc_center_median().x>0 and f.calc_center_median().z<zmax)], context='FACES')
        bmesh.ops.delete(t, geom=[v for v in t.verts if not v.link_faces], context='VERTS')
        m=bpy.data.meshes.new('t'); t.to_mesh(m); t.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    for v in bm.verts:
        n=v.normal.copy()
        for e in v.link_edges: n+=e.other_vert(v).normal*0.5
        v.co+=n.normalized()*0.010
    me=bpy.data.meshes.new('Item_Bota_Sombria_SB'); bm.to_mesh(me); bm.free()
    old=bpy.data.objects.get('Item_Bota_Sombria_SB')
    if old:
        bk=bpy.data.collections['Shadowbound · Backup (não usar)']
        for c in list(old.users_collection): c.objects.unlink(old)
        bk.objects.link(old); old.name='Item_Bota_Sombria_SB_v2'
    ob=bpy.data.objects.new('Item_Bota_Sombria_SB',me); col.objects.link(ob); ob.location=bpy.data.objects['SB_Corpo_Pes'].location
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    s=ob.modifiers.new('S','SOLIDIFY'); s.thickness=0.025; s.offset=-1; s.use_quality_normals=True
    bpy.ops.object.modifier_apply(modifier='S')
    me.remesh_voxel_size=0.005; bpy.ops.object.voxel_remesh()
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.co.z>TOP: v.co.z=TOP+(v.co.z-TOP)*0.1
    smooth([v for v in bm.verts if v.co.z<0.14],16,0.6); smooth(list(bm.verts),4,0.5); bm.normal_update()
    for v in bm.verts:
        if v.co.y<-0.04 and v.co.z<0.12:
            t=min(1,(-0.04-v.co.y)/0.11); c=Vector((0.163,v.co.y,0.04)); d=v.co-c; d.y=0
            v.co+=d*0.20*t
            if v.co.z>0.025: v.co.z+=0.022*t*(0.5+0.5*min(1,(v.co.z-0.025)/0.04))
            v.co.y-=0.002*t
    smooth([v for v in bm.verts if v.co.y<-0.04 and 0.008<v.co.z<0.12],8,0.5)
    bm.normal_update()
    AX.clear(); tmp={}
    for v in bm.verts: tmp.setdefault(round(v.co.z*50),[]).append(v.co)
    for k,l in tmp.items(): AX[k]=(sum(c.x for c in l)/len(l),sum(c.y for c in l)/len(l))
    # relevo de forma (antes de reduzir): vincos do couro, dobras do cano, vincos do peito do pé
    for v in bm.verts:
        p=v.co; z=p.z; n=v.normal
        hn=Vector((n.x,n.y,0))
        cx,cy=axis(z); th=math.atan2(p.y-cy,p.x-cx); e=ez(p)
        if z>e+0.003 and hn.length>0.3:
            rn=1-abs(noise.noise(Vector((math.cos(th)*2.6,math.sin(th)*2.6,z*3.0))))
            p+=hn.normalized()*(0.0032*rn**3-0.0008)
        elif 0.06<z<e-0.012 and not (ST0-0.006<z<ST1+0.006) and hn.length>0.3:
            rn=1-abs(noise.noise(Vector((math.cos(th)*1.4,math.sin(th)*1.4,z*22+math.cos(th)*1.5))))
            p+=hn.normalized()*(0.0022*rn**4-0.0004)
        if -0.085<p.y<-0.005 and p.z>0.05 and n.z>0.3:
            rn=1-abs(noise.noise(Vector((p.x*6,p.y*38,0.7))))
            p-=n*0.0014*rn**4*min(1,(p.y+0.085)/0.02)
    bm.to_mesh(me); bm.free()
    d=ob.modifiers.new('D','DECIMATE'); d.ratio=0.55; bpy.ops.object.modifier_apply(modifier='D')
    # cortes nítidos nas divisas de material
    bm=bmesh.new(); bm.from_mesh(me)
    campos=[lambda c: c.z-sole_h(c.y), lambda c: c.z-sole_h(c.y)-0.0018,
            lambda c: c.z-ST0, lambda c: c.z-(ST0+0.0012), lambda c: c.z-(ST1-0.0012), lambda c: c.z-ST1,
            lambda c: c.z-ez(c), lambda c: c.z-ez(c)-0.0015]
    for f in campos: M['cortar_por_campo'](bm,f)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>4])
    bm.normal_update()
    for v in bm.verts:
        p=v.co; hn=Vector((v.normal.x,v.normal.y,0))
        if hn.length<0.3: continue
        hn.normalize(); off=0
        if p.z<=sole_h(p.y)+1e-5: off=0.0055                         # vira da sola
        if ST0+0.0012-1e-5<=p.z<=ST1-0.0012+1e-5: off=0.0045           # tira de couro
        e=ez(p)
        if p.z>=e+0.0015-1e-5: off=0.010+0.012*sstep(e,TOP,p.z)       # cano dobrado (lábio nítido)
        p+=hn*off
    sola=[v for v in bm.verts if v.co.z<=sole_h(v.co.y)+0.0019]
    for _ in range(4):
        new={}
        for v in sola:
            nb=[e.other_vert(v) for e in v.link_edges if e.other_vert(v) in sola_set] if False else [e.other_vert(v) for e in v.link_edges if e.other_vert(v).co.z<=sole_h(e.other_vert(v).co.y)+0.0019]
            if len(nb)<2: continue
            c=sum((u.co for u in nb),Vector())/len(nb); q=v.co.lerp(c,0.5); q.z=v.co.z; new[v]=q
        for v,q in new.items(): v.co=q
    for v in bm.verts:
        if v.co.z>TOP-0.004:
            cx,cy=axis(v.co.z-0.01); dd=Vector((v.co.x-cx,v.co.y-cy,0)); v.co.x=cx+dd.x*0.93; v.co.y=cy+dd.y*0.93
    bm.to_mesh(me); bm.free()
    nbody=len(me.vertices)
    from mathutils.bvhtree import BVHTree
    bmt=bmesh.new(); bmt.from_mesh(me); bvh=BVHTree.FromBMesh(bmt); bmt.free()
    zc=(ST0+ST1)/2; cx,cy=axis(zc)
    h=bvh.ray_cast(Vector((cx+0.3,cy-0.02,zc)),Vector((-1,0.08,0)).normalized(),1.0)
    p0,nrm=h[0],h[1]; nrm=Vector((nrm.x,nrm.y,0)).normalized(); up=Vector((0,0,1)); tg=up.cross(nrm)
    bm=bmesh.new(); bm.from_mesh(me)
    def rr(w,hh,r,n=5):
        pts=[]
        for qx,qz,a0 in ((w-r,hh-r,0),(-(w-r),hh-r,90),(-(w-r),-(hh-r),180),(w-r,-(hh-r),270)):
            for s_ in range(n+1):
                a=math.radians(a0+90*s_/n); pts.append((qx+r*math.cos(a),qz+r*math.sin(a)))
        return pts
    def P(x,z,o): return p0+tg*x+up*z+nrm*o
    O=rr(0.013,0.015,0.0035); I=rr(0.0085,0.0105,0.0018)
    Of=[bm.verts.new(P(x,z,0.0045)) for x,z in O]; If=[bm.verts.new(P(x,z,0.0045)) for x,z in I]
    Ob=[bm.verts.new(P(x,z,0.0010)) for x,z in O]; Ib=[bm.verts.new(P(x,z,0.0010)) for x,z in I]
    nn=len(O); fs=[]
    for a in range(nn):
        b=(a+1)%nn
        fs+=[bm.faces.new((Of[a],Of[b],If[b],If[a])),bm.faces.new((Ob[b],Ob[a],Ib[a],Ib[b])),bm.faces.new((Ob[a],Ob[b],Of[b],Of[a])),bm.faces.new((If[a],If[b],Ib[b],Ib[a]))]
    pv=[bm.verts.new(P(x,z,o)) for o in (0.0015,0.0058) for x,z in ((-0.0014,-0.0105),(0.0014,-0.0105),(0.0014,0.0105),(-0.0014,0.0105))]
    for f in [(0,1,2,3),(5,4,7,6),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]: fs.append(bm.faces.new([pv[i] for i in f]))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    bm.to_mesh(me); bm.free()
    # materiais por face
    me.materials.clear()
    for k in ('couro','tecido','sola','metal'): me.materials.append(lib[k])
    for f in me.polygons:
        c=f.center
        if f.vertices[0]>=nbody: f.material_index=3
        elif c.z<sole_h(c.y)+1e-4: f.material_index=2
        elif c.z>ez(c): f.material_index=1
        else: f.material_index=0
    pintar_bota(ob)
    M['atributos_padrao'](ob, costura)
    bm=bmesh.new(); bm.from_mesh(me); m2=me.copy(); b2=bmesh.new(); b2.from_mesh(m2)
    for v in b2.verts: v.co.x*=-1
    bmesh.ops.reverse_faces(b2, faces=b2.faces); b2.to_mesh(m2); b2.free(); bm.from_mesh(m2); bpy.data.meshes.remove(m2)
    bm.to_mesh(me); bm.free()
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    pesos_bota(ob)
    rig.data.pose_position='POSE'
    return ob
def pintar_bota(ob):
    me=ob.data
    if 'Col' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Col'])
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    BR=(0.235,0.155,0.105); BRL=(0.36,0.25,0.17); HEEL=(0.19,0.125,0.085); ST=(0.30,0.19,0.115)
    CF=(0.21,0.21,0.225); CFI=(0.11,0.11,0.12); SO=(0.085,0.07,0.06); SOB=(0.055,0.045,0.04); BZ=(0.50,0.34,0.16)
    for f in me.polygons:
        mi=f.material_index
        for li in f.loop_indices:
            v=me.vertices[me.loops[li].vertex_index]; p=v.co; n=noise.noise(p*9)
            if mi==3: c=BZ
            elif mi==2: c=SOB if v.normal.z<-0.6 else SO
            elif mi==1: c=CFI if p.z>TOP-0.004 else mix(CF,(0.17,0.17,0.185),0.5+0.5*n)
            else:
                if ST0<f.center.z<ST1: c=ST
                else:
                    c=mix(BR,(0.20,0.135,0.09),0.5+0.5*n)
                    toe=sstep(-0.02,-0.12,p.y)*sstep(0.13,0.06,p.z)*max(0,v.normal.z+0.3)
                    c=mix(c,BRL,0.75*toe)
                    c=mix(c,HEEL,0.6*sstep(0.04,0.09,p.y)*sstep(0.12,0.05,p.z))
            ca.data[li].color=(*lin(c),1)
def pesos_bota(ob):
    me=ob.data; pts=[]
    for n in ('SB_Corpo_Pes','SB_Corpo_Canelas'):
        s=bpy.data.objects[n]; gn={g.index:g.name for g in s.vertex_groups}
        for v in s.data.vertices: pts.append((v.co.copy(),{gn[g.group]:g.weight for g in v.groups}))
    kd=kdtree.KDTree(len(pts))
    for i,(c,_) in enumerate(pts): kd.insert(c,i)
    kd.balance()
    W=[]
    for v in me.vertices:
        sd_='_l' if v.co.x>0 else '_r'; allow={'foot'+sd_,'ball'+sd_,'calf'+sd_}; acc={}
        for co,i,dist in kd.find_n(v.co,8):
            for k,w in pts[i][1].items():
                if k in allow: acc[k]=acc.get(k,0)+w/(dist+0.005)
        if not acc: acc={'calf'+sd_:1}
        if v.co.z>0.22: acc={'calf'+sd_:1}
        t=sum(acc.values()); W.append({k:x/t for k,x in acc.items()})
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); nb=[[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]; bm.free()
    for _ in range(3):
        NW=[]
        for i,w in enumerate(W):
            acc=dict(w); s=list(w)[0][-2:]
            for j in nb[i]:
                for k,x in W[j].items():
                    if k.endswith(s): acc[k]=acc.get(k,0)+x
            t=sum(acc.values()); NW.append({k:x/t for k,x in acc.items()})
        W=NW
    ob.vertex_groups.clear(); G={}
    for i,w in enumerate(W):
        for k,x in w.items():
            if x<0.01: continue
            if k not in G: G[k]=ob.vertex_groups.new(name=k)
            G[k].add([i],x,'REPLACE')
    rig=bpy.data.objects['Rig_Shadowbound']; ref=bpy.data.objects['SB_Corpo_Pes']
    ob.parent=rig; ob.matrix_parent_inverse=ref.matrix_parent_inverse.copy(); ob.location=ref.location
    am=ob.modifiers.get('Armature') or ob.modifiers.new('Armature','ARMATURE'); am.object=rig
