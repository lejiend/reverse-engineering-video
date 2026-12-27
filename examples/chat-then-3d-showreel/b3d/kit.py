import bpy,bmesh,math,random,os,sys
from mathutils import Vector,Matrix,Euler
HERE=os.path.dirname(os.path.abspath(__file__));TEX=os.path.join(HERE,'..','tex');R=random.Random(4)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def hexc(h,a=1):
    h=h.lstrip('#');h=h if len(h)==6 else ''.join(c*2 for c in h);v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple((c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4) for c in v)+(a,)
_m={}
def mat(name,col='#ffffff',rough=.5,metal=0,emit=0,trans=0,coat=0,sheen=0,sss=0,bump=None,alpha=1):
    if name in _m:return _m[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];_m[name]=m
    b.inputs['Base Color'].default_value=hexc(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Transmission Weight'].default_value=trans;b.inputs['Coat Weight'].default_value=coat;b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Subsurface Weight'].default_value=sss
    if emit:b.inputs['Emission Color'].default_value=hexc(col);b.inputs['Emission Strength'].default_value=emit
    if bump:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump[0];t.inputs['Detail'].default_value=6;c=n.new('ShaderNodeTexCoord');l.new(c.outputs['Object'],t.inputs['Vector'])
        bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump[1];bp.inputs['Distance'].default_value=.01;l.new(t.outputs['Fac'],bp.inputs['Height']);l.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def ramp(n,stops):
    r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for x,(p,c) in zip(e,stops):x.position=p;x.color=hexc(c)
    return r
def wood(name,a='#fff',b_='#fff',c='#fff',scale=(1,14,14),rough=.38,rand=.25):
    if name in _m:return _m[name]
    m=mat(name,a,rough);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    co=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale;l.new(co.outputs['Object'],mp.inputs['Vector'])
    oi=n.new('ShaderNodeObjectInfo');geo=n.new('ShaderNodeNewGeometry');ad=n.new('ShaderNodeVectorMath');ad.operation='ADD';l.new(mp.outputs[0],ad.inputs[0])
    sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs[0].default_value=(37,11,23);l.new(geo.outputs['Random Per Island'],sc.inputs['Scale']);l.new(sc.outputs[0],ad.inputs[1])
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.2;t.inputs['Detail'].default_value=9;t.inputs['Distortion'].default_value=1.1;l.new(ad.outputs[0],t.inputs['Vector'])
    r=ramp(n,[(.3,c),(.5,a),(.72,b_)]);l.new(t.outputs['Fac'],r.inputs['Fac'])
    hs=n.new('ShaderNodeHueSaturation');mr=n.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=1-rand;mr.inputs['To Max'].default_value=1+rand;l.new(geo.outputs['Random Per Island'],mr.inputs['Value']);l.new(mr.outputs[0],hs.inputs['Value']);l.new(r.outputs[0],hs.inputs['Color']);l.new(hs.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.12;bp.inputs['Distance'].default_value=.004;l.new(t.outputs['Fac'],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def img(name,file,emit=0,rough=.4):
    if name in _m:return _m[name]
    m=mat(name,'#ffffff',rough);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(TEX,file));l.new(t.outputs[0],b.inputs['Base Color'])
    if emit:l.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit;b.inputs['Base Color'].default_value=(0,0,0,1)
    return m
def obj(name,me,m=None,loc=(0,0,0),rot=(0,0,0),smooth=False,par=None):
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if m:me.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    if par:o.parent=par
    return o
def empty(loc=(0,0,0),rot=(0,0,0),par=None):
    o=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if par:o.parent=par
    return o
def box(size,loc,m,bev=.004,rot=(0,0,0),par=None,seg=3,name='box'):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.49),segments=seg,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(name,me,m,loc,rot,seg>1 and bev>0,par)
    if bev:
        w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def boxes(L,m,bev=.003,name='boxes'):
    "many boxes in one mesh: L=[(size,loc,rotz)]"
    bm=bmesh.new()
    for s,p,rz in L:
        M=Matrix.Translation(p)@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((*s,1));bmesh.ops.create_cube(bm,size=1,matrix=M)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();return obj(name,me,m)
def cyl(r,h,loc,m,r2=None,rot=(0,0,0),par=None,seg=48,bev=.004,smooth=True):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev:
        ed=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)]
        if ed:bmesh.ops.bevel(bm,geom=ed,offset=min(bev,h*.45),segments=3,affect='EDGES')
    me=bpy.data.meshes.new('cyl');bm.to_mesh(me);bm.free();o=obj('cyl',me,m,loc,rot,smooth,par);o.modifiers.new('w','WEIGHTED_NORMAL');return o
def sph(r,loc,m,scale=(1,1,1),rot=(0,0,0),par=None,seg=40):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r);me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();o=obj('s',me,m,loc,rot,True,par);o.scale=scale;return o
def torus(R0,r,loc,m,rot=(0,0,0),par=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R0,minor_radius=r,major_segments=64,minor_segments=20);o=bpy.context.object;o.location=loc;o.rotation_euler=rot;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    if par:o.parent=par
    return o
def tube(pts,r,m,cyc=False,par=None,loc=(0,0,0),rot=(0,0,0),bez=True,flat=None):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5;c.resolution_u=14;c.use_fill_caps=True
    if bez:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
        for b,p in zip(s.bezier_points,pts):b.co=p;b.handle_left_type=b.handle_right_type='AUTO'
    else:
        s=c.splines.new('POLY');s.points.add(len(pts)-1)
        for b,p in zip(s.points,pts):b.co=(*p,1)
    s.use_cyclic_u=cyc;o=obj('t',c,m,loc,rot,False,par)
    if flat:o.scale=flat
    return o
def plane(w,h,loc,m,rot=(0,0,0),par=None):
    "faces -Y when rot is 0, uv upright"
    me=bpy.data.meshes.new('pl');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):u.data[i].uv=c
    return obj('pl',me,m,loc,rot,False,par)
def poly(pts,depth,m,loc=(0,0,0),rot=(0,0,0),bev=.01,par=None,seg=4):
    "flat outline in XZ, extruded along Y"
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth/2;c.bevel_depth=bev;c.bevel_resolution=seg
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for b,p in zip(s.points,pts):b.co=(p[0],p[1],0,1)
    s.use_cyclic_u=True;o=obj('p',c,m,loc,(0,0,0),False,par);o.rotation_euler=(Euler(rot).to_matrix()@Euler((math.pi/2,0,0)).to_matrix()).to_euler();return o
def cloth(w,h,loc,rot,m,f,n=40,thick=.0,par=None,sub=1):
    "grid with height f(u,v)"
    vs=[];fs=[]
    for j in range(n+1):
        for i in range(n+1):u,v=i/n,j/n;vs.append(f(u,v))
    for j in range(n):
        for i in range(n):a=j*(n+1)+i;fs.append((a,a+1,a+n+2,a+n+1))
    me=bpy.data.meshes.new('cl');me.from_pydata(vs,[],fs);o=obj('cl',me,m,loc,rot,True,par);o.scale=(w,h,1)
    if thick:s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick
    return o
def roundpoly(P,r,n=6):
    out=[];k=len(P)
    for i in range(k):
        a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[(i+1)%k]);u=(a-b);v=(c-b);d=min(r,u.length*.45,v.length*.45);p=b+u.normalized()*d;q=b+v.normalized()*d
        for j in range(n+1):t=j/n;out.append(tuple(p*(1-t)**2+b*2*t*(1-t)+q*t*t))
    return out
# ---- plants
def leafmesh(kind):
    "leaf lies in XY, stem at origin, tip at +Y, length 1"
    P=[];N=64
    for i in range(N+1):
        a=i/N;y=1.02*a-.12*math.sin(math.pi*min(1,a*3))*(a<.33);w=.52*math.sin(math.pi*a**.62)**.8 if 0<a<1 else 0
        if kind=='mon' and .16<a<.9:
            c=(a*6.2)%1;w*=(.5 if c>.8 else 1.12-.12*abs(c-.4))
        P.append((w,y))
    bm=bmesh.new();mid=[bm.verts.new((0,y,-.02*math.sin(y*3))) for w,y in P]
    for sg in(1,-1):
        md=[bm.verts.new((sg*w*.5,y+w*.05,.05*w)) for w,y in P];ed=[bm.verts.new((sg*w,y+w*.16,-.22*w*w)) for w,y in P]
        for i in range(N):
            for q in((mid[i],mid[i+1],md[i+1],md[i]),(md[i],md[i+1],ed[i+1],ed[i])):
                try:bm.faces.new(q if sg>0 else q[::-1])
                except ValueError:pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(kind);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    return me
_l={}
def leafmat(name,a,b_):
    if name in _m:return _m[name]
    m=mat(name,a,.36,sss=.0);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];oi=n.new('ShaderNodeObjectInfo');r=ramp(n,[(0,a),(1,b_)]);l.new(oi.outputs['Random'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Transmission Weight'].default_value=.0
    tr=n.new('ShaderNodeBsdfTranslucent');l.new(r.outputs[0],tr.inputs[0]);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.38;l.new(b.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs[0]);return m
def leaf(kind,size,loc,rot,m):
    if (kind,m.name) not in _l:
        me=leafmesh(kind);me.materials.append(m);_l[(kind,m.name)]=me
    o=bpy.data.objects.new('leaf',_l[(kind,m.name)]);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(size,size,size);return o
def plant(loc,h,n,size,kind='mon',m=None,spread=.45,seed=1,pot=None,lean=(0,0)):
    q=random.Random(seed);m=m or leafmat('leafA','#4f9a26','#a5dc4c');st=mat('stem','#5c8a3a',.6);x,y,z=loc
    if pot:
        cyl(pot[0]*.8,pot[1],(x,y,z+pot[1]/2),pot[2],r2=pot[0],bev=.012);cyl(pot[0]*.9,.01,(x,y,z+pot[1]-.0),mat('soil','#3a2a1e',.95));z+=pot[1]
    for i in range(n):
        a=q.uniform(0,6.283) if kind!='mon' else i*2.4+q.uniform(-.3,.3);k=(i+.6)/n;t=h*(.25+.75*k)*q.uniform(.9,1.05);r=spread*(1.15-.45*k)*q.uniform(.7,1.1)
        bx,by=x+lean[0]*k,y+lean[1]*k;p=(bx+math.cos(a)*r,by+math.sin(a)*r,z+t)
        tube([(x,y,z),((bx+x)/2,(by+y)/2,z+t*.6),(bx+math.cos(a)*r*.6,by+math.sin(a)*r*.6,z+t*1.0),p],.006,st);leaf(kind,size*q.uniform(.75,1.1),p,(q.uniform(-.75,-.25),q.uniform(-.3,.3),a-math.pi/2),m)
def grass(loc,r,h,n,m,seed=2):
    q=random.Random(seed)
    for i in range(n):
        a=q.uniform(0,6.283);d=q.uniform(0,r);leaf('plain',h*q.uniform(.7,1.2),(loc[0]+math.cos(a)*d,loc[1]+math.sin(a)*d,loc[2]),(q.uniform(.5,1.45),0,a-math.pi/2),m)
def trail(loc,L,n,m,seed=3,w=.12):
    q=random.Random(seed)
    for s in range(n):
        x=loc[0]+q.uniform(-w,w);y=loc[1]-q.uniform(0,.08);ln=L*q.uniform(.45,1);z=0
        while z<ln:
            leaf('plain',q.uniform(.045,.075),(x+q.uniform(-.02,.02),y+q.uniform(-.03,.01),loc[2]-z),(q.uniform(-2.2,-.8),0,q.uniform(0,6.28)),m);z+=.028
# ---- furniture
def drawers(loc,m,w=.42,d=.55,h=.71,n=5):
    x,y,z=loc;box((w,d,h),(x,y,z+h/2),m,.006);dk=mat('slot','#26221f',.8)
    for i in range(n):
        hh=(h-.03)/n;zz=z+.015+hh*(i+.5);box((w-.022,.02,hh-.008),(x,y-d/2-.008,zz),m,.005)
        poly([(math.cos(a)*.055,-abs(math.sin(a))*.018) for a in [math.pi*j/14 for j in range(15)]],.004,dk,(x,y-d/2-.0195,zz+hh*.28),bev=0)
def monitor(loc,w,h,tex,rot=0,emit=1.15,frame='#1a1a1c',stand=True,curve=0):
    e=empty(loc,(0,0,rot));f=mat('fr'+frame,frame,.35,.4);box((w+.02,.03,h+.02),(0,.018,0),f,.008,par=e);plane(w,h,(0,-.0005,0),img('scr'+tex,tex,emit,.25),par=e)
    if stand:box((.07,.05,h*.5+.14),(0,.05,-h*.5),mat('alu','#c9ccd1',.3,.9),.01,par=e);box((.28,.2,.012),(0,.03,-h*.5-.13),mat('alu'),.005,par=e)
    return e
def laptop(loc,tex,w=.33,rot=0,emit=1.1):
    e=empty(loc,(0,0,rot));a=mat('alu','#c9ccd1',.3,.9);box((w,w*.68,.014),(0,0,.007),a,.005,par=e);box((w*.86,w*.3,.002),(0,.04,.0145),mat('kb','#222327',.6),.001,par=e);s=empty((0,w*.34,.012),(-.22,0,0),e);box((w,.008,w*.66),(0,.005,w*.33),mat('kb'),.004,par=s);plane(w*.95,w*.6,(0,-.0005,w*.33),img('scr'+tex,tex,emit,.25),par=s);return e
def base5(e,m,cm):
    for i in range(5):
        a=i*2*math.pi/5+.3;c,s=math.cos(a),math.sin(a);tube([(0,0,.13),(c*.16,s*.16,.105),(c*.31,s*.31,.075)],.02,m,par=e)
        cyl(.032,.05,(c*.32,s*.32,.033),cm,rot=(math.pi/2,0,a+.5),par=e,bev=.01)
    cyl(.03,.3,(0,0,.27),m,par=e);cyl(.045,.1,(0,0,.17),mat('blk','#222',.5),par=e)
def chairA(loc,rot):
    "light mesh task chair, seat faces -Y"
    e=empty(loc,(0,0,rot));w=mat('chw','#f1efec',.35);g=mat('mesh','#b9bcc0',.8);base5(e,w,w)
    o=box((.5,.48,.07),(0,0,.46),mat('seatA','#c8cbd0',.9,sheen=.4),.033,par=e,seg=5)
    P=roundpoly([(-.24,.0),(.24,.0),(.2,.55),(-.2,.55)],.09,8)
    B=empty((0,.24,.56),(-.14,0,0),e);tube([(x,-.05*(1-((x/.24)**2)),z) for x,z in P][::3],.019,w,cyc=True,par=B)
    cloth(.44,.52,(-.22,0,.015),(0,0,0),g,lambda u,v:(u,0,0),1,par=B).hide_render=True
    vs=[]
    for k in range(17):
        z=.02+.51*k/16;hw=.235-.045*k/16;tube([(-hw,0,z),(0,-.035,z),(hw,0,z)],.0032,g,par=B)
    for k in range(19):
        x=-.22+.44*k/18;tube([(x,-.034*(1-(x/.23)**2),.01),(x*.85,-.034*(1-(x/.23)**2),.54)],.0026,g,par=B)
    tube([(-.05,.02,.54),(-.05,.05,.62),(-.05,.02,.66)],.012,w,par=B);tube([(.05,.02,.54),(.05,.05,.62),(.05,.02,.66)],.012,w,par=B)
    H=roundpoly([(-.15,.64),(.15,.64),(.13,.82),(-.13,.82)],.05,6);tube([(x,-.02,z) for x,z in H][::3],.017,w,cyc=True,par=B)
    for k in range(8):z=.655+.15*k/7;tube([(-.135,-.02,z),(.135,-.02,z)],.003,g,par=B)
    tube([(0,.02,.42),(0,.3,.5),(0,.29,.62)],.03,w,par=e)
    for s in(1,-1):
        tube([(s*.2,.1,.44),(s*.31,.08,.5),(s*.32,.06,.66)],.018,w,par=e);tube([(s*.32,.06,.66),(s*.33,-.18,.68),(s*.3,-.22,.6),(s*.31,.02,.52)],.015,w,par=e);box((.075,.24,.022),(s*.32,-.03,.69),w,.011,par=e)
    return e
def chairB(loc,rot):
    "graphite ergonomic chair with a ribbed spine back"
    e=empty(loc,(0,0,rot));g=mat('gr','#7d7a78',.38,.35);k=mat('grd','#4a4847',.6);base5(e,g,mat('cw','#e6e3df',.4))
    cloth(.52,.5,(-.26,-.27,.45),(0,0,0),k,lambda u,v:(u,v,.045*math.cos((u-.5)*3)-.05*max(0,.25-v)*2+.05*abs(u-.5)),24,.03,par=e);tube([(-.25,-.24,.43),(0,-.29,.42),(.25,-.24,.43),(.25,.2,.45),(0,.26,.46),(-.25,.2,.45)],.017,g,cyc=True,par=e)
    B=empty((0,.27,.5),(-.17,0,0),e);bend=lambda z:-.07*math.sin(z*4.2)+.03
    hw=lambda z:.155+.085*math.sin(max(0,min(1,z/.68))*math.pi*.86)
    vs=[];fs=[];n=26
    for j in range(n+1):
        z=.7*j/n
        for i in range(13):u=i/6-1;vs.append((u*hw(z),bend(z)-.05*u*u,z))
    for j in range(n):
        for i in range(12):a=j*13+i;fs.append((a,a+1,a+14,a+13))
    me=bpy.data.meshes.new('bk');me.from_pydata(vs,[],fs);o=obj('bk',me,k,par=B,smooth=True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.018
    for sg in(1,-1):tube([(sg*hw(z),bend(z)-.045,z) for z in[.0,.15,.3,.45,.6,.7]],.017,g,par=B)
    tube([(0,bend(z)+.045,z) for z in[-.08,.1,.3,.5,.68]],.024,g,par=B)
    for q in range(8):
        z=.05+.085*q
        for sg in(1,-1):
            w=hw(z)*.86;tube([(0,bend(z)+.04,z),(sg*w*.45,bend(z)+.032,z+.012),(sg*w*.5,bend(z)+.03,z+.05),(sg*w,bend(z)-.01,z+.052)],.0105,g,par=B)
    box((.3,.05,.15),(0,.0,.82),mat('hd','#8a8480',.5),.024,rot=(-.12,0,0),par=B,seg=5);tube([(0,.05,.66),(0,.075,.75),(0,.02,.82)],.016,g,par=B)
    tube([(0,.05,.36),(0,.26,.38),(0,.32,.52)],.035,g,par=e);box((.2,.24,.07),(0,.02,.37),k,.02,par=e)
    for s in(1,-1):tube([(s*.12,.12,.38),(s*.3,.12,.43),(s*.33,.09,.64)],.024,g,par=e);box((.1,.27,.035),(s*.33,-.02,.675),k,.017,rot=(0,0,-s*.12),par=e,seg=5)
    return e
def arrow(par=None,cols=('#2c08b0','#8a0f86','#e81e00')):
    m=mat('arr','#ffffff',.22,coat=.7);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];c=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');l.new(c.outputs['Object'],s.inputs[0])
    mr=n.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=1;mr.inputs['From Max'].default_value=-.85;l.new(s.outputs['Y'],mr.inputs[0]);r=ramp(n,[(0,cols[0]),(.48,cols[1]),(1,cols[2])]);l.new(mr.outputs[0],r.inputs[0])
    v=n.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=17;l.new(c.outputs['Object'],v.inputs['Vector']);lt=n.new('ShaderNodeMath');lt.operation='LESS_THAN';lt.inputs[1].default_value=.13;l.new(v.outputs['Distance'],lt.inputs[0])
    mx=n.new('ShaderNodeMix');mx.data_type='RGBA';l.new(lt.outputs[0],mx.inputs[0]);l.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(1,1,1,1);l.new(mx.outputs[2],b.inputs['Base Color']);l.new(mx.outputs[2],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.08
    return poly(roundpoly([(0,1),(-.82,-.8),(0,-.38),(.82,-.8)],.16,8),.14,m,bev=.05,par=par)
# ---- camera, light, render
def cam(lens=24):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_start=.02;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.rotation_mode='QUATERNION';bpy.context.scene.camera=o;return o
def look(pos,tgt,roll=0):
    d=(Vector(tgt)-Vector(pos)).normalized();return d.to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion()
def spl(K,t):
    "smooth keyframes: K=[(t,(values))], Catmull-Rom"
    if t<=K[0][0]:return K[0][1]
    if t>=K[-1][0]:return K[-1][1]
    i=max(j for j in range(len(K)-1) if K[j][0]<=t);a,b=K[i],K[i+1];h=b[0]-a[0];u=(t-a[0])/h;o=[]
    for k in range(len(a[1])):
        m0=0 if i==0 else (b[1][k]-K[i-1][1][k])/(b[0]-K[i-1][0]);m1=0 if i+2>=len(K) else (K[i+2][1][k]-a[1][k])/(K[i+2][0]-a[0])
        o.append((2*u**3-3*u**2+1)*a[1][k]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*b[1][k]+(u**3-u*u)*h*m1)
    return tuple(o)
SLOW=float(os.environ.get('SLOW','1'));NN=int(os.environ.get('NN','0'));SUF=os.environ.get('SUF','')
def camkeys(o,K,N,fps=60):
    N=NN or N;fps*=SLOW
    "K=[(t,(px,py,pz, tx,ty,tz, roll, lens))]"
    pq=None
    for f in range(-1,N+1):
        v=spl(K,f/fps);q=look(v[:3],v[3:6],v[6])
        if pq and pq.dot(q)<0:q.negate()
        pq=q.copy();o.location=v[:3];o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);o.data.lens=v[7];o.data.keyframe_insert('lens',frame=f)
def objkeys(o,K,N,fps=60,scale=False):
    N=NN or N;fps*=SLOW
    for f in range(-1,N+1):
        v=spl(K,f/fps);o.location=v[:3];o.rotation_euler=[math.radians(x) for x in v[3:6]];o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
        if len(v)>6:o.scale=(v[6],)*3;o.keyframe_insert('scale',frame=f)
def light(kind,loc,rot,power,size=1,col='#ffffff',size2=None,angle=None):
    d=bpy.data.lights.new('l',kind);d.energy=power;d.color=hexc(col)[:3]
    if kind=='AREA':
        d.size=size
        if size2:d.shape='RECTANGLE';d.size_y=size2
    if kind=='SUN':d.angle=angle or .01
    if kind=='POINT':d.shadow_soft_size=size
    o=bpy.data.objects.new('l',d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=[math.radians(a) for a in rot];return o
def world(col,s):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=hexc(col);b.inputs[1].default_value=s
def render(name,N,fps=60,samples=48,expo=0,look_='AgX - Medium High Contrast',alpha=False,blur=.5,step=1,res=(1920,1080)):
    N=NN or N;name+=SUF;step=2 if SUF else step
    s=bpy.context.scene;s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    c=s.cycles;c.device='CPU' if os.environ.get('DEV')=='CPU' else 'GPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=c.device=='GPU';c.max_bounces=7;c.diffuse_bounces=4;c.glossy_bounces=3;c.transmission_bounces=4;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=6
    r=s.render;r.resolution_x,r.resolution_y=res;r.use_persistent_data=True;r.use_motion_blur=blur>0;r.motion_blur_shutter=blur or .5;r.film_transparent=alpha;s.view_settings.view_transform='Standard' if look_=='std' else 'AgX';s.view_settings.look='None' if look_=='std' else look_;s.view_settings.exposure=expo
    r.image_settings.file_format='WEBP';r.image_settings.color_mode='RGBA' if alpha else 'RGB'
    r.image_settings.quality=93
    out=os.path.join(HERE,'..','seq',name);os.makedirs(out,exist_ok=True);r.fps=fps
    pick=os.environ.get('F');fr=[int(x) for x in pick.split(',')] if pick else range(0,N,step)
    if pick:r.resolution_percentage=int(os.environ.get('P','50'));out=os.path.join(HERE,'..','work','test_'+name);os.makedirs(out,exist_ok=True)
    import time
    bar={'roomB':(136,944),'roomC':(120,956),'roomAL':(102,928),'roomBL':(102,928),'roomCL':(102,928)}.get(name);full={'roomB':(2,4),'roomC':(40,)}.get(name,())   # rows the film's black bars hide are not rendered; frames reused full size in other shots are
    if os.environ.get('REV'):fr=list(fr)[::-1]   # a second worker starts from the other end; finished frames are skipped
    for f in fr:
        r.use_border=bool(bar) and f not in full and not os.environ.get('FULL');r.use_crop_to_border=False
        if bar:r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,1-bar[1]/1080,1-bar[0]/1080
        q=os.path.join(out,f'{f:04d}.'+'webp')
        if not pick and os.path.exists(q):continue
        t=time.time();s.frame_set(f);r.filepath=q;bpy.ops.render.render(write_still=True);print('FRAME',name,f,f'{time.time()-t:.1f}s',flush=True)

def sun(d,power,col,angle=.02):
    o=light('SUN',(0,0,5),(0,0,0),power,col=col,angle=angle);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(d).to_track_quat('-Z','Y');return o
def noshadow(name):
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(name):o.visible_shadow=False

def uvbox(o,s=1.):
    me=o.data;u=me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co;nx=[abs(t) for t in p.normal];u.data[li].uv=((v.x*s+.5,v.z*s+.5) if nx[1]>=max(nx[0],nx[2]) else (v.y*s+.5,v.z*s+.5) if nx[0]>=nx[2] else (v.x*s+.5,v.y*s+.5))
    return o
