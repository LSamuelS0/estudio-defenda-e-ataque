
import bpy, math
# ===== Biblioteca padrão de materiais dos equipamentos (EQ_*) =====
# Todos leem: "Col" (cor pintada, canto/vértice), "P0" (posição de repouso em metros -> textura não "nada" na animação),
# "Conv" (convexidade -1..1: bordas gastas / cavidades), "Costura" (vetor: 3 campos de distância assinada até costuras, 1.0 = sem costura).
def _n(nt,t,loc,**kw):
    n=nt.nodes.new(t); n.location=loc
    for k,v in kw.items(): setattr(n,k,v)
    return n
def _in(n,name,typ=None):
    for s in n.inputs:
        if s.name==name and (typ is None or s.type==typ): return s
    raise KeyError(name)
def _out(n,name,typ=None):
    for s in n.outputs:
        if s.name==name and (typ is None or s.type==typ): return s
    raise KeyError(name)
def _math(nt,op,a,b=None,loc=(0,0),clamp=False):
    m=_n(nt,'ShaderNodeMath',loc); m.operation=op; m.use_clamp=clamp
    L=nt.links
    if isinstance(a,(int,float)): m.inputs[0].default_value=a
    else: L.new(a,m.inputs[0])
    if b is not None:
        if isinstance(b,(int,float)): m.inputs[1].default_value=b
        else: L.new(b,m.inputs[1])
    return m.outputs[0]
def _range(nt,v,a,b,c,d,loc=(0,0)):
    m=_n(nt,'ShaderNodeMapRange',loc); nt.links.new(v,_in(m,'Value','VALUE'))
    _in(m,'From Min','VALUE').default_value=a; _in(m,'From Max','VALUE').default_value=b
    _in(m,'To Min','VALUE').default_value=c; _in(m,'To Max','VALUE').default_value=d
    return _out(m,'Result','VALUE')
def _mixc(nt,fac,a,b,loc=(0,0),blend='MIX'):
    m=_n(nt,'ShaderNodeMix',loc); m.data_type='RGBA'; m.blend_type=blend
    L=nt.links
    if isinstance(fac,(int,float)): _in(m,'Factor','VALUE').default_value=fac
    else: L.new(fac,_in(m,'Factor','VALUE'))
    for s,v in ((_in(m,'A','RGBA'),a),(_in(m,'B','RGBA'),b)):
        if isinstance(v,tuple): s.default_value=(*v,1) if len(v)==3 else v
        else: L.new(v,s)
    return _out(m,'Result','RGBA')
def _attr(nt,name,loc):
    a=_n(nt,'ShaderNodeAttribute',loc); a.attribute_name=name; a.attribute_type='GEOMETRY'; return a
def _noise(nt,vec,scale,detail=2,rough=0.5,dist=0.0,loc=(0,0)):
    n=_n(nt,'ShaderNodeTexNoise',loc); nt.links.new(vec,_in(n,'Vector'))
    _in(n,'Scale').default_value=scale; _in(n,'Detail').default_value=detail; _in(n,'Roughness').default_value=rough; _in(n,'Distortion').default_value=dist
    return _out(n,'Factor')
def _voronoi(nt,vec,scale,loc=(0,0),feature='F1'):
    n=_n(nt,'ShaderNodeTexVoronoi',loc); n.feature=feature; nt.links.new(vec,_in(n,'Vector')); _in(n,'Scale').default_value=scale
    return _out(n,'Distance')
def _wave(nt,vec,scale,axis='X',dist=0.0,loc=(0,0)):
    n=_n(nt,'ShaderNodeTexWave',loc); n.wave_type='BANDS'; n.bands_direction=axis
    nt.links.new(vec,_in(n,'Vector')); _in(n,'Scale').default_value=scale; _in(n,'Distortion').default_value=dist; _in(n,'Detail').default_value=1.0
    return _out(n,'Factor')
def _base(name):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    out=_n(nt,'ShaderNodeOutputMaterial',(1400,0)); bs=_n(nt,'ShaderNodeBsdfPrincipled',(1100,0))
    nt.links.new(bs.outputs[0],out.inputs[0])
    col=_attr(nt,'Col',(-1200,300)); p0=_attr(nt,'P0',(-1200,0)); cv=_attr(nt,'Conv',(-1200,-250)); cs=_attr(nt,'Costura',(-1200,-450))
    ao=_n(nt,'ShaderNodeAmbientOcclusion',(-900,500)); _in(ao,'Distance').default_value=0.035; ao.samples=16
    bump=_n(nt,'ShaderNodeBump',(800,-300)); nt.links.new(bump.outputs[0],_in(bs,'Normal'))
    return m,nt,bs,_out(col,'Color'),_out(p0,'Vector'),_out(cv,'Factor'),_out(cs,'Vector'),_out(ao,'AO'),bump
def _costura(nt,p0,cs,period=0.0050,width=0.00055):
    sep=_n(nt,'ShaderNodeSeparateXYZ',(-900,-450)); nt.links.new(cs,sep.inputs[0])
    d=_math(nt,'MINIMUM',_math(nt,'ABSOLUTE',sep.outputs[0]),_math(nt,'MINIMUM',_math(nt,'ABSOLUTE',sep.outputs[1]),_math(nt,'ABSOLUTE',sep.outputs[2])))
    line=_range(nt,d,width*0.6,width*1.3,1,0)
    groove=_range(nt,d,0.0,width*2.6,1,0)
    sx=_n(nt,'ShaderNodeSeparateXYZ',(-900,-650)); nt.links.new(p0,sx.inputs[0])
    k=2*math.pi/period
    s1=_math(nt,'SINE',_math(nt,'MULTIPLY',_math(nt,'ADD',sx.outputs[0],sx.outputs[1]),k))
    s2=_math(nt,'SINE',_math(nt,'MULTIPLY',_math(nt,'SUBTRACT',sx.outputs[0],sx.outputs[1]),k))
    s3=_math(nt,'SINE',_math(nt,'MULTIPLY',sx.outputs[2],k*0.7))
    dash=_math(nt,'GREATER_THAN',_math(nt,'MULTIPLY',_math(nt,'MULTIPLY',s1,s2),_math(nt,'ADD',s3,1.6)),0.0)
    return _math(nt,'MULTIPLY',line,dash), groove
def _ao_mix(nt,base,ao,strength):
    f=_range(nt,ao,0,1,1-strength,1)
    return _mixc(nt,1.0,base,_n(nt,'ShaderNodeCombineColor',(0,0)) and base,blend='MIX') if False else _mul_col(nt,base,f)
def _mul_col(nt,c,f):
    m=_n(nt,'ShaderNodeMix',(600,400)); m.data_type='RGBA'; m.blend_type='MULTIPLY'; _in(m,'Factor','VALUE').default_value=1.0
    nt.links.new(c,_in(m,'A','RGBA'))
    cc=_n(nt,'ShaderNodeCombineColor',(450,450)); 
    for i in range(3): nt.links.new(f,cc.inputs[i])
    nt.links.new(cc.outputs[0],_in(m,'B','RGBA')); return _out(m,'Result','RGBA')
def mat_couro():
    m,nt,bs,col,p0,cv,cs,ao,bump=_base('EQ_Couro')
    grain=_range(nt,_voronoi(nt,p0,380,feature='F1'),0.0,0.75,1,0)          # granulação fina (poros)
    crz=_noise(nt,p0,26,6,0.6,0.25); ridge=_range(nt,_math(nt,'ABSOLUTE',_math(nt,'SUBTRACT',crz,0.5)),0.0,0.05,0,1)   # vincos finos
    tone=_range(nt,_noise(nt,p0,6,3,0.5),0.3,0.7,0.86,1.12)
    scuff=_math(nt,'MULTIPLY',_range(nt,_noise(nt,p0,38,3,0.55),0.56,0.66,0,1),_range(nt,cv,0.1,0.8,0,1),clamp=True)
    st,gr=_costura(nt,p0,cs)
    c=_mul_col(nt,col,tone)
    c=_mul_col(nt,c,_range(nt,ridge,0,1,0.84,1))
    c=_mixc(nt,_math(nt,'MULTIPLY',scuff,0.30),c,_mixc(nt,1.0,c,(1.5,1.4,1.3),blend='MULTIPLY'))
    c=_mul_col(nt,c,_range(nt,cv,-1,0,0.7,1))
    c=_mul_col(nt,c,_range(nt,gr,0,1,1,0.6))
    c=_mixc(nt,_math(nt,'MULTIPLY',st,0.85),c,(0.34,0.26,0.18))
    c=_mul_col(nt,c,_range(nt,ao,0,1,0.55,1))
    nt.links.new(c,_in(bs,'Base Color'))
    r=_math(nt,'ADD',_math(nt,'ADD',_range(nt,tone,0.86,1.12,0.72,0.58),_math(nt,'MULTIPLY',scuff,0.15)),_math(nt,'MULTIPLY',st,0.2))
    nt.links.new(r,_in(bs,'Roughness'))
    h=_math(nt,'ADD',_math(nt,'MULTIPLY',grain,0.3),_math(nt,'MULTIPLY',ridge,0.3))
    h=_math(nt,'ADD',_math(nt,'SUBTRACT',h,_math(nt,'MULTIPLY',gr,0.5)),_math(nt,'MULTIPLY',st,0.6))
    nt.links.new(h,_in(bump,'Height')); _in(bump,'Strength').default_value=0.6; _in(bump,'Distance').default_value=0.0011
    _in(bs,'Specular IOR Level').default_value=0.45
    return m
def mat_tecido():
    m,nt,bs,col,p0,cv,cs,ao,bump=_base('EQ_Tecido')
    wx=_wave(nt,p0,95,'X',1.2); wz=_wave(nt,p0,95,'Z',1.2); wy=_wave(nt,p0,95,'Y',1.2)
    weave=_math(nt,'MULTIPLY',_math(nt,'ADD',wx,wy),wz)
    vm=_n(nt,'ShaderNodeVectorMath',(-1000,-800)); vm.operation='MULTIPLY'
    nt.links.new(p0,vm.inputs[0]); vm.inputs[1].default_value=(1.0,1.0,0.08)
    fib=_noise(nt,vm.outputs[0],520,3,0.65)   # urdidura: fibras alongadas na vertical
    fold=_noise(nt,p0,14,4,0.55,0.4); fridge=_range(nt,_math(nt,'ABSOLUTE',_math(nt,'SUBTRACT',fold,0.5)),0,0.22,0,1)
    tone=_range(nt,_noise(nt,p0,4,3,0.5),0.3,0.7,0.88,1.10)
    st,gr=_costura(nt,p0,cs,period=0.006)
    c=_mul_col(nt,col,tone)
    c=_mul_col(nt,c,_range(nt,weave,0,2,0.985,1.01))
    c=_mul_col(nt,c,_range(nt,fridge,0,1,0.92,1))
    c=_mul_col(nt,c,_range(nt,fib,0.3,0.7,0.94,1.04))
    mot=_noise(nt,p0,6,4,0.55,0.2)   # desgaste pintado (manchas claras nas partes salientes)
    wear=_math(nt,'MULTIPLY',_range(nt,mot,0.50,0.70,0,1),_range(nt,cv,-0.2,0.6,0.3,1),clamp=True)
    c=_mixc(nt,_math(nt,'MULTIPLY',wear,0.35),c,_mixc(nt,1.0,c,(1.55,1.5,1.6),blend='MULTIPLY'))
    c=_mul_col(nt,c,_range(nt,cv,-1,0,0.58,1))
    c=_mixc(nt,_math(nt,'MULTIPLY',_range(nt,cv,0.3,1,0,1),0.25),c,_mixc(nt,1.0,c,(1.35,1.35,1.35),blend='MULTIPLY'))
    c=_mul_col(nt,c,_range(nt,gr,0,1,1,0.7))
    c=_mixc(nt,_math(nt,'MULTIPLY',st,0.5),c,(0.14,0.14,0.15))
    c=_mul_col(nt,c,_range(nt,ao,0,1,0.5,1))
    nt.links.new(c,_in(bs,'Base Color'))
    nt.links.new(_range(nt,fib,0.3,0.7,0.86,0.96),_in(bs,'Roughness'))
    _in(bs,'Sheen Weight').default_value=0.10; _in(bs,'Sheen Roughness').default_value=0.5; _in(bs,'Specular IOR Level').default_value=0.3
    h=_math(nt,'ADD',_math(nt,'ADD',_math(nt,'MULTIPLY',weave,0.025),_math(nt,'MULTIPLY',fib,0.22)),_math(nt,'MULTIPLY',fridge,0.22))
    h=_math(nt,'ADD',_math(nt,'SUBTRACT',h,_math(nt,'MULTIPLY',gr,0.4)),_math(nt,'MULTIPLY',st,0.4))
    nt.links.new(h,_in(bump,'Height')); _in(bump,'Strength').default_value=0.5; _in(bump,'Distance').default_value=0.0015
    return m
def mat_metal():
    m,nt,bs,col,p0,cv,cs,ao,bump=_base('EQ_Metal')
    pit=_range(nt,_voronoi(nt,p0,900),0,0.5,0,1)
    var=_noise(nt,p0,60,3,0.6)
    patina=_math(nt,'ADD',_range(nt,ao,0.4,1,1,0),_math(nt,'MULTIPLY',_range(nt,var,0.55,0.75,0,1),0.4),clamp=True)
    edge=_range(nt,cv,0.2,1,0,1)
    c=_mixc(nt,_math(nt,'MULTIPLY',patina,0.7),col,(0.11,0.10,0.07))
    c=_mixc(nt,_math(nt,'MULTIPLY',edge,0.6),c,_mixc(nt,1.0,col,(1.45,1.35,1.2),blend='MULTIPLY'))
    nt.links.new(c,_in(bs,'Base Color'))
    nt.links.new(_range(nt,patina,0,1,0.85,0.35),_in(bs,'Metallic'))
    nt.links.new(_math(nt,'ADD',_range(nt,var,0.3,0.7,0.30,0.48),_math(nt,'MULTIPLY',patina,0.3)),_in(bs,'Roughness'))
    nt.links.new(_math(nt,'MULTIPLY',pit,1.0),_in(bump,'Height')); _in(bump,'Strength').default_value=0.15; _in(bump,'Distance').default_value=0.0005
    return m
def mat_sola():
    m,nt,bs,col,p0,cv,cs,ao,bump=_base('EQ_Sola')
    layers=_wave(nt,p0,70,'Z',0.6); fine=_noise(nt,p0,260,3,0.6)
    st,gr=_costura(nt,p0,cs)
    c=_mul_col(nt,col,_range(nt,layers,0,1,0.85,1.08))
    c=_mixc(nt,_math(nt,'MULTIPLY',_range(nt,cv,0.3,1,0,1),0.5),c,_mixc(nt,1.0,c,(1.8,1.7,1.6),blend='MULTIPLY'))
    c=_mul_col(nt,c,_range(nt,ao,0,1,0.5,1))
    nt.links.new(c,_in(bs,'Base Color'))
    nt.links.new(_range(nt,fine,0.3,0.7,0.78,0.92),_in(bs,'Roughness'))
    nt.links.new(_math(nt,'ADD',_math(nt,'MULTIPLY',layers,0.4),_math(nt,'MULTIPLY',fine,0.3)),_in(bump,'Height'))
    _in(bump,'Strength').default_value=0.45; _in(bump,'Distance').default_value=0.0012
    return m
def mat_madeira():
    m,nt,bs,col,p0,cv,cs,ao,bump=_base('EQ_Madeira')
    veio=_wave(nt,p0,55,'Z',7.0); fine=_noise(nt,p0,180,4,0.6)
    c=_mixc(nt,_range(nt,veio,0,1,0,1),col,_mixc(nt,1.0,col,(0.62,0.55,0.48),blend='MULTIPLY'))
    c=_mul_col(nt,c,_range(nt,fine,0.3,0.7,0.9,1.08))
    c=_mul_col(nt,c,_range(nt,ao,0,1,0.55,1))
    nt.links.new(c,_in(bs,'Base Color'))
    nt.links.new(_range(nt,fine,0.3,0.7,0.55,0.72),_in(bs,'Roughness'))
    nt.links.new(_math(nt,'ADD',_math(nt,'MULTIPLY',veio,0.5),_math(nt,'MULTIPLY',fine,0.2)),_in(bump,'Height'))
    _in(bump,'Strength').default_value=0.35; _in(bump,'Distance').default_value=0.001
    return m
def criar_biblioteca():
    return {'couro':mat_couro(),'tecido':mat_tecido(),'metal':mat_metal(),'sola':mat_sola(),'madeira':mat_madeira()}
# ---------- atributos por peça ----------
def atributos_padrao(ob, costura_fn=None):
    """grava P0 (repouso) e Conv (convexidade); Costura via costura_fn(co)->(a,b,c)."""
    import bmesh, statistics
    from mathutils import Vector
    me=ob.data
    for nm,typ in (('P0','FLOAT_VECTOR'),('Conv','FLOAT'),('Costura','FLOAT_VECTOR')):
        if nm in me.attributes: me.attributes.remove(me.attributes[nm])
        me.attributes.new(nm,typ,'POINT')
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.normal_update()
    conv=[0.0]*len(bm.verts)
    for v in bm.verts:
        if v.link_edges:
            c=sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges); conv[v.index]=(v.co-c).dot(v.normal)
    bm.free()
    sd=statistics.pstdev(conv) or 1e-5
    P=me.attributes['P0'].data; C=me.attributes['Conv'].data; S=me.attributes['Costura'].data
    for v in me.vertices:
        P[v.index].vector=v.co; C[v.index].value=max(-1,min(1,conv[v.index]/(2.5*sd)))
        S[v.index].vector=costura_fn(v.co) if costura_fn else (1,1,1)
# ---------- corte por campo (bordas nítidas entre materiais) ----------
def cortar_por_campo(bm, f):
    import bmesh
    vals={v:f(v.co) for v in bm.verts}; novos=[]
    for e in list(bm.edges):
        a,b=e.verts; fa,fb=vals[a],vals[b]
        if (fa<0)!=(fb<0):
            t=fa/(fa-fb)
            if t<0.04: vals[a]=0.0; a.co=a.co.lerp(b.co,t); continue
            if t>0.96: vals[b]=0.0; b.co=a.co.lerp(b.co,t); continue
            ne,nv=bmesh.utils.edge_split(e,a,t); vals[nv]=0.0; novos.append(nv)
    if novos: bmesh.ops.connect_verts(bm, verts=novos)
    return novos
# ---------- assar texturas para o Godot ----------
def assar(ob, pasta, res=1024, margem=8):
    import os
    os.makedirs(pasta,exist_ok=True)
    sc=bpy.context.scene; eng=sc.render.engine; sc.render.engine='CYCLES'; samp=sc.cycles.samples; sc.cycles.samples=16
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    me=ob.data
    if 'UVBake' not in me.uv_layers:
        uv=me.uv_layers.new(name='UVBake'); me.uv_layers.active=uv
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.006)
        bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers.active=me.uv_layers['UVBake']
    base=ob.name.replace('Item_','').lower()
    mods=[m for m in ob.modifiers if m.type=='ARMATURE']
    rig=mods[0].object if mods else None; pp=rig.data.pose_position if rig else None
    if rig: rig.data.pose_position='REST'
    out={}
    for passe,tipo,cs in (('albedo','DIFFUSE','sRGB'),('rugosidade','ROUGHNESS','Non-Color'),('normal','NORMAL','Non-Color'),('ao','AO','Non-Color'),('metalico','EMIT','Non-Color')):
        img=bpy.data.images.get(f'{base}_{passe}') or bpy.data.images.new(f'{base}_{passe}',res,res,alpha=False)
        img.colorspace_settings.name=cs
        tmp=[]
        for mat in me.materials:
            nt=mat.node_tree; n=nt.nodes.new('ShaderNodeTexImage'); n.image=img; nt.nodes.active=n; tmp.append((mat,n))
            if passe=='metalico':
                bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; outn=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
                em=nt.nodes.new('ShaderNodeEmission'); tmp.append((mat,em))
                ms=_in(bs,'Metallic')
                if ms.is_linked: nt.links.new(ms.links[0].from_socket,em.inputs['Strength']); em.inputs['Color'].default_value=(1,1,1,1)
                else: em.inputs['Color'].default_value=(ms.default_value,)*3+(1,)
                mat['_old_link']=1; nt.links.new(em.outputs[0],outn.inputs[0])
        kw=dict(type=tipo,margin=margem,use_clear=True)
        if tipo=='DIFFUSE': kw['pass_filter']={'COLOR'}
        if tipo=='NORMAL': kw['normal_space']='TANGENT'
        sc.cycles.samples=16 if tipo=='AO' else 1
        bpy.ops.object.bake(**kw)
        for mat,n in tmp:
            nt=mat.node_tree
            if n.type=='EMISSION':
                bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; outn=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
                nt.nodes.remove(n); nt.links.new(bs.outputs[0],outn.inputs[0])
            else: nt.nodes.remove(n)
        p=os.path.join(pasta,f'{base}_{passe}.png'); img.filepath_raw=p; img.file_format='PNG'; img.save(); out[passe]=img
    if rig: rig.data.pose_position=pp
    sc.render.engine=eng; sc.cycles.samples=samp
    # material para o jogo (1 material, texturas)
    gm=bpy.data.materials.get('JOGO_'+base) or bpy.data.materials.new('JOGO_'+base); gm.use_nodes=True; nt=gm.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); o.location=(600,0); bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.location=(300,0); nt.links.new(bs.outputs[0],o.inputs[0])
    uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map='UVBake'; uvn.location=(-700,0)
    def tex(img,y):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.location=(-400,y); nt.links.new(uvn.outputs[0],t.inputs[0]); return t
    a=tex(out['albedo'],300); nt.links.new(a.outputs[0],_in(bs,'Base Color'))
    r=tex(out['rugosidade'],0); nt.links.new(r.outputs[0],_in(bs,'Roughness'))
    mt=tex(out['metalico'],-150); nt.links.new(mt.outputs[0],_in(bs,'Metallic'))
    nn=tex(out['normal'],-400); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map='UVBake'; nm.location=(0,-400)
    nt.links.new(nn.outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],_in(bs,'Normal'))
    ao=tex(out['ao'],-650); ao.label='AO (Godot: ao_texture)'
    return gm

import bpy, bmesh, math
def uv_por_regioes(ob, seam_fn, margem=0.004):
    """marca costuras: divisas de 'parte' + seam_fn(edge)->bool, e desdobra (conformal)."""
    me=ob.data; pa=me.attributes['parte']
    bm=bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        a,b=e.verts
        mats=set(f.material_index for f in e.link_faces)
        e.seam = len(mats)>1 or seam_fn(e) or (not e.is_manifold and not e.is_boundary)
    bm.to_mesh(me); bm.free()
    if 'UVBake' in me.uv_layers: me.uv_layers.remove(me.uv_layers['UVBake'])
    uv=me.uv_layers.new(name='UVBake'); me.uv_layers.active=uv
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='CONFORMAL', margin=margem)
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=margem, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    bm=bmesh.new(); bm.from_mesh(me); lay=bm.loops.layers.uv['UVBake']
    import bmesh as B
    isl=0; seen=set()
    for f in bm.faces:
        if f.index in seen: continue
        isl+=1; st=[f]
        while st:
            g=st.pop()
            if g.index in seen: continue
            seen.add(g.index)
            for e in g.edges:
                if e.seam: continue
                for h in e.link_faces:
                    if h.index not in seen: st.append(h)
    bm.free(); return isl
