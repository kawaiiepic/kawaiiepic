import bpy,math,random,sys
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    dev='CPU'
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in ('HIP','OPTIX','CUDA'):
            try: p.compute_device_type=t
            except TypeError: continue
            p.get_devices()
            g=[d for d in p.devices if d.type==t]
            if g:
                for d in p.devices: d.use=d.type==t
                sc.cycles.device='GPU';dev=t;break
    except Exception as e: print(e)
    print('DEVICE',dev,bpy.app.version_string)
    sc.cycles.use_denoising=True
    try: sc.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: pass
    sc.view_settings.view_transform='AgX'
    return sc
def mat(name,col,rough=.8,metal=0,emit=None,power=0,noise=0,scale=6,bump=0,brick=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=power
    co=n.new('ShaderNodeTexCoord');last=None
    if noise:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=8;l.new(co.outputs['Object'],t.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
        r.color_ramp.elements[0].color=(*[c*(1-noise) for c in col],1);r.color_ramp.elements[1].color=(*[min(1,c*(1+noise)) for c in col],1)
        l.new(t.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],b.inputs['Base Color'])
        if bump:
            bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.1;l.new(t.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs['Normal'],b.inputs['Normal']);last=bu
    if brick:
        g=n.new('ShaderNodeNewGeometry');sx=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],sx.inputs[0])
        ad=n.new('ShaderNodeMath');l.new(sx.outputs[0],ad.inputs[0]);l.new(sx.outputs[1],ad.inputs[1])
        cb=n.new('ShaderNodeCombineXYZ');l.new(ad.outputs[0],cb.inputs[0]);l.new(sx.outputs[2],cb.inputs[1])
        t=n.new('ShaderNodeTexBrick');t.inputs['Scale'].default_value=brick;t.inputs['Mortar Size'].default_value=.03;l.new(cb.outputs[0],t.inputs['Vector'])
        bu=n.new('ShaderNodeBump');bu.invert=True;bu.inputs['Strength'].default_value=.7;bu.inputs['Distance'].default_value=.08;l.new(t.outputs['Fac'],bu.inputs['Height'])
        if last: l.new(last.outputs['Normal'],bu.inputs['Normal'])
        l.new(bu.outputs['Normal'],b.inputs['Normal'])
    return m
def mesh(name,v,f,m,loc=(0,0,0),rz=0,bevel=0):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler[2]=rz;me.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=2
    return o
def box(x,y,z,w,d,h,m,rz=0,bevel=.04):
    a,b=w/2,d/2
    v=[(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
    return mesh('box',v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,(x,y,z),rz,bevel)
def frus(x,y,z,r0,r1,h,n,m,rz=None,bevel=0,smooth=False):
    rz=math.pi/n if rz is None else rz
    v=[(r0*math.cos(2*math.pi*i/n),r0*math.sin(2*math.pi*i/n),0) for i in range(n)]
    if r1<1e-4:
        v.append((0,0,h));f=[(i,(i+1)%n,n) for i in range(n)]+[tuple(range(n-1,-1,-1))]
    else:
        v+=[(r1*math.cos(2*math.pi*i/n),r1*math.sin(2*math.pi*i/n),h) for i in range(n)]
        f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    o=mesh('fr',v,f,m,(x,y,z),rz,bevel)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def archpts(w,h,n=8):
    """pointed arch outline, base at 0"""
    a=w/2;sp=max(h-w*.95,h*.3);k=h-sp
    p=[(-a,0),(a,0)]
    R=(a*a+k*k)/(2*a)
    for i in range(n+1):
        t=math.asin(min(1,k/R))*i/n;p.append((a-R+R*math.cos(t),sp+R*math.sin(t)))
    return p+[(-x,y) for x,y in p[2:-1][::-1]]
def arch(x,y,z,w,h,d,m,rz=0):
    p=archpts(w,h);n=len(p)
    v=[(a,-d/2,b) for a,b in p]+[(a,d/2,b) for a,b in p]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    return mesh('arch',v,f,m,(x,y,z),rz)
def light(kind,loc,col,power,size=.3,rot=None,angle=.02):
    d=bpy.data.lights.new('l',kind);d.color=col;d.energy=power
    if kind=='SUN': d.angle=angle
    elif kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new('l',d);bpy.context.collection.objects.link(o);o.location=loc
    if rot:o.rotation_euler=rot
    return o
def cam(loc,look,lens,w,h,samples,out,transparent=False,ortho=None):
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    s=bpy.context.scene;s.camera=o;s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=samples;s.render.film_transparent=transparent
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if transparent else 'RGB';s.render.filepath=out;bpy.ops.render.render(write_still=True)
