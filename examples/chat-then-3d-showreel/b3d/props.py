import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
S=sys.argv[-1];reset()
def text(t,size,depth,m,loc=(0,0,0),rot=(0,0,0),par=None,font='/System/Library/Fonts/SFNSRounded.ttf',bev=.0):
    c=bpy.data.curves.new('tx','FONT');c.body=t;c.size=size;c.extrude=depth;c.bevel_depth=bev;c.align_x='CENTER';c.align_y='CENTER'
    try:c.font=bpy.data.fonts.load(font)
    except Exception:pass
    return obj('tx',c,m,loc,rot,par=par)
def studio(k=1,col='#ffffff'):
    light('AREA',(-3,-3,5),(38,-28,0),420*k,3,col);light('AREA',(4,-3,3),(55,45,0),200*k,3,'#fff1e2');light('AREA',(0,3,4),(-45,0,0),160*k,3)
def catch(s=30):
    p=plane(s,s,(0,0,0),mat('sh','#ffffff',.9),(-math.pi/2,0,0));p.is_shadow_catcher=True;return p
def topcam(x,y,z,tx,ty,roll,lens,N,push=.03):
    c=cam();camkeys(c,[(0,(x,y,z,tx,ty,0,roll,lens)),(N/60,(x*(1-push),y*(1-push),z*(1-push),tx,ty,0,roll,lens))],N);return c
PI=math.pi
if S=='keys':
    # mechanical keycaps on a cutting mat
    g=mat('mat','#eceae7',.92,bump=(300,.35));plane(9,9,(0,0,-.002),g,(-PI/2,0,0));ln=mat('ln','#17171a',.9);L=[]
    for i in range(-14,15):
        if i%5==0:
            for k in range(-50,50):L.append(((.03,.0045,.001),(k*.06,i*.2,0),0));L.append(((.0045,.03,.001),(i*.2+.1,k*.06,0),0))
        L.append(((8,.0045,.001),(0,i*.2+.08,0),0));L.append(((.0045,8,.001),(i*.2,0,0),0))
    boxes(L,ln,0)
    keys=[]
    def tray(x0,y,w,c):
        m=mat('tr'+c,c,.42)
        box((w,.27,.05),(x0+w/2,y,.025),m,.006)
        for yy in(-.125,.125):box((w,.02,.11),(x0+w/2,y+yy,.055),m,.006)
        for xx in(.01,w-.01):box((.02,.27,.11),(x0+xx,y,.055),m,.006)
    def key(x,y,c,t):
        e=empty((x,y,.075));m=mat('k'+c,c,.35,coat=.25);bm=bmesh.new();V=[]
        for s,z in((.098,0),(.094,.04),(.066,.095)):V.append([bm.verts.new((a*s,b*s,z)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
        bm.faces.new(V[0][::-1]);bm.faces.new(V[2])
        for q in range(2):
            for i in range(4):bm.faces.new((V[q][i],V[q][(i+1)%4],V[q+1][(i+1)%4],V[q+1][i]))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.009,segments=3,affect='EDGES');me=bpy.data.meshes.new('key');bm.to_mesh(me);bm.free();obj('key',me,m,smooth=True,par=e).modifiers.new('w','WEIGHTED_NORMAL')
        if t:text(t,.088,.001,mat('kt','#ffffff',.5),(0,0,.0965),par=e)
        keys.append(e);return e
    W=.205;x0=-.98
    tray(x0,.14,.27,'#e6e3f2');e=key(x0+.135,.14,'#f1eefc','');sph(.03,(0,0,.092),mat('orb','#7a5cff',.25,coat=1),(1,1,.3),par=e);sph(.014,(.006,.008,.1),mat('orb2','#ffb545',.3),(1,1,.4),par=e)
    n=7;w=W*n+.05;tray(x0+.28,.14,w,'#f0801c')
    for i,c in enumerate('WELCOME'):key(x0+.28+.025+W*(i+.5),.14,'#e23a1c',c)
    tray(x0,-.14,W*2+.05,'#e07be0')
    for i,c in enumerate('TO'):key(x0+.025+W*(i+.5),-.14,'#cf5fe0',c)
    xx=x0+W*2+.06;ww=x0+.28+w-xx;tray(xx,-.14,ww,'#1f63e0');k=(ww-.03)/7
    for i,c in enumerate('MYBRAND'):e=key(xx+.015+k*(i+.5),-.14,'#f2ac12',c);e.scale=(k/W,1,1)
    def cable(P,c):tube(P,.011,mat('cb'+c,c,.6,bump=(260,1)));
    cable([(x0-.02,.17,.05),(x0-.35,.2,.03),(x0-.8,.12,.03),(x0-2,.16,.03)],'#a21caf');R1=x0+.28+w
    cable([(R1+.02,-.02+.06,.05),(R1+.4,.06,.03),(R1+1.4,.1,.03)],'#c9921a');cable([(R1+.02,-.06,.05),(R1+.4,-.02,.03),(R1+1.4,-.07,.03)],'#2741b8')
    for y,xz in((.04,R1),(-.06,R1),(.17,x0)):cyl(.016,.05,(xz+(.03 if xz>0 else -.03),y,.05),mat('bk','#222',.4),rot=(0,PI/2,0),bev=.004)
    N=59;topcam(.02,-.62,2.55,.05,-.03,2.2,36,N,.05)
    # keys press in turn
    for i,e in enumerate(keys):
        z=e.location.z
        for f,d in((0,0),(6+i*2,0),(9+i*2,-.022),(14+i*2,0)):e.location.z=z+d;e.keyframe_insert('location',frame=f)
    a=arrow();objkeys(a,[(0,(.55,-.75,.45,-20,20,10,.17)),(.12,(.95,-.45,.5,-10,-25,20,.17)),(.25,(1.1,-.02,.55,10,30,60,.17)),(.4,(.95,.4,.6,30,20,115,.17)),(.6,(.45,.68,.6,50,50,150,.16)),(.98,(-.1,.75,.6,30,86,175,.16))],N)
    sun((.5,.35,-1),3.4,'#fff4e4',.05);light('AREA',(2.2,2,2.6),(-35,38,0),70,1.6);world('#dfe6f2',.75);render('keys',N,samples=40,expo=-.75,look_='std')
elif S=='cloud':
    U=empty((.42,-.9,.62));um=mat('um','#d44be8',.45,coat=.2);um2=mat('um','#d44be8');k=8;V=[];F=[];M=10
    for j in range(M+1):
        t=j/M
        for i in range(k*8):
            a=i/(k*8)*2*PI;f=abs(math.cos(a*k/2));rr=.82*math.sin(t*PI/2*.96)*(1-.035*(1-f)*t);zz=.44*math.cos(t*PI/2*.96)-.05*(1-f)*t+.045*f*t*t*0;V.append((rr*math.cos(a),rr*math.sin(a),zz+(-.0 if t<1 else .035*(1-f))))
    n_=k*8
    for j in range(M):
        for i in range(n_):F.append((j*n_+i,j*n_+(i+1)%n_,(j+1)*n_+(i+1)%n_,(j+1)*n_+i))
    me=bpy.data.meshes.new('umb');me.from_pydata(V,[],F);o=obj('umb',me,um,par=U,smooth=True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.008;al=mat('alu','#e4e4ea',.25,.8)
    for i in range(k):a=(i+.5)/k*2*PI;a=i/k*2*PI;tube([(.82*math.sin(t*PI/2*.96)*math.cos(a)*.99,.82*math.sin(t*PI/2*.96)*math.sin(a)*.99,.44*math.cos(t*PI/2*.96)-.012) for t in(0.02,.35,.7,1)],.006,al,par=U)
    tube([(0,0,.5),(0,0,-.75)],.014,al,par=U,bez=False);tube([(0,0,-.72),(0,0,-.95),(-.06,0,-1.04),(-.14,0,-1.0),(-.15,0,-.93)],.032,mat('hdl','#b44fd0',.3,coat=.5),par=U);cyl(.012,.12,(0,0,.5),al,par=U)
    N=18;c=cam();camkeys(c,[(0,(.0,-5.2,-.35,.0,0,.15,0,34)),(.3,(.0,-5.2,-.35,.0,0,.15,0,34))],N);objkeys(U,[(0,(.42,-.9,.75,-14,8,0)),(.3,(.38,-.9,.66,-12,3,14))],N)
    sun((-.4,.7,-.75),3.6,'#fff6e8',.1);world('#a9cfff',.9);render('cloud',N,samples=36,expo=-.5,look_='std',alpha=True)
elif S=='tablet':
    wh=mat('wh','#f3f5fa',.6);plane(20,20,(0,0,0),wh,(-PI/2,0,0));o=mat('or','#ff6a1c',.4,coat=.3)
    cyl(1.25,.07,(.25,0,.035),o,bev=.03,seg=96)
    e=empty((-.05,-.05,.98),(-.24,0,.5));box((2.1,.16,1.42),(0,.05,0),mat('ye','#ffab1a',.35),.07,par=e,seg=6);box((2.02,.06,1.34),(0,-.06,0),mat('blk','#15161a',.3),.05,par=e,seg=6);plane(1.9,1.19,(0,-.0915,0),img('ed','editor.png',.9,.2),par=e)
    P=[(-.95,.22,.72),(-1.1,.1,.83),(-1.16,-.05,.72),(-1.14,-.08,.3)]
    def rib(P,w,m,par=None):
        V=[];n=60
        K=[(i/(len(P)-1),p) for i,p in enumerate(P)]
        for i in range(n+1):p=spl(K,i/n);V+=[(p[0],p[1]-w/2,p[2]),(p[0],p[1]+w/2,p[2])]
        me=bpy.data.meshes.new('r');me.from_pydata(V,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]);q=obj('r',me,m,smooth=True,par=par);s=q.modifiers.new('s','SOLIDIFY');s.thickness=.02;return q
    rd=mat('rd','#e8331a',.35,coat=.3);h=empty((0,0,0),(PI/2,0,PI/2),e);r=rib([(-.62,0,.79),(-1.12,0,.79),(-1.13,0,.3)],.3,o,e)
    r2=rib([(-.55,0,.03),(-.1,0,.3),(.35,0,.06),(.75,0,.2),(1.15,0,.03)],.42,rd);r2.location=(.0,-.95,.04);r2.rotation_euler=(0,0,-.35)
    for i in range(26):x=-4.2+i*.13;cyl(.075,3.6,(x,2.2+.05*math.sin(i*1.3),1.8),mat('cv','#a9bdf0',.7),bev=0)
    for i in range(4):cyl(2.1-.3*i,.28,(3.1,2.8,.14+i*.28),mat('wh'),bev=.03,seg=96)
    N=17;c=cam();camkeys(c,[(0,(.35,-5.0,1.7,.1,0,.9,-3,40)),(.28,(.1,-4.7,1.6,.1,0,.9,-1,40))],N);studio(.8);sun((-.5,.6,-.8),2.4,'#fff',.08);world('#dfe8ff',.9);render('tablet',N,samples=40,expo=-.45,look_='std')
elif S=='case':
    m=mat('sc','#ff8a6a',.32,coat=.4);d=mat('scd','#e86a4e',.4);al=mat('al','#4a4a52',.3,.8);E=empty()
    box((.98,.46,1.36),(0,0,0),m,.12,par=E,seg=8)
    for i in range(13):x=-.42+i*.07;box((.034,.49,1.2),(x,0,0),m,.015,par=E)
    box((1.005,.02,1.385),(0,0,0),d,.01,par=E);box((1.006,.03,1.386),(0,.0,0),mat('zip','#ffd1c0',.4),.01,par=E)
    for sx in(-1,1):tube([(sx*.17,.12,.6),(sx*.17,.12,1.2)],.018,al,par=E,bez=False)
    box((.42,.07,.075),(0,.12,1.22),al,.03,par=E,seg=5);tube([(-.12,0,.69),(-.1,0,.77),(.1,0,.77),(.12,0,.69)],.022,al,par=E)
    pk=mat('pk','#e0207a',.4)
    for sx in(-1,1):
        for sy in(-1,1):box((.12,.12,.1),(sx*.38,sy*.15,-.7),pk,.03,par=E);cyl(.075,.05,(sx*.38,sy*.15,-.79),al,rot=(PI/2,0,.5*sx),par=E,bev=.015);cyl(.04,.055,(sx*.38,sy*.15,-.79),mat('hub','#e8e8ee',.3,.6),rot=(PI/2,0,.5*sx),par=E,bev=.01)
    N=42;c=cam();camkeys(c,[(0,(0,-6,.9,0,0,.12,0,58)),(.7,(0,-6,.9,0,0,.12,0,58))],N);objkeys(E,[(0,(0,0,0,0,0,-52)),(.3,(0,0,0,4,-10,-38)),(.7,(0,0,0,6,-14,-24))],N)
    studio(1);world('#fff',.8);render('case',N,samples=36,alpha=True,expo=-.35,res=(1000,1080),step=2,look_='std')
elif S=='bits':
    # small floating objects, one frame each: cup, heart, flower, spring, note, dice, clock
    c=cam(60);c.location=(0,-5,.0);c.rotation_quaternion=look((0,-5,0),(0,0,0));studio(.9);world('#fff',.8);it=[]
    def g():e=empty((0,0,0));it.append(e);return e
    o=mat('or','#f5921e',.35,coat=.3)
    e=g();cyl(.28,.9,(0,0,-.1),o,r2=.36,par=e,bev=.05);cyl(.37,.12,(0,0,.42),mat('lid','#ffb54a',.35),par=e,bev=.03);tube([(.34,0,.25),(.62,0,.2),(.6,0,-.15),(.32,0,-.2)],.05,o,par=e);tube([(.1,0,.45),(.16,0,.95)],.03,mat('str','#ffe1a8',.4),par=e,bez=False);e.rotation_euler=(.2,.3,.2)
    e=g();hp=[(16*math.sin(a)**3/17*.8,(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17*.8) for a in[i*2*PI/60 for i in range(60)]];poly(hp[2:59],.34,mat('ht','#ff8fd0',.45,sheen=.4),bev=.035,par=e,seg=6);e.rotation_euler=(.1,.1,-.3)
    e=g()
    for i in range(12):a=i*PI/6;poly(roundpoly([(-.04,.1),(-.13,.7),(.13,.7),(.04,.1)],.1),.04,mat('pet','#f0343f',.5),rot=(0,a,0),bev=.02,par=e)
    sph(.16,(0,-.05,0),mat('ey','#ffcf33',.5),par=e);tube([(0,.05,0),(.1,.05,-.6),(0,.05,-1.1)],.025,mat('gst','#3f8f3a',.5),par=e);e.rotation_euler=(.3,.3,.2)
    e=g();tube([((.12+.075*t)*math.cos(t*1.15)*.75,0,(.12+.075*t)*math.sin(t*1.15)*.75) for t in range(11)],.075,mat('pur','#b01ae0',.35,coat=.5),par=e)
    e=g();box((1,1,1),(0,0,0),mat('dc','#ff5a1c',.3,coat=.6),.16,par=e,seg=8);w=mat('dw','#ffffff',.4)
    for x,z in((-.25,-.25),(.25,.25),(0,0)):cyl(.09,.02,(x,-.5,z),w,rot=(PI/2,0,0),par=e)
    for x,y in((-.25,-.25),(.25,.25),(-.25,.25),(.25,-.25)):cyl(.09,.02,(x,y,.5),w,par=e)
    for y,z in((-.2,-.2),(.2,.2)):cyl(.09,.02,(.5,y,z),w,rot=(0,PI/2,0),par=e)
    e.rotation_euler=(.5,.1,-.6)
    e=g();cyl(.75,.2,(0,0,0),o,rot=(PI/2,0,0),par=e,bev=.06,seg=80);cyl(.62,.21,(0,-.005,0),mat('fc','#ff7a1c',.4),rot=(PI/2,0,0),par=e,bev=.02,seg=80);tube([(.34,-.13,.0),(-.38,-.13,.0)],.035,mat('rdh','#d42a10',.3),par=e,bez=False);tube([(-.15,-.13,.24),(-.4,-.13,0),(-.12,-.13,-.24)],.035,mat('rdh'),par=e,bez=False);e.rotation_euler=(.1,0,.3)
    e=g();r=.16;box((.6,.5,1.9),(0,0,0),mat('tl','#4a5060',.45),.06,par=e)
    for z,cc in((.6,'#ff3b30'),(0,'#ffb800'),(-.6,'#2fd158')):cyl(.23,.14,(0,-.3,z),mat('tlb','#23262e',.4),rot=(PI/2,0,0),par=e,bev=.02);sph(.19,(0,-.32,z),mat('tl'+cc,cc,.25,emit=.6),(1,.5,1),par=e)
    cyl(.1,1.6,(0,0,-1.7),mat('tl'),par=e);cyl(.3,.18,(0,0,1.02),mat('tl'),r2=.1,par=e);e.scale=(.62,)*3;e.rotation_euler=(.05,.15,.35)
    e=g();torus(.62,.17,(0,0,0),mat('ring','#ff8a34',.3,coat=.7),rot=(1.1,.3,0),par=e)
    e=g();cyl(.3,1.0,(0,0,-.1),o,r2=.4,par=e,bev=.03);cyl(.43,.07,(0,0,.42),mat('lw','#ffffff',.3),par=e,bev=.02);tube([(.05,0,.4),(.12,0,1.0),(.3,0,1.12)],.035,mat('lw'),par=e);e.rotation_euler=(.25,.2,.1)
    q=random.Random(8);e=g()
    for i in range(46):
        a=q.random()*6.28;t=q.random();x=(1-t)*.42*math.cos(a);y=(1-t)*.4*math.sin(a);z=-.9+t*1.9
        if i%2:
            for k in range(6):sph(.07,(x+.07*math.cos(k),y-.05,z+.07*math.sin(k)),mat('pf','#ff9ab0',.6),(1,.6,1),par=e,seg=12)
            sph(.045,(x,y-.09,z),mat('ey','#ffcf33',.5),par=e,seg=12)
        else:
            o_=leaf('plain',.32,(x,y,z),(q.uniform(-1.6,1.4),q.uniform(-1,1),a),leafmat('gr1','#4d9a2c','#8fcf55'));o_.parent=e
    e=g();hg=mat('bag','#f05ad0',.35,coat=.5);box((1,.34,.8),(0,0,-.15),hg,.12,par=e,seg=8);tube([(-.3,0,.22),(-.26,0,.62),(.26,0,.62),(.3,0,.22)],.045,mat('bh','#2a62e8',.3),par=e);box((1.02,.36,.3),(0,-.01,.12),mat('bf','#c93ab0',.4),.1,par=e,seg=6);cyl(.1,.06,(0,-.2,-.02),mat('accent','#ffc93a',.2,.9),rot=(PI/2,0,0),par=e,bev=.02);e.rotation_euler=(.1,.1,-.45)
    e=g();cg=mat('cac','#3c9a4f',.6,bump=(30,.4));cyl(.2,1.1,(0,0,-.02),cg,par=e,bev=.02);sph(.2,(0,0,.53),cg,par=e)
    for s,h_ in((1,.05),(-1,-.15)):tube([(s*.1,0,h_),(s*.42,0,h_+.02),(s*.45,0,h_+.4)],.1,cg,par=e);sph(.1,(s*.45,0,h_+.4),cg,par=e)
    cyl(.24,.36,(0,0,-.68),mat('pt','#e8573a',.6),r2=.31,par=e,bev=.03);e.rotation_euler=(.15,.1,.2)
    N=len(it)
    for f in range(N):
        for i,e in enumerate(it):e.location.x=0 if i==f else 40;e.keyframe_insert('location',frame=f)
    render('bits',N,samples=48,alpha=True,blur=0,res=(700,700),expo=-.35,look_='std')
elif S=='tiles':
    # our own icon tiles: AI, Data, Cloud, Code
    T=[]
    def tile(c,c2):e=empty();T.append(e);box((1,.24,1),(0,.02,0),mat('t'+c2,c2,.35),.11,par=e,seg=8);box((.94,.1,.94),(0,-.09,0),mat('t'+c,c,.3,coat=.6),.045,par=e,seg=6);return e
    e=tile('#2f7bff','#1b4fc0');w=mat('w','#ffffff',.35);poly([((.34 if i%2==0 else .1)*math.sin(i*PI/4),(.34 if i%2==0 else .1)*math.cos(i*PI/4)) for i in range(8)],.05,w,(0,-.15,0),bev=.015,par=e)
    e=tile('#ffffff','#1a1a1c');k=mat('k','#1a1a1c',.35)
    for z in(.2,0,-.2):cyl(.27,.13,(0,-.17,z),k,rot=(.0,0,0),par=e,bev=.03)
    e=tile('#ffffff','#22b36b')
    for x,z,r,c in((-.17,-.05,.15,'#ff5a4a'),(.0,.07,.2,'#ffb800'),(.18,-.04,.16,'#2fae5f'),(.03,-.09,.13,'#2f7bff')):sph(r,(x,-.16,z),mat('c'+c,c,.35),(1,.45,1),par=e)
    e=tile('#8a2be2','#5a14b0')
    tube([(-.12,-.17,.2),(-.32,-.17,0),(-.12,-.17,-.2)],.042,mat('y','#ffd23b',.35),par=e,bez=False);tube([(.12,-.17,.2),(.32,-.17,0),(.12,-.17,-.2)],.042,mat('g','#39e0c8',.35),par=e,bez=False);tube([(.05,-.17,.24),(-.05,-.17,-.24)],.036,mat('p2','#ff5ab0',.35),par=e,bez=False)
    N=52;c=cam();camkeys(c,[(0,(0,-7,0,0,0,0,0,46)),(.87,(0,-7,0,0,0,0,0,46))],N)
    for i,(e,x) in enumerate(zip(T,(-1.92,-.68,.6,1.9))):objkeys(e,[(0,(x*.9,0,-.6,40,-20,-85+i*14,.7)),(.14,(x*.95,0,.45,16,-6,-50+i*22,.92)),(.32,(x,0,.12,8,[8,2,-6,-12][i],[26,12,-10,-24][i],.9)),(.87,(x*1.02,0,.02,4,[9,2,-6,-14][i],[34,20,-20,-34][i],.92))],N)
    studio(.9);world('#fff',.85);render('tiles',N,samples=32,alpha=True,step=2,res=(1920,700),expo=-.35,look_='std')
elif S=='crt':
    o=mat('or','#ff7a1c',.35,coat=.35);E=empty();box((1.9,1.0,1.5),(0,.1,.1),o,.16,par=E,seg=8);box((1.5,.5,1.2),(0,.7,.05),mat('od','#e0601a',.4),.14,par=E,seg=8);box((1.66,.12,1.26),(0,-.42,.13),mat('od'),.09,par=E,seg=6);box((1.5,.08,1.1),(0,-.47,.15),mat('dkk','#141311',.4),.12,par=E,seg=8);plane(1.32,.94,(0,-.515,.15),img('crt','crt.png',1.6,.15),par=E)
    for i in range(5):box((.05,.02,.02),(.4+i*.08,-.49,-.52),mat('dkk'),.004,par=E)
    uvbox(box((1.75,1.1,.42),(0,.1,-.94),img('dy','dooY.png',.0,.5),.05,par=E),.9);box((.5,.02,.05),(.45,-.46,-.85),mat('dkk'),.006,par=E);box((.6,.02,.24),(-.35,-.46,-.94),mat('lab','#ffffff',.5),.006,par=E)
    k=empty((0,-.98,-1.12),(.12,0,0),E);box((1.7,.6,.1),(0,0,0),mat('kbd','#fff1e2',.45),.03,par=k)
    for r in range(4):boxes([((.095,.1,.05),(-.76+.109*i,.2-.13*r,.07),0) for i in range(15)],o if r%2 else mat('kbk','#3a3431',.5),.01).parent=k
    N=28;c=cam();camkeys(c,[(0,(0,-7.6,.7,0,0,-.18,0,56)),(.47,(0,-7.6,.7,0,0,-.18,0,56))],N);objkeys(E,[(0,(0,0,-.25,0,0,26)),(.2,(0,0,.03,0,0,15)),(.47,(0,0,0,0,0,10))],N)
    studio(.95);world('#fff',.8);render('crt',N,samples=36,alpha=True,step=2,res=(1100,1000),expo=-.35,look_='std')
elif S=='cafe':
    # hero for the website: big iced coffee on a violet armchair
    m=mat('bgm','#bfe9e4',.95);plane(14,8,(0,2.4,2),m);plane(14,12,(0,-2,-.0),m,(-PI/2,0,0))
    v=mat('vi','#7a1fb0',.75,sheen=.8,bump=(160,.2));box((3.0,1.5,.75),(0,.2,.5),v,.3,seg=10);box((3.2,.6,1.9),(0,1.0,1.1),v,.28,seg=10,rot=(-.12,0,0))
    for s in(1,-1):box((.6,1.7,1.25),(s*1.5,.15,.75),v,.27,seg=10)
    cp=mat('cup','#ffffff',.04,trans=1);cyl(.5,1.9,(0,-.05,1.85),mat('cof','#8a4a22',.25,coat=1),r2=.68,bev=.05,seg=72);cyl(.72,.16,(0,-.05,2.86),mat('lidw','#ffffff',.25),bev=.05,seg=72);cyl(.55,.14,(0,-.05,2.96),mat('lidw'),bev=.05,seg=72)
    cyl(.545,1.02,(0,-.05,1.72),mat('slv','#ff7a1c',.6,bump=(200,.2)),r2=.645,bev=.01,seg=72);tube([(.1,-.05,2.9),(.22,-.05,3.75),(.55,-.05,3.95)],.05,mat('stw','#ff3ea5',.35))
    text('cafe',.42,.004,mat('lidw'),(0,-.655,1.75),(PI/2-.095,0,0))
    for s,x in((-1,-.38),(1,.38)):torus(.2,.035,(x*.62,-.66,2.35),mat('gl','#141414',.2,coat=1),(PI/2,0,0));cyl(.19,.02,(x*.62,-.665,2.35),mat('gls','#26262c',.1,coat=1),rot=(PI/2,0,0))
    tube([(-.06,-.67,2.38),(.06,-.67,2.38)],.02,mat('gl'),bez=False)
    cs=mat('crs','#e89a3a',.5,bump=(14,.5))
    for x,y,z,r in((-.95,-.35,1.05,.3),(1.0,-.45,1.02,-.4)):
        e=empty((x,y,z),(0,0,r))
        for k in range(7):a=(k-3)*.36;sph(.2-.028*abs(k-3),(.34*math.sin(a),-.34*math.cos(a)+.3,0),cs,(.62,1,.8),(0,0,a),par=e)
    light('AREA',(-4,-4,5.5),(42,-32,0),600,2.5,'#fff4e4');light('AREA',(4,-3,4),(50,45,0),260,2.5,'#ffd9f0');world('#e8fbff',.8);c=cam();N=1;c.location=(0,-8.2,2.3);c.rotation_quaternion=look((0,-8.2,2.3),(0,0,1.95));c.data.lens=48;render('cafe',N,samples=160,blur=0,expo=-.45,look_='std')
elif S=='phone':
    E=empty();f=mat('pf','#20201f',.25,.85);box((1.0,.115,2.09),(0,.0,0),f,.056,par=E,seg=8)
    o=poly(roundpoly([(-.5,-1.045),(.5,-1.045),(.5,1.045),(-.5,1.045)],.17,12),.09,f,bev=.012,par=E)
    bpy.data.objects.remove(E.children[0]);s=poly(roundpoly([(-.482,-1.027),(.482,-1.027),(.482,1.027),(-.482,1.027)],.155,12),.002,mat('blk','#050505',.2),(0,-.058,0),bev=0,par=E)
    P=roundpoly([(-.462,-1.005),(.462,-1.005),(.462,1.005),(-.462,1.005)],.135,12);me=bpy.data.meshes.new('scr');me.from_pydata([(x,0,z) for x,z in P],[],[tuple(range(len(P)))]);u=me.uv_layers.new()
    for l in me.loops:x,z=P[l.vertex_index];u.data[l.index].uv=((x+.462)/.924,(z+1.005)/2.01)
    obj('scr',me,img('ph','phone.png',.95,.2),(0,-.0605,0),par=E);poly(roundpoly([(-.13,.9),(.13,.9),(.13,.968),(-.13,.968)],.034,8),.002,mat('blk'),(0,-.062,0),bev=0,par=E)
    for z,h in((.5,.12),(.28,.2),(.04,.2)):box((.014,.03,h),(-.518,0,z),f,.005,par=E)
    box((.014,.03,.28),(.518,0,.25),f,.005,par=E)
    N=71;c=cam();camkeys(c,[(0,(0,-7,0,0,0,0,0,62)),(1.2,(0,-7,0,0,0,0,0,62))],N);objkeys(E,[(0,(.25,-3.2,-1.05,-62,2,10,1)),(.1,(.08,-1.6,-.3,-34,2,14,1)),(.25,(0,-.6,-.03,-14,-2,17,1)),(.55,(0,-.15,0,-5,-2,16,1)),(1.18,(0,0,0,-1,-1,13,1))],N)
    studio(.7);world('#fff',.75);render('phone',N,samples=28,alpha=True,step=2,expo=-.35,look_='std')
elif S=='bags':
    for i,x in enumerate((-1.8,-.6,.6,1.8)):
        V=[];F=[];n=24
        for sd in(0,1):
            for j in range(n+1):
                for k in range(n+1):
                    u,v=k/n,j/n;t=.2*math.sin(PI*u)**.6*math.sin(PI*min(1,(v*.9+.1)))**.55*(1 if v<.88 else 0)+(.012);cr=.012*math.sin(v*40+u*9)*(v>.8);V.append(((u-.5)*(1-.03*math.sin(PI*v)),(-t if sd==0 else t)+cr,v*1.36))
        s=(n+1)**2
        for j in range(n):
            for k in range(n):a=j*(n+1)+k;F.append((a,a+1,a+n+2,a+n+1));F.append((s+a+n+1,s+a+n+2,s+a+1,s+a))
        me=bpy.data.meshes.new('bag');me.from_pydata(V,[],F);uv=me.uv_layers.new()
        for l in me.loops:q=l.vertex_index%s;uv.data[l.index].uv=((q%(n+1))/n,(q//(n+1))/n)
        obj('bag',me,img('b%d'%i,'bag%d.png'%i,0,.45),(x,0,0),(0,0,.12),True)
    catch();studio(1.0);world('#fff',.8);c=cam();c.location=(0,-8,1.3);c.rotation_quaternion=look((0,-8,1.3),(0,0,.68));c.data.lens=52;render('bags',1,samples=90,alpha=True,blur=0,expo=-.4,look_='std')
elif S=='toys':
    Y=img('dy','dooY.png',0,.4);B=img('db','dooB.png',0,.4)
    k=mat('blk','#17181c',.35);h=empty((-1.9,0,0),(0,0,.15))
    cyl(.46,.14,(0,0,.07),k,par=h,bev=.03);uvbox(cyl(.33,1.15,(0,0,.7),Y,par=h,bev=.02),.8);uvbox(cyl(.42,.12,(0,0,.26),Y,par=h,bev=.03),.8);uvbox(cyl(.42,.12,(0,0,1.28),Y,par=h,bev=.03),.8);uvbox(sph(.34,(0,0,1.33),Y,(1,1,.95),par=h),1.2);cyl(.1,.14,(0,0,1.7),k,par=h,seg=6,smooth=False)
    for s in(1,-1):uvbox(cyl(.17,.22,(s*.4,0,.92),B,rot=(0,PI/2,0),par=h,bev=.02),1.5);cyl(.1,.1,(s*.53,0,.92),k,rot=(0,PI/2,0),par=h,seg=6,smooth=False)
    uvbox(cyl(.2,.2,(0,-.36,.86),B,rot=(PI/2,0,0),par=h,bev=.03),1.5)
    c_=empty((0,.1,0),(0,0,-.5));uvbox(box((.95,.9,.08),(0,0,.78),B,.03,par=c_),.8)
    for sx in(1,-1):
        for sy in(1,-1):uvbox(box((.13,.13,.8),(sx*.42,sy*.38,.4),B,.04,rot=(sy*.06,-sx*.06,0),par=c_),.8)
        uvbox(box((.12,.85,.07),(sx*.5,-.02,1.14),B,.03,par=c_),.8);uvbox(box((.1,.1,.36),(sx*.5,-.38,.96),B,.03,par=c_),.8)
    for i in range(5):uvbox(box((.13,.06,.8),(-.36+i*.18,.46,1.22),B,.025,rot=(-.14,0,0),par=c_),.8)
    uvbox(box((1.06,.1,.2),(0,.53,1.62),B,.05,rot=(-.14,0,0),par=c_),.8)
    s=empty((1.95,0,0),(0,0,-.2));uvbox(box((.13,.1,2.6),(0,.06,1.2),Y,.02,par=s),.7);oc=[(.78*math.cos(PI/8+i*PI/4),.78*math.sin(PI/8+i*PI/4)) for i in range(8)];poly(oc,.06,mat('sgr','#d01030',.4),(0,0,2.3),par=s,bev=.015);plane(1.44,1.44,(0,-.052,2.3),img('sg','sign.png',0,.4),par=s)
    # clip the square sign art to the octagon
    me=bpy.data.meshes.new('oct');me.from_pydata([(x*.985,0,z*.985) for x,z in oc],[],[tuple(range(8))]);u=me.uv_layers.new()
    for l in me.loops:x,z=oc[l.vertex_index];u.data[l.index].uv=(x/1.56+.5,z/1.56+.5)
    bpy.data.objects.remove(s.children[-1]);obj('oct',me,img('sg','sign.png',0,.4),(0,-.052,2.3),par=s);plane(1.25,.46,(0,-.05,1.2),img('s2','sign2.png',0,.4),(0,.08,0),par=s)
    catch();N=21;c=cam();camkeys(c,[(0,(.2,-7.2,2.1,.1,0,1.75,0,46)),(.35,(-.05,-7.0,1.8,0,0,1.3,-2,44))],N);studio(1.25);sun((-.4,.5,-1),2,'#fff',.05);world('#fff',.7);render('toys',N,samples=36,alpha=True,step=1,expo=-1.05,look_='std')
