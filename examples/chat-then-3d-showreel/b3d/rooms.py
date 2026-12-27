import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *;import kit
which=sys.argv[-1];reset()
def planks(x0,x1,y0,y1,m,w=.14,L=1.3):
    l=[];y=y0;j=0
    while y<y1:
        x=x0-R.random()*L
        while x<x1:l.append(((L-.004,w-.004,.02),(x+L/2,y+w/2,-.01),0));x+=L
        y+=w;j+=1
    return boxes(l,m,.0015)
def herring(x0,x1,y0,y1,m,w=.13,k=5):
    l=[];L=w*k;s=math.sqrt(.5)
    # one zigzag column is L*sqrt2 wide; planks step by w*sqrt2 along y
    cx,cy=(x0+x1)/2,(y0+y1)/2;D=max(x1-x0,y1-y0)*.8+L;C=S=s
    for n in range(-90,90):
        for c in range(-14,15):
            for (ax,ay,lx,ly) in((n*w+c*L,n*w-c*L,L,w),(n*w+L+c*L,(n+1)*w-L-c*L,w,L)):
                u,v=ax+lx/2,ay+ly/2;X,Y=cx+u*C-v*S,cy+u*S+v*C
                if abs(X-cx)<(x1-x0)/2+L and abs(Y-cy)<(y1-y0)/2+L:l.append(((lx-.003,ly-.003,.02),(X,Y,-.01),math.pi/4))
    return boxes(l,m,.0012)
def books(x,y,z,W,rot,q,cols,h=.24):
    e=empty((x,y,z),(0,0,rot));u=0
    while u<W:
        t=q.uniform(.02,.05);hh=h*q.uniform(.7,1);c=q.choice(cols);box((t-.002,.16,hh),(u+t/2,0,hh/2),mat('bk'+c,c,.7),.003,par=e,seg=1);u+=t
if which=='A':
    W=mat('wall','#f5e7d3',.9,bump=(60,.05));box((6.4,.1,3),(0,.05,1.5),W,0);box((6.4,6,.1),(0,-3,2.95),mat('ceil','#f7f2ea',.95),0)
    box((.1,6,3),(-3.2,-3,1.5),W,0);planks(-3.2,3.2,-6,0,wood('oak','#a86a3a','#c58a55','#7c4a26',(1.2,16,16),.3))
    box((6.4,.02,.09),(0,-.01,.045),mat('skirt','#fbf8f3',.6),.004)
    for x,y in((-1.9,-1.1),(-.5,-1.1),(.9,-1.1),(-1.9,-2.8),(-.5,-2.8),(.9,-2.8)):cyl(.05,.012,(x,y,2.898),mat('dl','#fff4e0',emit=6));torus(.056,.007,(x,y,2.894),mat('alu','#c9ccd1',.3,.9))
    # desk
    wh=mat('white','#f4f1ec',.42);X=-.35;box((2.75,.72,.045),(X,-.42,.735),wood('terra','#c4694a','#d98363','#a64f35',(1,9,9),.32,.05),.012)
    drawers((X-1.12,-.42,0),wh);drawers((X+1.12,-.42,0),wh);box((1.5,.015,.012),(X,-.7,.758),mat('dmE','#2145c9',.8),.004)
    box((1.55,.5,.006),(X,-.48,.762),mat('dm','#1c3fc4',.85,sheen=.3),.002)
    monitor((X+.05,-.2,1.2),1.28,.54,'screenA.png');laptop((X+.05,-.36,.765),'laptopA.png',.34)
    box((.44,.14,.018),(X-.1,-.6,.777),mat('kbw','#f7f7f7',.4),.006)
    for r in range(4):boxes([((.022,.022,.012),(X-.1-.2+.0285*i,-.647+.031*r,.79),0) for i in range(15)],mat('key','#fdfdfd' if r else '#dfe3ea',.5),.003)
    sph(.045,(X+.3,-.6,.775),mat('kbw'),(.65,1.1,.45));box((.3,.2,.05),(X+.55,-.36,.785),mat('bkp','#7a35d8',.5),.004);box((.28,.19,.035),(X+.56,-.36,.828),mat('bkq','#f3ece2',.6),.004)
    cyl(.045,.02,(X-.95,-.3,.77),mat('cup','#ffffff',.3));plant((X-.62,-.25,.757),.12,1,.01,pot=(.05,.09,mat('cup')));grass((X-.62,-.25,.845),.035,.11,34,leafmat('gr1','#5aa52f','#a4dd55'))
    cyl(.06,.2,(X-1.12,-.3,.86),mat('jar','#ffffff',.05,trans=.95),bev=.01);cyl(.02,.17,(X+1.2,-.3,.845),mat('bot','#2f7a35',.3),bev=.01);cyl(.009,.05,(X+1.2,-.3,.95),mat('bot'))
    # headphone stand
    cyl(.055,.012,(X+.95,-.33,.763),mat('blk2','#28241f',.4));tube([(X+.95,-.33,.76),(X+.95,-.33,.98)],.008,mat('blk2'));tube([(X+.95+.075*math.cos(a),-.33,.93+.085*math.sin(a)) for a in[i*math.pi/8 for i in range(9)]],.011,mat('hpw','#e9e5df',.5))
    for s in(1,-1):cyl(.04,.035,(X+.95+s*.078,-.33,.91),mat('blk2'),rot=(0,math.pi/2,0),bev=.01)
    # frames
    box((.5,.03,.68),(1.62,-.015,1.72),mat('frb','#2a2422',.4),.006);plane(.42,.6,(1.62,-.033,1.72),img('pA','posterA.png',.15,.35))
    # shelf
    dk=mat('shelf','#4a433f',.6);SX=-2.95
    for z in(.04,.46,.88,1.3,1.72,2.14,2.56):box((.42,1.9,.03),(SX,-1.05,z),dk,.004)
    for y in(-2.0,-1.52,-1.05,-.58,-.1):box((.42,.03,2.55),(SX,y,1.3),dk,.004)
    box((.02,1.9,2.55),(SX-.21,-1.05,1.3),mat('shb','#5a514b',.8),0);q=random.Random(5);cols=['#e8dfd2','#c8472f','#e9a13a','#5a7d3a','#a03d6b','#f4f1ec','#5b3fa8','#d56a8a']
    for j,z in enumerate((.055,.475,.895,1.315,1.735,2.155)):
        for i,y in enumerate((-1.76,-1.285,-.815,-.34)):
            k=(i*3+j*2)%6;c=q.choice(cols)
            if k in(0,3):books(SX+.05,y+.19,z,.3,-math.pi/2,q,cols)
            elif k==1:box((.26,.32,.2),(SX+.05,y,z+.1),mat('bas','#e6dccb',.9,bump=(90,.3)),.02)
            elif k==2:sph(.09,(SX+.08,y,z+.09),mat('or'+c,c,.4));sph(.05,(SX+.08,y,z+.2),mat('or'+c))
            elif k==4:plant((SX+.08,y,z),.1,1,.01,pot=(.07,.12,mat('cup')));grass((SX+.08,y,z+.12),.05,.16,40,leafmat('gr1','#5aa52f','#a4dd55'))
            else:cyl(.08,.1,(SX+.08,y,z+.05),mat('lampb','#d8c7ad',.5));cyl(.11,.14,(SX+.08,y,z+.2),mat('shade','#fff3dd',.8,emit=.8),r2=.07)
    trail((SX+.2,-.3,1.72),.55,10,leafmat('gr1','#5aa52f','#a4dd55'))
    chairA((X-.42,-1.12,0),math.radians(158))
    # window with blinds
    wx=3.1;box((.12,.5,3),(wx,-.25,1.5),W,0);box((.12,5.5,.45),(wx,-3.2,.225),W,0);box((.12,5.5,.35),(wx,-3.2,2.75),W,0);box((.32,3.6,.04),(wx-.1,-2.3,.47),wood('oak'),.008)
    for y in(-.5,-1.7,-2.9,-4.1):box((.06,.06,2.2),(wx,y,1.55),mat('wfr','#ffffff',.4),.004)
    sl=mat('slat','#fffaf2',.5);n=mat('slat').node_tree
    for z in range(22):box((.085,3.5,.006),(wx-.16,-2.3,.62+z*.092),sl,.002,rot=(0,.42,0),seg=1)
    for y in(-.8,-2.3,-3.8):box((.004,.02,2.1),(wx-.12,y,1.58),sl,0)
    sky=mat('sky','#bfe3ff',emit=5);box((.02,9,5),(6.4,-3,2),sky,0)
    for i in range(7):box((.4,.7,1.2+R.random()*2),(5.8,-.2-i*.95,.9),mat('bld%d'%(i%3),['#7c93b5','#a8b7cc','#5e7391'][i%3],.6,emit=.35),0)
    # greenery
    plant((2.22,-.95,0),1.95,17,.4,spread=.34,seed=6,pot=(.24,.52,mat('conc','#8d857a',.85,bump=(30,.2))),m=leafmat('leafA','#3f8f2a','#8fd04a'))
    pl=leafmat('palm','#2f7a35','#5fae4b')
    def palm(x,y,z,H,n,seed,S=.2):
        q=random.Random(seed)
        for i in range(n):
            a=i*2.4;r=H*q.uniform(.45,.75);t=H*q.uniform(.7,1.05);P=[(x+math.cos(a)*r*u,y+math.sin(a)*r*u,z+t*math.sin(u*1.9)/1.0) for u in[j/9 for j in range(10)]];tube(P[::3],.006,mat('stem','#5c8a3a',.6))
            for j in range(3,10):
                for s in(1,-1):leaf('plain',S*(1.2-.06*j),P[j],(-.35,0,a-math.pi/2+s*.95),pl)
    palm(-2.35,-1.75,0,.95,11,8,.24);cyl(.17,.3,(-2.35,-1.75,.15),mat('terra2','#c05a36',.7),r2=.2)
    plant((-1.72,-3.42,.1),1.05,13,.34,'plain',leafmat('leafC','#4d8f22','#c3dd5b'),.36,9)
    # armchair + cushions + rug
    fab=mat('fab','#d9cdbd',.95,sheen=.5,bump=(120,.25));e=empty((-1.0,-3.15,0),(0,0,.35))
    box((1.15,1.0,.3),(0,0,.24),fab,.13,par=e,seg=8);tube([(-.55,.4,.45),(-.6,-.1,.5),(-.4,-.5,.62),(0,-.6,.68),(.4,-.5,.62),(.6,-.1,.5),(.55,.4,.45)],.16,fab,par=e)
    def cush(x,y,z,r,c,rot):o=box((.42,.16,.42),(x,y,z),mat('cu'+c,c,.95,sheen=.5,bump=(150,.3)),.075,rot=rot,par=e,seg=8)
    cush(-.32,-.05,.62,0,'#efe6da',(-.4,.5,.4));cush(.14,-.1,.6,0,'#f0a184',(-.5,.75,.1))
    cyl(1.5,.02,(.75,-2.35,.012),mat('rug','#ddcfb8',.98,sheen=.3,bump=(200,.4)),seg=96)
    for i in range(7):torus(.2+i*.19,.012,(.75,-2.35,.022),mat('rug2','#c8b595',.98))
    # lights
    sun((-.8,.42,-.4),17,'#ffcf96');noshadow('sky');noshadow('bld');light('AREA',(2.7,-2.3,1.6),(0,82,0),55,2,'#fff0dc',3);light('AREA',(-.4,-4.8,2.6),(38,0,0),60,2.5,'#ffe7cb');world('#ffe9cf',.55)
    N=66;LG=bool(SUF);c=cam();camkeys(c,[(0,(-.62,-1.95,1.42,-.05,-.35,1.02,13,21)),(.12,(-.5,-2.5,1.4,.1,-.35,1.05,11,20)),(.24,(-.2,-3.35,1.36,.35,-.35,1.1,3,19)),(.42,(.12,-3.85,1.32,.42,-.35,1.12,0,18.5)),(.6,(.18,-4.05,1.28,.42,-.35,1.2,-5,18)),(.82,(.2,-4.2,1.2,.36,-.35,1.3,-11,17.5)),(1.1,(.2,-4.28,1.16,.32,-.35,1.36,-14,17.2))] if not LG else [(0,(-.62,-1.95,1.42,-.05,-.35,1.02,13,21)),(.3,(-.45,-2.7,1.4,.1,-.35,1.05,9,20)),(.75,(-.1,-3.6,1.36,.35,-.35,1.08,2,19)),(1.3,(.1,-3.95,1.32,.36,-.35,1.12,0,18.5)),(3.4,(.16,-3.55,1.3,.3,-.35,1.1,-1,18.5))],N)
    a=arrow(par=c);objkeys(a,[(0,(-.05,.08,-1.3,20,-66,-48,.3)),(.12,(-.05,.0,-1.2,-30,-20,-150,.3)),(.24,(-.12,-.08,-1.0,-10,60,-60,.3)),(.42,(-.12,-.16,-.9,-12,84,-6,.36)),(.55,(-.17,-.24,-.8,-20,48,14,.34)),(.7,(-.2,-.33,-.74,-26,12,22,.33)),(.86,(-.19,-.38,-.72,-28,0,5,.33)),(1.1,(-.18,-.395,-.71,-28,0,0,.33))] if not LG else [(0,(-.05,.08,-1.3,20,-66,-48,.3)),(.3,(-.05,.0,-1.2,-30,-20,-150,.3)),(.6,(-.2,-.1,-1.1,-10,60,-60,.28)),(1.0,(-.45,-.2,-1.1,-12,84,-6,.26)),(1.6,(-.75,-.36,-1.1,-20,48,14,.26)),(3.4,(-1.25,-.5,-1.1,-28,20,30,.26))],N)
    a.rotation_mode='XYZ'
    # paper thrown past the lens
    pp=cloth(.42,.58,(0,0,0),(0,0,0),mat('pap','#fff8ee',.8),lambda u,v:(u-.5,v-.5,.1*math.sin(u*5+v*3)+.05*math.sin(v*8)),24);pp.parent=c
    objkeys(pp,[(0,(.12,-.02,-1.9,20,40,0,.45)),(.12,(.25,.04,-1.8,40,10,20,.5)),(.3,(.6,-.02,-1.4,30,-20,35,.7)),(.5,(.88,-.05,-1.05,20,-30,60,.85)),(.66,(1.75,.05,-.9,0,-40,80,.9))] if not LG else [(0,(.12,-.02,-1.9,20,40,0,.45)),(.3,(.25,.04,-1.8,40,10,20,.5)),(.7,(.6,-.02,-1.4,30,-20,35,.7)),(1.0,(1.1,-.05,-1.05,20,-30,60,.8)),(1.3,(2.1,.05,-.9,0,-40,80,.9))],N)
    render('roomA',N,samples=56,expo=.32)
else:
    # dark slat and stone office
    sw=wood('slatw','#a9713f','#c98d55','#7c4d28',(14,14,1.2),.45,.18);hb=mat('hole','#2a201a',.9)
    def slats(x0,x1,z0,z1,y=-.02,p=.052):box((x1-x0,.02,z1-z0),((x0+x1)/2,y+.03,(z0+z1)/2),hb,0);boxes([((p*.68,.035,z1-z0),(x0+p*(i+.5),y,(z0+z1)/2),0) for i in range(int((x1-x0)/p))],sw,.003)
    def stone(x0,x1,z0,z1,y,seed):
        q=random.Random(seed);sm=mat('stone','#4b4643',.72,bump=(9,1));nn=sm.node_tree
        if 'done' not in sm:
            sm['done']=1;n=nn.nodes;l=nn.links;b=n['Principled BSDF'];g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=5;t.inputs['Detail'].default_value=8;co=n.new('ShaderNodeTexCoord');l.new(co.outputs['Object'],t.inputs['Vector']);r=ramp(n,[(.3,'#2b2725'),(.55,'#5d5651'),(.75,'#97897b')]);ad=n.new('ShaderNodeMath');ad.inputs[1].default_value=0;mm=n.new('ShaderNodeMath');mm.operation='MULTIPLY_ADD';mm.inputs[1].default_value=.35;mm.inputs[2].default_value=-.17;l.new(g.outputs['Random Per Island'],mm.inputs[0]);l.new(mm.outputs[0],ad.inputs[1]);l.new(t.outputs['Fac'],ad.inputs[0]);l.new(ad.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color'])
            for nd in n:
                if nd.type=='BUMP':nd.inputs['Distance'].default_value=.05
        # voronoi cells clipped from a rectangle -> chunky rubble stones
        s=.17;P=[]
        nx=int((x1-x0)/s)+3;nz=int((z1-z0)/(s*.8))+3
        for i in range(-1,nx):
            for j in range(-1,nz):P.append((x0+(i+.5*(j%2)+q.uniform(-.36,.36))*s,z0+(j+q.uniform(-.36,.36))*s*.8))
        bm=bmesh.new()
        for i,(px,pz) in enumerate(P):
            C=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
            for k,(qx,qz) in enumerate(P):
                if k==i or abs(qx-px)>s*3 or abs(qz-pz)>s*3:continue
                mx,mz,dx,dz=(px+qx)/2,(pz+qz)/2,qx-px,qz-pz;d=lambda p:(p[0]-mx)*dx+(p[1]-mz)*dz+.0035*math.hypot(dx,dz);o=[]
                for a in range(len(C)):
                    A,B=C[a-1],C[a];da,db=d(A),d(B)
                    if (da<=0)!=(db<=0):u=da/(da-db);o.append((A[0]+(B[0]-A[0])*u,A[1]+(B[1]-A[1])*u))
                    if db<=0:o.append(B)
                C=o
                if len(C)<3:break
            if len(C)<3:continue
            cx=sum(p[0] for p in C)/len(C);cz=sum(p[1] for p in C)/len(C);dp=q.uniform(.03,.1);tl=(q.uniform(-.3,.3),q.uniform(-.3,.3))
            v0=[bm.verts.new((p[0],y,p[1])) for p in C];v1=[bm.verts.new((cx+(p[0]-cx)*.95,y-dp*.7+(p[0]-cx)*tl[0]+(p[1]-cz)*tl[1],cz+(p[1]-cz)*.95)) for p in C];k0=q.uniform(-.03,.03);v2=[bm.verts.new((cx+k0+(p[0]-cx)*.6,y-dp+(p[0]-cx)*tl[0]*.8+(p[1]-cz)*tl[1]*.8+q.uniform(-.012,.012),cz-k0+(p[1]-cz)*.6)) for p in C];ct=bm.verts.new((cx+k0,y-dp-q.uniform(-.005,.015),cz))
            n=len(C)
            for a in range(n):b_=(a+1)%n;bm.faces.new((v0[a],v0[b_],v1[b_],v1[a]));bm.faces.new((v1[a],v1[b_],v2[b_],v2[a]));bm.faces.new((v2[a],v2[b_],ct))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('stone');bm.to_mesh(me);bm.free();obj('stone',me,sm);box((x1-x0,.02,z1-z0),((x0+x1)/2,y+.015,(z0+z1)/2),hb,0)
    stone(-1.2,-.42,0,2.6,0,3);stone(.42,1.32,0,2.6,0,4);stone(-.42,.42,0,.75,0,5);slats(-.42,.42,.72,2.7,-.05);slats(-2.05,-1.2,0,2.7);slats(1.32,2.35,0,2.7)
    box((8,.1,3),(0,.12,1.5),mat('wallb','#5a4636',.9),0);box((8,7,.1),(0,-3.4,2.75),mat('ceilb','#e8d6bd',.9),0)
    pw=wood('panel','#b98d64','#cfa67c','#9a7048',(3,3,.7),.5,.05);box((.06,5,2.7),(2.42,-2.5,1.35),pw,.003);herring(-3.6,2.5,-6,0,wood('parq','#b77f4c','#d29c66','#925c33',(1.6,14,14),.28,.22))
    bx=(-1.5,1.5);tw=wood('desk','#b9793f','#d19455','#8f5a2c',(1.2,12,12),.32,.05);box((2.75,.74,.055),(0,-.42,.735),tw,.008);wh=mat('white','#f1eeea',.42);drawers((-1.12,-.44,0),wh,.42);drawers((1.12,-.44,0),wh,.42)
    for x in(-.81,.87):box((.78,.24,.045),(x,-.13,1.62),tw,.006);box((.74,.02,.008),(x,-.2,1.594),mat('led','#ffd9a0',emit=14),0);box((.78,.24,.045),(x,-.13,2.12),tw,.006);box((.74,.02,.008),(x,-.2,2.094),mat('led'),0)
    # riser with gear
    box((1.95,.26,.028),(0,-.2,.93),tw,.006)
    for x in(-.9,-.35,.35,.9):box((.03,.24,.15),(x,-.2,.845),tw,.004)
    monitor((0,-.14,1.35),1.02,.56,'screenB.png',emit=.62);laptop((0,-.33,.945),'laptopB.png',.34,emit=.6);pass
    dk=mat('gear','#1d1b1c',.35);mm=mat('mini','#d9d9dc',.28,.8)
    box((.2,.2,.07),(.46,-.2,.98),mm,.022,seg=6);box((.16,.12,.035),(-.36,-.22,.962),dk,.008);box((.11,.11,.03),(-.52,-.2,.96),dk,.008)
    for x in(-.72,.72):
        box((.15,.15,.13),(x,-.19,1.01),wood('cube','#8a5a33','#a87245','#6b4022',(6,6,1),.5,.05),.008);grass((x,-.19,1.075),.055,.13,90,leafmat('gr1','#5aa52f','#b2e65c'),int(x*10)+20)
    for i,x in enumerate((-.62,-.2,.18,.6)):
        box((.34 if i!=1 else .1,.18,.06),(x,-.24,.8),dk,.006)
        for k in range(5):cyl(.011,.012,(x-.12+k*.055,-.335,.8),mat('kn%d'%(k%3),['#c9c9c9','#ff6a2b','#59d0ff'][k%3],.3,emit=[0,1.5,1.5][k%3]),rot=(math.pi/2,0,0),bev=.002)
    box((.11,.05,.12),(1.02,-.3,.83),mat('orclk','#ff7a1c',.4),.014,seg=5);plane(.085,.07,(1.02,-.3262,.838),mat('lcd','#c8f56a',emit=1));box((.09,.05,.07),(.86,-.32,.8),mat('ylg','#ffd23b',.4),.012)
    e=empty((-1.02,-.34,.87),(-.28,0,.35));box((.13,.012,.22),(0,0,.02),dk,.008,par=e);plane(.12,.2,(0,-.008,.02),img('pB','posterB.png',.7),par=e)
    e=empty((1.18,-.36,.86),(-.2,0,-.3));box((.13,.012,.2),(0,0,.01),dk,.008,par=e);plane(.12,.18,(0,-.008,.01),img('scrlaptopB.png','laptopB.png',1.2),par=e)
    box((.42,.13,.016),(0,-.62,.772),mm,.006);sph(.04,(.32,-.62,.77),mat('ms','#ff5a3c',.35),(.7,1.1,.5))
    # lamp, bottle, poster, trailing plants
    lr=mat('lampr','#ff5a4d',.35,emit=.5);cyl(.07,.02,(1.05,-.5,.775),lr);tube([(1.05,-.5,.77),(1.05,-.5,.95)],.009,lr);sph(.125,(1.05,-.5,1.06),lr,(1,1,.92))
    for k in range(7):torus(.125*math.sin((k+1)*math.pi/8),.0035,(1.05,-.5,1.06+.115*math.cos((k+1)*math.pi/8)),lr)
    cyl(.04,.13,(-1.12,-.45,.83),mat('btl','#e89a5a',.3));cyl(.02,.05,(-1.12,-.45,.92),mat('btl'))
    box((.52,.03,.76),(1.82,-.06,1.32),dk,.006);plane(.49,.73,(1.82,-.0765,1.32),img('pB2','posterB.png',.25));box((.5,.05,.03),(1.82,-.1,1.78),mat('brass','#d6b27a',.3,.9),.006);box((.46,.03,.006),(1.82,-.1,1.762),mat('led'),0)
    g=leafmat('tr','#4f9a2c','#a6d94f')
    for x,y in((-1.1,1.64),(1.15,1.64),(-1.0,2.14),(1.05,2.14)):cyl(.07,.1,(x,-.14,y+.05),mat('potw','#efe9e0',.5));grass((x,-.14,y+.1),.05,.13,40,g,int(y*9));trail((x,-.24,y+.08),.62,11,g,int(x*10+y),.13)
    for x,z in((-.65,1.645),(.75,1.645)):
        for k in range(6):c=['#e8dfd2','#c8472f','#e9a13a','#7d6a55'][k%4];box((.028,.14,.17+.02*(k%3)),(x+k*.032,-.13,z+.09),mat('bb'+c,c,.7),.002,seg=1)
    # plant, sofa, rug, curtain window
    plant((-1.62,-.5,0),1.75,18,.36,spread=.32,seed=11,pot=(.2,.36,mat('potw','#efe9e0',.5)))
    vel=mat('vel','#7b6250',.92,sheen=.8,bump=(40,.15));e=empty((-2.25,-1.75,0),(0,0,.1));box((1.75,1.5,.42),(0,0,.3),vel,.2,par=e,seg=10);box((1.5,.5,.55),(-.12,.45,.62),vel,.22,rot=(.12,0,.08),par=e,seg=10);box((.6,1.15,.36),(-.62,-.05,.6),vel,.17,par=e,seg=10)
    def ru(u,v):return(u-.5,v-.5,.012+.004*math.sin(u*31)*math.sin(v*17))
    cloth(4.0,1.75,(-.35,-1.55,0),(0,0,0),mat('rugw','#f6f1ea',.98,sheen=.6,bump=(260,.6)),ru,60,.012)
    cur=mat('cur','#fbf7f2',.9);cn=cur.node_tree;tr=cn.nodes.new('ShaderNodeBsdfTranslucent');mx=cn.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.6;cn.links.new(cn.nodes['Principled BSDF'].outputs[0],mx.inputs[1]);cn.links.new(tr.outputs[0],mx.inputs[2]);cn.links.new(mx.outputs[0],cn.nodes['Material Output'].inputs[0])
    cloth(1,2.6,(-2.95,-.22,0),(math.pi/2,0,0),cur,lambda u,v:(u*.85,v,.05*math.sin(u*46)),90);box((.05,.06,2.7),(-3.0,-.3,1.35),dk,0);box((.02,5,3),(-4.6,-2,1.5),mat('sky','#cfe6ff',emit=4),0);box((1.6,.02,3),(-3.8,.05,1.5),mat('sky'),0)
    ch=chairB((.34,-1.1,0),math.radians(128));ch.scale=(.9,)*3
    sun((.75,.45,-.42),5,'#ffd2a0',.03);noshadow('sky');light('AREA',(-2.9,-2.4,1.7),(0,-80,0),120,2.2,'#fff0dc',2.6);light('AREA',(.3,-4.4,2.6),(35,0,0),70,2.5,'#ffe2bf');world('#ffe9cf',.35)
    if which=='B':
        N=45;c=cam();camkeys(c,[(0,(.12,-4.15,.42,.1,-.3,.72,0,25)),(.25,(.02,-4.2,.42,.02,-.3,.78,0,24.5)),(.45,(-.08,-4.3,.42,-.1,-.3,.86,1,23.5)),(.55,(-.05,-4.35,.45,-.05,-.3,.95,9,22)),(.64,(.05,-4.35,.45,0,-.3,1.0,13,21)),(.74,(.1,-4.2,.42,0,-.3,.85,4,22))] if not SUF else [(0,(.3,-4.3,.5,.1,-.3,.8,2,24)),(2.3,(-.02,-3.55,.72,0,-.3,.9,0,24))],N)
        a=arrow(par=c,cols=('#f2402c','#e8220f','#d01404'));objkeys(a,[(0,(-.1,-1.0,-1.2,-30,0,40,.26)),(.36,(-.1,-.85,-1.2,-30,0,40,.26)),(.46,(-.32,-.4,-1.2,-30,30,40,.26)),(.56,(-.66,-.06,-1.4,-20,50,10,.24)),(.64,(-.55,.08,-1.7,0,70,-40,.22)),(.75,(-.2,.14,-2.3,0,80,-70,.2))] if not SUF else [(0,(-1.3,-.3,-1.2,-30,0,40,.26)),(.5,(-.62,-.1,-1.3,-30,30,40,.24)),(1.0,(-.2,.3,-1.7,-20,60,10,.22)),(1.6,(.7,.42,-2.0,0,80,-50,.2)),(2.0,(1.7,.5,-2.0,0,90,-70,.2))],N)
        render('roomB',N,samples=56,expo=.2)
    else:
        N=50;c=cam();camkeys(c,[(0,(.0,-1.72,1.12,0,-.1,1.16,0,24)),(.83,(0,-1.62,1.13,0,-.1,1.17,0,24)),(1.7,(0,-1.52,1.13,0,-.1,1.17,0,24))],N)
        for o in [ch]+list(ch.children_recursive):   # dark graphite close to the lens, as the Reel
            for m in (o.data.materials if o.data and hasattr(o.data,'materials') else []):
                b=m and m.use_nodes and m.node_tree.nodes.get('Principled BSDF')
                if b and not m.get('dk'):k=b.inputs['Base Color'];k.default_value=[v*.16 for v in k.default_value[:3]]+[1];m['dk']=1
        objkeys(ch,[(0,(.02,-1.36,.3,0,0,150)),(.1,(.13,-1.38,.3,0,0,150)),(.2,(.36,-1.4,.28,0,0,140)),(.32,(.72,-1.38,.25,0,0,130)),(.45,(1.25,-1.35,.2,0,0,125)),(.6,(1.9,-1.3,.2,0,0,120))],N)
        a=arrow(par=c,cols=('#f2402c','#e2230f','#c01404'));objkeys(a,[(0,(.6,-.2,-.85,-50,40,60,.2)),(.2,(.3,-.22,-.8,-58,30,55,.22)),(.36,(.1,-.25,-.75,-60,18,30,.24)),(.55,(-.02,-.29,-.7,-56,4,6,.25)),(.83,(-.03,-.3,-.68,-54,0,0,.26)),(1.7,(-.05,-.31,-.68,-50,4,8,.26))],N)
        for d in(c.data,):d.dof.use_dof=True;d.dof.focus_distance=1.55;d.dof.aperture_fstop=2.2
        render('roomC',N,samples=56,expo=-.25)
