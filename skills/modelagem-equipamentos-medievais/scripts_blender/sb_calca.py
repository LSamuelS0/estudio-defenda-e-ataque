
import bpy, bmesh, math
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
H=Vector((0.087,0.02,0.88)); K=Vector((0.12,0.01,0.48)); A=Vector((0.141,0.035,0.09))
def center(z):
    if z>=0.88: return Vector((0.087,0.015,z))
    if z>=0.48: p=K.lerp(H,(z-0.48)/0.40)
    else: p=A.lerp(K,(z-0.09)/0.39)
    return Vector((p.x,p.y-0.005,z))
def pw(z,P):
    if z<=P[0][0]: return P[0][1]
    for (a,A_),(b,B) in zip(P,P[1:]):
        if z<=b: t=(z-a)/(b-a); t=t*t*(3-2*t); return A_+(B-A_)*t
    return P[-1][1]
def sstep(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def build_calca(name='Item_Calca_SB', folds=True):
    old=bpy.data.objects.get(name)
    if old: bpy.data.meshes.remove(old.data)
    srcb=bmesh.new()
    for n,cond in (('SB_Corpo_Pernas',lambda c:True),('SB_Corpo_Canelas',lambda c:True),('SB_Corpo_Torso',lambda c:c.z<1.05)):
        t=bmesh.new(); t.from_mesh(bpy.data.objects[n].data)
        bmesh.ops.delete(t, geom=[f for f in t.faces if not (f.calc_center_median().x>-0.005 and cond(f.calc_center_median()))], context='FACES')
        m=bpy.data.meshes.new('t'); t.to_mesh(m); t.free(); srcb.from_mesh(m); bpy.data.meshes.remove(m)
    bvh=BVHTree.FromBMesh(srcb)
    OFF=[(0.28,0.004),(0.36,0.006),(0.44,0.014),(0.70,0.012),(0.84,0.008),(0.93,0.0045),(1.03,0.004)]
    BAL=[(0.28,0.0),(0.33,0.50),(0.37,0.66),(0.44,0.93),(0.52,0.99),(0.64,0.96),(0.72,1.0),(0.79,0.96),(0.87,0.0),(1.05,0.0)]
    CROTCH=0.76; NA=56; Z=[0.28+0.0075*i for i in range(100)]
    def body_r(c,d):
        hit=bvh.ray_cast(c+d*0.4,-d,0.7); return (0.4-hit[3]) if hit[0] else 0.05
    dirs=[Vector((math.cos(2*math.pi*j/NA),math.sin(2*math.pi*j/NA),0)) for j in range(NA)]
    hem=[body_r(center(0.72),d)+0.012 for d in dirs]
    def r0(z,j,d):
        rb=body_r(center(z),d)+pw(z,OFF); rh=hem[j]*pw(z,BAL)
        r=rb+0.55*max(0.0,rh-rb)   # balão mais contido (calça não tão grossa)
        if d.x<-0.80:   # lado de dentro: acima do gancho chega até o meio (sem V entre as pernas)
            reach=center(z).x/(-d.x)+0.003
            r=max(r, reach*sstep(CROTCH-0.04,CROTCH+0.02,z))
        return r
    R=[[r0(z,j,d) for j,d in enumerate(dirs)] for z in Z]
    for _ in range(8):
        R=[[ (R[i][j]*2+R[i][(j-1)%NA]+R[i][(j+1)%NA]+R[max(0,i-1)][j]+R[min(len(Z)-1,i+1)][j])/6 for j in range(NA)] for i in range(len(Z))]
    bm=bmesh.new(); rows=[]
    for i,z in enumerate(Z):
        c=center(z); ring=[]
        for j,d in enumerate(dirs):
            r=R[i][j]
            if folds and z<1.014:
                th=2*math.pi*j/NA; q=c+d*r
                nz=noise.noise(Vector((math.cos(th)*1.3,math.sin(th)*1.3,z*5)))
                g=sstep(0.30,0.35,z)*sstep(0.50,0.40,z)
                s=math.sin(th*7+2.2*nz); r+=0.0045*g*(abs(s)**0.6)*(1 if s>0 else -0.6)
                k=sstep(0.40,0.47,z)*sstep(0.74,0.62,z)
                rn=1-abs(noise.noise(Vector((q.x*9,q.y*9,q.z*16+q.x*6))))
                r+=0.0060*k*(rn**3)-0.0015*k
                r+=0.0012*sstep(0.62,0.70,z)*sstep(0.93,0.86,z)*noise.noise(q*30)
                r+=0.0007*noise.noise(q*80)
                r+=0.004*sstep(0.966,0.971,z)
            p=c+d*r
            p.x=max(p.x,0.0) if z>CROTCH else max(p.x,0.007)
            ring.append(bm.verts.new(p))
        rows.append(ring)
    for i in range(len(rows)-1):
        for j in range(NA): bm.faces.new((rows[i][j],rows[i][(j+1)%NA],rows[i+1][(j+1)%NA],rows[i+1][j]))
    c=center(Z[-1]); top=[]
    for j,d in enumerate(dirs):
        p=c+d*(body_r(c,d)+0.001); p.z=Z[-1]-0.008; p.x=max(p.x,0.0); top.append(bm.verts.new(p))
    for j in range(NA): bm.faces.new((rows[-1][j],rows[-1][(j+1)%NA],top[(j+1)%NA],top[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    me=bpy.data.meshes.new('h'); bm.to_mesh(me)
    b2=bmesh.new(); b2.from_mesh(me)
    for v in b2.verts: v.co.x*=-1
    bmesh.ops.reverse_faces(b2, faces=b2.faces); m2=bpy.data.meshes.new('h2'); b2.to_mesh(m2); b2.free()
    bm.from_mesh(m2); bpy.data.meshes.remove(m2); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x)<0.0004], dist=0.0006)
    # faces internas da costura do meio (parede em x=0 duplicada) saem
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.x)<0.0004 for v in f.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); srcb.free()
    ob=bpy.data.objects.new(name,me); bpy.data.collections['Shadowbound · Personagem'].objects.link(ob)
    ob.location=bpy.data.objects['SB_Corpo_Pernas'].location
    for p in me.polygons: p.use_smooth=True
    return ob
