import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
a=sys.argv[sys.argv.index('--')+1:];kind,out,smp=a[0],a[1],int(a[2])
sc=reset();R=random.Random(9);sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.25
def patina(name,lo,hi,rough):
    m=mat(name,hi,rough,1,noise=.3,scale=5,bump=.22);nt=m.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.22;ao.samples=6;rp=nt.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.35;rp.color_ramp.elements[1].position=.95
    nt.links.new(ao.outputs['AO'],rp.inputs[0]);mx=nt.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(*lo,1);nt.links.new(rp.outputs[0],mx.inputs[0]);nt.links.new(src,mx.inputs[2]);nt.links.new(mx.outputs[0],b.inputs['Base Color']);return m
bronze=patina('bronze',(.018,.009,.006),(.36,.215,.12),.36);dark=patina('dark',(.006,.004,.004),(.085,.06,.05),.42)
gem=mat('gem',(.26,.0,.004),.05,emit=(1,.0,.008),power=.045)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.42,.38,1);w.node_tree.nodes['Background'].inputs[1].default_value=.28
def lights(k):
    light('AREA',(-5*k,7*k,8*k),(1,.9,.78),1500*k*k,2.4*k,rot=(math.radians(-40),math.radians(-28),0))
    light('AREA',(6*k,-6*k,3.5*k),(1,.16,.08),420*k*k,3*k,rot=(math.radians(56),math.radians(48),0))
def horn(pts,rad,m=bronze,z=.2,ref=(0,0),sx=1,sy=1):
    """a tapering, curved horn; pts are 2D or 3D, rad a list of thicknesses"""
    c=bpy.data.curves.new('h','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=4;c.resolution_u=10
    s=c.splines.new('NURBS');s.points.add(len(pts)-1);s.use_endpoint_u=True;s.order_u=min(4,len(pts))
    for i,p in enumerate(pts):
        s.points[i].co=(ref[0]+sx*p[0],ref[1]+sy*p[1],z+(p[2] if len(p)>2 else 0),1);s.points[i].radius=rad[i] if i<len(rad) else rad[-1]
    o=bpy.data.objects.new('h',c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def rope(p0,p1,r=.05,amp=.045,turn=.36,m=bronze,z=.14):
    d=Vector(p1)-Vector(p0);L=d.length;d.normalize();n=Vector((-d.y,d.x));N=max(8,int(L/turn*8))
    for ph in(0,math.pi):
        c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(N)
        for i in range(N+1):
            t=i/N*L;q=t/turn*math.pi+ph;v=Vector(p0)+d*t+n*(amp*math.sin(q));s.points[i].co=(v.x,v.y,z+amp*math.cos(q),1)
        o=bpy.data.objects.new('r',c);bpy.context.collection.objects.link(o);c.materials.append(m)
def torope(rad,r,amp,turns,m=bronze,z=.2):
    N=turns*10
    for ph in(0,math.pi):
        c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(N-1);s.use_cyclic_u=True
        for i in range(N):
            t=2*math.pi*i/N;q=t*turns+ph;k=rad+amp*math.sin(q);s.points[i].co=(k*math.cos(t),k*math.sin(t),z+amp*math.cos(q),1)
        o=bpy.data.objects.new('r',c);bpy.context.collection.objects.link(o);c.materials.append(m)
def ringt(rad,r,m=bronze,z=.1,loc=(0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=r,major_segments=96,minor_segments=12,location=(*loc,z));o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
def jewel(x,y,r,z=.2,setting=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=(x,y,z));o=bpy.context.object;o.scale=(1,1,.7);bpy.ops.object.shade_smooth();o.data.materials.append(gem)
    if setting:
        ringt(r*1.14,r*.2,bronze,z-.01,(x,y))
        for i in range(8):
            q=math.pi/4*i;horn([(r*1.15*math.cos(q),r*1.15*math.sin(q)),(r*1.35*math.cos(q),r*1.35*math.sin(q),.03),(r*1.7*math.cos(q),r*1.7*math.sin(q),.0)],[r*.16,r*.12,.002],ref=(x,y),z=z-.03)
def bar(p0,p1):
    """an edge: a dark rail with a twisted cord on it, and thorns"""
    d=Vector(p1)-Vector(p0);L=d.length;d.normalize();n=Vector((-d.y,d.x))
    for o,r,m in((.10,.032,bronze),(-.10,.032,bronze),(0,.075,dark)):
        a_=Vector(p0)+n*o;b_=Vector(p1)+n*o;horn([(a_.x,a_.y),((a_.x+b_.x)/2,(a_.y+b_.y)/2),(b_.x,b_.y)],[r]*3,m,z=.07)
    rope(p0,p1,.032,.036,.2)
    k=int(L/1.5)
    for i in range(1,k):
        t=L*i/k+R.uniform(-.15,.15);s=1 if i%2 else -1;v=Vector(p0)+d*t
        horn([(v.x,v.y),(v.x+d.x*.06+n.x*s*.12,v.y+d.y*.06+n.y*s*.12,.03),(v.x+d.x*.16+n.x*s*.2,v.y+d.y*.16+n.y*s*.2,.02),(v.x+d.x*.32+n.x*s*.22,v.y+d.y*.32+n.y*s*.22,0)],[.05,.045,.026,.002],z=.13)
def corner(x,y,sx,sy,k=1,jew=True):
    H=lambda p,r:horn([(u*k,v*k,*z) for u,v,*z in p],[q*k for q in r],ref=(x,y),sx=sx,sy=sy,z=.2)
    # sx, sy point inwards; horns hook out of the frame and creep along both edges
    H([(.1,.1),(-.12,.02,.05),(-.26,-.12,.05),(-.24,-.34,.0)],[.10,.10,.06,.002]);H([(.1,.1),(.02,-.12,.05),(-.12,-.26,.05),(-.34,-.24,.0)],[.10,.10,.06,.002])
    for f in(0,1):
        g=(lambda p:[(q[1],q[0],*q[2:]) for q in p]) if f else (lambda p:p)
        H(g([(0,0),(.35,-.1,.06),(.75,-.02,.05),(1.15,-.16,.03),(1.5,-.02,0)]),[.10,.085,.065,.04,.003])
        H(g([(.05,.05),(.4,.12,.05),(.72,.10,.04),(.95,.26,.02)]),[.08,.07,.045,.002])
        H(g([(.4,-.05,.05),(.55,-.16,.06),(.62,-.32,.02)]),[.05,.04,.002])
    H([(0,0),(.22,.2,.05),(.34,.42,.05),(.24,.6,.02),(.1,.52,0)],[.07,.06,.045,.03,.004]);H([(0,0),(.2,.22,.05),(.42,.34,.05),(.6,.24,.02),(.52,.1,0)],[.07,.06,.045,.03,.004])
    if jew:jewel(x+sx*.02,y+sy*.02,.10*k,.3)
def crest(x,y,k=1):
    for s in(-1,1):
        H=lambda p,r:horn([(u*k,v*k,*z) for u,v,*z in p],[q*k for q in r],ref=(x,y),sx=s,z=.24)
        H([(.12,0),(.3,.18,.08),(.62,.22,.08),(.9,.08,.05),(1.25,.24,.0)],[.09,.09,.07,.045,.003]);H([(.1,.05),(.22,.32,.08),(.44,.5,.06),(.74,.5,0)],[.08,.07,.045,.003]);H([(.05,.1),(.1,.38,.08),(.2,.6,.05),(.36,.74,0)],[.07,.06,.035,.003])
        H([(.12,-.05),(.34,-.12,.06),(.6,-.04,.04),(.8,-.16,0)],[.08,.06,.04,.003]);H([(.05,-.1),(.12,-.3,.06),(.04,-.5,0)],[.07,.05,.003])
    horn([(0,.1*k),(0,.45*k,.08),(0,.85*k,0)],[.08*k,.06*k,.003],ref=(x,y),z=.24);jewel(x,y,.17*k,.34)
def slab(X,Y,cy=0):
    m=mat('marble',(.0045,.004,.0045),.5,noise=.6,scale=.5,bump=.04);nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.1;tc=nt.nodes.new('ShaderNodeTexCoord');n1=nt.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=.42;n1.inputs['Detail'].default_value=10;n1.inputs['Distortion'].default_value=1.4;nt.links.new(tc.outputs['Object'],n1.inputs['Vector'])
    s=nt.nodes.new('ShaderNodeMath');s.operation='SUBTRACT';s.inputs[1].default_value=.5;ab=nt.nodes.new('ShaderNodeMath');ab.operation='ABSOLUTE';mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=.022;mr.inputs[3].default_value=1;mr.inputs[4].default_value=0
    nt.links.new(n1.outputs[0],s.inputs[0]);nt.links.new(s.outputs[0],ab.inputs[0]);nt.links.new(ab.outputs[0],mr.inputs[0]);mx=nt.nodes.new('ShaderNodeMixRGB');src=b.inputs['Base Color'].links[0].from_socket;mx.inputs[2].default_value=(.022,.018,.018,1);nt.links.new(mr.outputs[0],mx.inputs[0]);nt.links.new(src,mx.inputs[1]);nt.links.new(mx.outputs[0],b.inputs['Base Color'])
    mesh('sl',[(-X,-Y+cy,0),(X,-Y+cy,0),(X,Y+cy,0),(-X,Y+cy,0)],[(0,1,2,3)],m)
if kind=='frame':
    W,H,cr,k=float(a[3])/100,float(a[4])/100,a[5],float(a[6]);M=.30
    HT=H;X,Y=W/2-M,H/2-M;cy=0
    if cr!='none': Y-=.2;cy=-.2
    slab(X,Y,cy)
    bar((-X,Y+cy),(X,Y+cy));bar((-X,-Y+cy),(X,-Y+cy));bar((-X,-Y+cy),(-X,Y+cy));bar((X,-Y+cy),(X,Y+cy))
    for s in(-1,1):
        for t in(-1,1): corner(s*X,t*Y+cy,-s,-t,k)
    if cr=='small': crest(0,Y+cy-.03,.62)
    if cr=='plate':
        y=Y+cy;p=[(-2.3,-.3),(-1.95,-.42),(1.95,-.42),(2.3,-.3),(2.55,0),(2.3,.3),(1.95,.42),(-1.95,.42),(-2.3,.3),(-2.55,0)]
        nn=len(p);v=[(u,y+q,.1) for u,q in p]+[(u,y+q,.42) for u,q in p];red=mat('red',(.05,.003,.006),.35,noise=.4,scale=2)
        o=mesh('np',v,[tuple(range(nn,2*nn))]+[(i,(i+1)%nn,(i+1)%nn+nn,i+nn) for i in range(nn)],red)
        for i in range(nn):
            q0,q1=p[i],p[(i+1)%nn];horn([(q0[0],y+q0[1]),((q0[0]+q1[0])/2,y+(q0[1]+q1[1])/2),(q1[0],y+q1[1])],[.055]*3,z=.43)
        for s in(-1,1):
            jewel(s*3.05,y,.2,.32);H=lambda pp,r:horn(pp,r,ref=(s*2.5,y),sx=s,z=.3)
            H([(.85,0),(1.3,.16,.05),(1.9,.02,.03),(2.6,.12,0)],[.1,.08,.05,.003]);H([(.85,0),(1.3,-.16,.05),(1.8,-.02,.03),(2.3,-.14,0)],[.1,.08,.05,.003]);H([(0,.1),(.3,.4,.06),(.8,.46,0)],[.08,.06,.003]);H([(0,-.1),(.3,-.4,.06),(.8,-.46,0)],[.08,.06,.003])
        for s in(-1,1):
            H=lambda pp,r:horn(pp,r,ref=(0,y+.4),sx=s,z=.4)
            H([(.0,.02),(.35,.16,.05),(.8,.08,.03),(1.3,.22,0)],[.07,.065,.045,.003]);H([(0,.02),(.18,.24,.05),(.5,.32,0)],[.06,.045,.003])
        jewel(0,y+.47,.11,.5)
    lights(max(1,W/9));cam((0,0,20),(0,0,0),50,int(W*100),int((HT if kind=="frame" else H)*100),smp,out,True,max(W,HT if kind=="frame" else H))
if kind=='orb':
    ringt(2.12,.11,dark,.1);torope(2.25,.085,.085,46,z=.22);ringt(2.42,.075,bronze,.12);ringt(2.02,.045,bronze,.25)
    for i in range(12):   # claws that hold the glass
        q=2*math.pi*(i+.5)/12;c,s=math.cos(q),math.sin(q);big=i%3!=0;L=1.62 if big else 1.8
        horn([(2.4*c,2.4*s),(2.2*c-.04*s,2.2*s+.04*c,.16),(1.95*c,1.95*s,.16),(L*c+.05*s,L*s-.05*c,.05)],[.085,.09,.06,.002],z=.24)
    for s in(-1,1):       # wings of bone at both sides, and a crown and a root
        H=lambda p,r:horn(p,r,sx=s,z=.12)
        H([(1.6,-1.9),(2.5,-1.55,.1),(2.98,-.6,.1),(2.86,.5,.06),(3.1,1.5,0)],[.14,.15,.13,.09,.003]);H([(1.9,-1.6),(2.7,-1.1,.05),(3.05,-.2),(3.0,.75)],[.09,.1,.07,.003]);H([(2.6,-1.2),(3.0,-1.25,.05),(3.2,-1.0),(3.22,-.55)],[.09,.075,.05,.003])
        H([(.2,-2.5),(1.0,-2.62,.1),(1.8,-2.2,.1),(2.5,-1.7,.05),(2.75,-2.05)],[.12,.13,.12,.07,.003]);H([(.3,-2.45),(.8,-2.85,.08),(1.35,-2.8,.05),(1.7,-3.05)],[.11,.09,.06,.003]);H([(.1,-2.5),(.3,-2.85,.06),(.16,-3.2)],[.1,.08,.003])
        H([(.15,2.4),(.55,2.72,.1),(1.05,2.62,.08),(1.5,2.75)],[.13,.12,.08,.003]);H([(.12,2.45),(.42,2.95,.1),(.8,3.05,.06),(1.15,2.98)],[.11,.09,.055,.003]);H([(.08,2.5),(.2,2.98,.08),(.42,3.25)],[.09,.07,.003]);H([(1.6,1.75),(2.05,1.95,.08),(2.3,2.35)],[.11,.08,.003]);H([(2.3,.7),(2.62,.95,.06),(2.6,1.4)],[.09,.065,.003])
    horn([(0,2.4),(0,2.95,.1),(0,3.4)],[.12,.09,.003],z=.12);horn([(0,-2.4),(0,-2.9,.1),(0,-3.4)],[.12,.09,.003],z=.12);jewel(0,2.62,.23,.36);jewel(0,-2.58,.17,.32)
    lights(1);cam((0,0,20),(0,0,0),50,700,700,smp,out,True,7.0)
if kind=='rose':
    glass=mat('glass',(.3,.0,.006),.12,emit=(1,.0,.006),power=.07,noise=.85,scale=2.4,bump=.35)
    disc=frus(0,0,-.02,3.7,3.7,.02,64,mat('bk',(.01,.001,.002),.6))
    def pane(cx,cy,rx,ry,q):
        n=20;v=[(0,0,.16)];f=[]
        for i in range(n):
            t=2*math.pi*i/n;v.append((rx*math.cos(t),ry*math.sin(t)*(1-.28*math.cos(t)),0))
        o=mesh('pa',v,[(0,1+i,1+(i+1)%n) for i in range(n)],glass,(cx,cy,.05),q)
        c=bpy.data.curves.new('p','CURVE');c.dimensions='3D';c.bevel_depth=.042;s=c.splines.new('POLY');s.points.add(n-1);s.use_cyclic_u=True
        for i in range(n):s.points[i].co=(v[i+1][0]*1.05,v[i+1][1]*1.05,0,1)
        o=bpy.data.objects.new('p',c);bpy.context.collection.objects.link(o);c.materials.append(bronze);o.location=(cx,cy,.12);o.rotation_euler[2]=q
    for i in range(16):
        q=2*math.pi*(i+.5)/16;c,s=math.cos(q),math.sin(q);pane(2.62*c,2.62*s,.74,.36,q);pane(1.62*c,1.62*s,.24,.23,q);q2=q+math.pi/16;pane(3.42*math.cos(q2),3.42*math.sin(q2),.15,.15,q2)
        horn([(1.3*c,1.3*s),(2*math.cos(q2),2*math.sin(q2),.08),(3.6*math.cos(q2),3.6*math.sin(q2))],[.05,.055,.05],z=.16)
    ringt(1.22,.08,z=.14);ringt(1.98,.045,z=.14);torope(3.74,.07,.07,80,z=.18);ringt(3.92,.07,dark,.1);ringt(4.02,.045,z=.14)
    for i in range(8):
        q=2*math.pi*i/8;horn([(0,0),(.6*math.cos(q),.6*math.sin(q),.1),(1.2*math.cos(q),1.2*math.sin(q))],[.06,.06,.05],z=.12);q+=math.pi/8;pane(.8*math.cos(q),.8*math.sin(q),.3,.2,q)
    jewel(0,0,.24,.3)
    for i in range(32):
        q=2*math.pi*i/32;L=4.75 if i%4==0 else 4.35;c,s=math.cos(q),math.sin(q);horn([(4*c,4*s),(4.15*c,4.15*s,.05),(L*c,L*s)],[.085,.07,.003],z=.12)
    lights(1.2);cam((0,2.45,20),(0,2.45,0),50,980,490,smp,out,True,9.8)
if kind=='blade':   # 740 x 64
    k=1
    for y in(-.115,.115): horn([(-2.7,y),(0,y),(3.2,y),(3.5,0)],[.026,.026,.026,.01],z=.12)
    horn([(3.2,0),(3.45,0),(3.68,0)],[.12,.07,.003],z=.12)
    for x in(-1.2,.35,1.9): horn([(x,-.16),(x,0,.05),(x,.16)],[.035,.03,.035],z=.13)
    horn([(-3.2,0),(-2.9,0),(-2.62,0)],[.07,.075,.09],z=.12);jewel(-3.28,0,.17,.2)
    for s in(-1,1): horn([(-2.72,0),(-2.68,s*.16,.05),(-2.5,s*.27,.03),(-2.28,s*.25)],[.075,.06,.04,.003],z=.14);horn([(-2.95,0),(-2.98,s*.14,.03),(-3.1,s*.25)],[.05,.04,.003],z=.12)
    lights(.8);cam((0,0,20),(0,0,0),50,740,64,smp,out,True,7.4)
if kind=='button':
    red=mat('red',(.22,.004,.012),.25,noise=.45,scale=2.5,bump=.1) if a[3]=='red' else mat('blk',(.02,.017,.018),.3,noise=.4,scale=2.5,bump=.1)
    W,H=4.4,.92;X,Y=W/2-.3,H/2-.2
    mesh('b',[(-X,-Y,.1),(X,-Y,.1),(X,Y,.1),(-X,Y,.1)],[(0,1,2,3)],red);horn([(-X,Y-.03),(0,Y-.03),(X,Y-.03)],[.02]*3,red,z=.1)
    for t in(-1,1): rope((-X,t*Y),(X,t*Y),.026,.028,.17);horn([(-X,t*Y),(0,t*Y),(X,t*Y)],[.045]*3,dark,z=.05)
    for s in(-1,1):
        jewel(s*X,0,.1,.26)
        for t in(-1,1): horn([(s*X,0),(s*(X+.07),t*.16,.05),(s*(X-.06),t*(Y+.04),.05),(s*(X-.5),t*(Y+.03))],[.07,.07,.05,.003],z=.14)
    lights(.8);cam((0,0,20),(0,0,0),50,440,92,smp,out,True,4.4)
if kind=='thorn':
    H=lambda p,r:horn(p,r,z=.1)
    H([(-2.4,0),(-1.2,.02,.02),(0,-.03),(.75,0)],[.002,.028,.045,.06]);H([(-.9,0),(-.6,.14,.03),(-.2,.17)],[.035,.028,.002]);H([(-.5,0),(-.2,-.14,.03),(.2,-.17)],[.04,.03,.002]);H([(0,0),(.28,.17,.03),(.7,.2)],[.05,.035,.002]);jewel(.86,0,.085,.16)
    horn([(.95,0),(1.1,.0),(1.3,0)],[.05,.035,.002],z=.12);lights(.8);cam((-.45,0,20),(-.45,0,0),50,410,60,smp,out,True,4.1)
if kind=='shield':   # picture for a card, 1444 x 828
    slab(4,2.4);steel=mat('steel',(.42,.36,.32),.42,noise=.5,scale=3,bump=.08);steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
    red=mat('field',(.3,.004,.01),.2,noise=.75,scale=2.2,bump=.2)
    for s in(-1,1):       # crossed swords
        d=Vector((s*.80,.60,0)).normalized();n=Vector((-d.y,d.x,0));P=lambda t,w,z=0:tuple(d*t+n*w+Vector((0,-.1,z)))
        z=.12 if s>0 else .3
        mesh('sw',[P(-1.9,-.13,z),P(2.6,-.12,z),P(3.05,0,z),P(2.6,.12,z),P(-1.9,.13,z),P(-1.9,0,z+.1),P(2.65,0,z+.08)],[(0,1,6,5),(5,6,3,4),(1,2,6),(6,2,3)],steel)
        for w in(-1,1): horn([P(-1.9,0),P(-1.86,w*.28,.05),P(-1.7,w*.5,.03),P(-1.42,w*.56)],[.09,.08,.055,.003],z=z+.05)
        horn([P(-1.9,0),P(-2.2,0),P(-2.5,0)],[.075,.085,.07],dark,z=z+.05);q=P(-2.6,0);jewel(q[0],q[1],.12,z+.14)
    N=26;side=[(1.3*(1-(i/N)**2.4)**.75,1.2-2.8*i/N) for i in range(N+1)];top=[(1.3*i/8,1.36-.62*(i/8)*(1-i/8)*1.6-.16*(i/8)) for i in range(8)]
    right=top+side;loop=right+[(-x,y) for x,y in right[-2:0:-1]];L=len(loop)
    v=[(x,y,.45) for x,y in loop]+[(x*.55,y*.55,.78) for x,y in loop]+[(0,0,.86)]
    o=mesh('sh',v,[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]+[(i+L,(i+1)%L+L,2*L) for i in range(L)],red)
    for k,r,m,z in((1,.1,bronze,.5),(.86,.035,dark,.6)):
        for s in(-1,1): horn([(s*x*k,y*k) for x,y in top+side[:1]],[r]*9,m,z=z);horn([(s*x*k,y*k) for x,y in side],[r]*(N+1),m,z=z)
    rope((0,1.1),(0,-1.35),.035,.04,.2,z=.86);rope((-1.05,.25),(1.05,.25),.035,.04,.2,z=.84)
    for s in(-1,1):
        jewel(s*1.3,1.2,.12,.6)
        horn([(s*1.3,1.2),(s*1.5,1.45,.05),(s*1.78,1.5)],[.09,.06,.003],z=.5);horn([(s*1.27,.3),(s*1.5,.4,.05),(s*1.66,.7)],[.07,.05,.003],z=.5);horn([(s*.9,-.85),(s*1.12,-.85,.05),(s*1.32,-.66)],[.07,.05,.003],z=.5)
        for t in(-1,1): horn([(0,.25),(s*.22,.25+t*.24,.05),(s*.5,.25+t*.34,.02),(s*.62,.25+t*.62)],[.08,.07,.045,.003],z=.9)
    jewel(0,.25,.26,.98);horn([(0,-1.55),(0,-1.75,.03),(0,-1.98)],[.1,.06,.003],z=.5)
    lights(1);cam((0,-.1,20),(0,-.1,0),50,1444,828,smp,out,True,7.22)
