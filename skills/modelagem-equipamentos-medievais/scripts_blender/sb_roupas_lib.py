
import bpy, bmesh, math
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
def sstep(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def pw(z,P):
    if z<=P[0][0]: return P[0][1]
    for (a,A_),(b,B) in zip(P,P[1:]):
        if z<=b: t=(z-a)/(b-a); t=t*t*(3-2*t); return A_+(B-A_)*t
    return P[-1][1]
def body_bvh(names, cond=lambda c:True):
    bm=bmesh.new()
    for n in names:
        t=bmesh.new(); t.from_mesh(bpy.data.objects[n].data)
        bmesh.ops.delete(t, geom=[f for f in t.faces if not cond(f.calc_center_median())], context='FACES')
        m=bpy.data.meshes.new('t'); t.to_mesh(m); t.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)
    b=BVHTree.FromBMesh(bm); bm.free(); return b
def ray_r(bvh,c,d,far=0.5,default=0.05):
    h=bvh.ray_cast(c+d*far,-d,far*1.8); return (far-h[3]) if h[0] else default
def tube(bm, frames, rfun, NA=48, a0=0.0, a1=2*math.pi, closed=True, smooth=4):
    """frames: lista de (c,u,v). rfun(i,j,c,d,th)->raio. Retorna grade de vértices."""
    angs=[a0+(a1-a0)*j/(NA if closed else NA-1) for j in range(NA)]
    R=[[rfun(i,j,c,math.cos(a)*u+math.sin(a)*v,a) for j,a in enumerate(angs)] for i,(c,u,v) in enumerate(frames)]
    n=len(frames)
    for _ in range(smooth):
        R2=[]
        for i in range(n):
            row=[]
            for j in range(NA):
                jl=(j-1)%NA if closed else max(0,j-1); jr=(j+1)%NA if closed else min(NA-1,j+1)
                row.append((R[i][j]*2+R[i][jl]+R[i][jr]+R[max(0,i-1)][j]+R[min(n-1,i+1)][j])/6)
            R2.append(row)
        R=R2
    G=[[bm.verts.new(c+(math.cos(a)*u+math.sin(a)*v)*R[i][j]) for j,a in enumerate(angs)] for i,(c,u,v) in enumerate(frames)]
    for i in range(n-1):
        for j in range(NA if closed else NA-1):
            k=(j+1)%NA
            bm.faces.new((G[i][j],G[i][k],G[i+1][k],G[i+1][j]))
    return G,R,angs
def fold_rim(bm, ring, target_fn, depth):
    """dobra a borda para dentro: novo anel até encostar no corpo (target_fn(p)->ponto)."""
    new=[bm.verts.new(target_fn(v.co)) for v in ring]
    n=len(ring)
    for j in range(n):
        k=(j+1)%n; bm.faces.new((ring[j],ring[k],new[k],new[j]))
    return new
def lin(c): return tuple(((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def vcol_mat(me, name, rough=0.8):
    mat=bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.use_nodes=True
    nt=mat.node_tree; bsdf=nt.nodes.get('Principled BSDF')
    at=nt.nodes.get('Col') or nt.nodes.new('ShaderNodeVertexColor'); at.name='Col'; at.layer_name='Col'
    nt.links.new(at.outputs['Color'],bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value=rough
    me.materials.clear(); me.materials.append(mat)
def new_obj(name, bm):
    old=bpy.data.objects.get(name)
    if old: bpy.data.meshes.remove(old.data)
    me=bpy.data.meshes.new(name); bm.to_mesh(me)
    ob=bpy.data.objects.new(name,me); bpy.data.collections['Shadowbound · Personagem'].objects.link(ob)
    ref=bpy.data.objects['SB_Corpo_Torso']; ob.location=ref.location
    for p in me.polygons: p.use_smooth=True
    return ob
def convexity(me):
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.normal_update()
    out=[0.0]*len(bm.verts); nrm=[None]*len(bm.verts)
    for v in bm.verts:
        nrm[v.index]=v.normal.copy()
        if v.link_edges:
            c=sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges); out[v.index]=(v.co-c).dot(v.normal)
    bm.free(); return out,nrm
