// "The little dot": one glowing dot carries the whole film. Everything is a function of time: frame(t).
// Units: 1 = 1 px at z=0 with camera distance 1. Colours are linear light; the last pass makes them screen colours.
import * as THREE from 'three';
import {RoundedBoxGeometry} from './vendor/RoundedBoxGeometry.js';
const W=1920,H=1080,FOV=35,BD=H/2/Math.tan(FOV*Math.PI/360),V3=THREE.Vector3;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,k)=>a+(b-a)*k,pr=(t,a,b)=>cl((t-a)/(b-a));
const eo=k=>1-(1-k)**3,ei=k=>k**3,io=k=>k<.5?4*k**3:1-(-2*k+2)**3/2,lin=k=>k,eo5=k=>1-(1-k)**5,back=k=>1+2.2*(k-1)**3+1.2*(k-1)**2;
const spring=(x,f=3.2,d=6)=>x<0?0:Math.exp(-d*x)*Math.sin(2*Math.PI*f*x);
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
// ---------- renderer and buffers
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
R.setSize(W,H,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.toneMapping=THREE.NoToneMapping;R.autoClear=false;document.body.append(R.domElement);
const rt=(w,h,o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false,...o});
const RS=rt(W,H,{samples:4,depthBuffer:true}),RA=rt(W,H,{type:THREE.FloatType}),MIP=[];for(let i=1;i<=7;i++)MIP.push(rt(W>>i,H>>i));
const UP=MIP.map((m,i)=>rt(W>>(i+1),H>>(i+1)));
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(FOV,W/H,5,12000);
const fsq=(frag,u,blend)=>{const s=new THREE.Scene(),m=new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,transparent:!!blend,blending:blend||THREE.NoBlending,
  vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 v;'+frag});const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);q.frustumCulled=false;s.add(q);return{s,u,m}};
const oc=new THREE.OrthographicCamera(),draw=(p,to)=>{R.setRenderTarget(to);R.render(p.s,oc)};
const pAcc=fsq('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(a,v).rgb,vec3(40.))*k,1.);}',{a:{value:RS.texture},k:{value:1}},THREE.CustomBlending);
pAcc.m.blendSrc=pAcc.m.blendDst=THREE.OneFactor;pAcc.m.blendEquation=THREE.AddEquation;
const pDn=fsq('uniform sampler2D a;uniform vec2 p;uniform float th;void main(){vec3 c=texture2D(a,v).rgb*4.;c+=texture2D(a,v+p*vec2(1,1)).rgb+texture2D(a,v+p*vec2(-1,1)).rgb+texture2D(a,v+p*vec2(1,-1)).rgb+texture2D(a,v+p*vec2(-1,-1)).rgb;c/=8.;float m=max(c.r,max(c.g,c.b));c*=mix(1.,.28+.72*smoothstep(.85,1.7,m),th);gl_FragColor=vec4(c,1.);}',{a:{value:null},p:{value:new THREE.Vector2},th:{value:0}});
const pUp=fsq(`uniform sampler2D a,b;uniform vec2 p;uniform float w;void main(){vec3 c=vec3(0.);c+=texture2D(a,v+p*vec2(-2,0)).rgb+texture2D(a,v+p*vec2(2,0)).rgb+texture2D(a,v+p*vec2(0,2)).rgb+texture2D(a,v+p*vec2(0,-2)).rgb;
 c+=2.*(texture2D(a,v+p).rgb+texture2D(a,v-p).rgb+texture2D(a,v+p*vec2(1,-1)).rgb+texture2D(a,v+p*vec2(-1,1)).rgb);gl_FragColor=vec4(texture2D(b,v).rgb+c/12.*w,1.);}`,{a:{value:null},b:{value:null},p:{value:new THREE.Vector2},w:{value:1}});
const pOut=fsq(`uniform sampler2D a,b;uniform float bl,rad,seed;uniform vec2 ctr;
 vec3 blue(vec3 c){float w=min(c.r,min(c.g,c.b));vec3 d=c-w;return w*vec3(.93,.97,1.06)+vec3(d.b+.02*d.r,.085*d.r+.30*d.g,d.r*1.05+.1*d.g);}
 float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
 void main(){vec3 c=texture2D(a,v).rgb+texture2D(b,v).rgb*.055;vec2 q=(v-ctr)*vec2(1.7778,1.);float in_=1.-smoothstep(rad-.10,rad,length(q));c=mix(c,blue(c),mix(in_,1.-in_,bl));
 c*=1.-.18*smoothstep(.55,1.15,length((v-.5)*vec2(1.5,1.2)));c=mix(c,.62+.38*(1.-exp(-(c-.62)/.38)),step(.62,c));
 c=mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));gl_FragColor=vec4(c+(h(gl_FragCoord.xy)-.5)/170.,1.);}`,
 {a:{value:RA.texture},b:{value:UP[0].texture},bl:{value:0},rad:{value:-1},ctr:{value:new THREE.Vector2(.5,.5)},seed:{value:0}});
// ---------- helpers for meshes
const ADD=THREE.AdditiveBlending,mat=(frag,u,o={})=>new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,depthTest:false,side:THREE.DoubleSide,
  vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;'+frag,...o});
const PL=new THREE.PlaneGeometry(1,1),mesh=(m,order,par=S,g=PL)=>{const q=new THREE.Mesh(g,m);q.renderOrder=order;q.frustumCulled=false;par.add(q);return q},grp=(par=S)=>{const g=new THREE.Group();par.add(g);return g};
const WHITE=[.84,.83,.85];
// letters: every glyph is its own plane; heat = freshly touched by the dot
function Text(str,size,{par=S,order=50,res=1.6,weight=600,align=0,ls=-.022,fam='Inter Tight',color=WHITE,depth=0}={}){
  const g=grp(par),c=document.createElement('canvas'),x=c.getContext('2d'),ft=`${weight} ${size*res}px "${fam}"`;x.font=ft;x.letterSpacing=ls*size*res+'px';
  const L=[],pad=size*.34*res;let total=x.measureText(str).width/res-ls*size,cx=0,maxW=4096;const rows=[[]];
  for(let i=0;i<str.length;i++){const w=x.measureText(str[i]).width,x0=(x.measureText(str.slice(0,i+1)).width-w)/res;if(str[i]===' '){L.push({ch:' ',x:x0+w/res/2,w:w/res});continue}
    const cw=Math.ceil(w+pad*2);if(cx+cw>maxW){rows.push([]);cx=0}const l={ch:str[i],x:x0+w/res/2,w:w/res,cx,row:rows.length-1,cw};rows.at(-1).push(l);cx+=cw;L.push(l)}
  const ch=Math.ceil(size*1.7*res);c.width=maxW;c.height=ch*rows.length;x.font=ft;x.fillStyle='#fff';x.textBaseline='alphabetic';
  for(const l of L)if(l.cw)x.fillText(l.ch,l.cx+pad,l.row*ch+size*1.2*res);
  const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.NoColorSpace;tx.generateMipmaps=true;tx.minFilter=THREE.LinearMipmapLinearFilter;tx.anisotropy=8;
  const off=align===0?-total/2:align<0?0:-total;
  for(const l of L){l.x+=off;if(!l.cw)continue;const geo=new THREE.PlaneGeometry(l.cw/res,ch/res),u=geo.attributes.uv;for(let k=0;k<4;k++){u.setX(k,(l.cx+u.getX(k)*l.cw)/c.width);u.setY(k,1-(l.row*ch+(1-u.getY(k))*ch)/c.height)}
    l.u={m:{value:tx},heat:{value:0},op:{value:1},bl:{value:0},col:{value:new V3(...color)},dim:{value:1}};
    const mk=()=>mat(`uniform sampler2D m;uniform float heat,op,bl,dim;uniform vec3 col;void main(){float a=bl>.05?textureLod(m,v,bl).r:texture2D(m,v).r;vec3 c=mix(col*dim,mix(vec3(1.5,.42,.03),vec3(1.7,.80,.13),smoothstep(.3,1.,heat)),smoothstep(0.,.8,heat));gl_FragColor=vec4(c,a*op);}`,l.u);
    l.o=grp(g);if(depth)for(let d=depth;d>0;d--){const m=mk();m.fragmentShader=m.fragmentShader.replace('col*dim','col*dim*.32');const q=mesh(m,order,l.o,geo);q.position.set(0,size*(1.2-.85),-d*size*.012)}
    const q=mesh(mk(),order+1,l.o,geo);q.position.y=size*(1.2-.85);l.y0=-size*.36;l.o.position.set(l.x,l.y0,0)}
  // y=0 is the middle of the capitals; baseline sits at -size*.364
  return{g,L,size,w:total,left:off,right:off+total,set(f){L.forEach((l,i)=>{if(!l.o)return;const s={x:0,y:0,z:0,r:0,ry:0,s:1,heat:0,op:1,bl:0,dim:1,...f(l,i)};l.o.visible=s.op>.004;l.o.position.set(l.x+s.x,l.y0+s.y,s.z);l.o.rotation.set(0,s.ry,s.r);l.o.scale.setScalar(s.s);l.u.heat.value=s.heat;l.u.op.value=s.op;l.u.bl.value=s.bl;l.u.dim.value=s.dim})}};
}
const words=(tx,str)=>{let i=0;return str.split(' ').map(w=>{const a=i,b=i+w.length-1;i=b+2;const A=tx.L[a],B=tx.L[b];return{a,b,x:(A.x-A.w/2+B.x+B.w/2)/2}})};
// glass box: dark fill, thin rim, light on the rim near the dot
function Glass(w,h,r,order,par){const M=170,u={sz:{value:new THREE.Vector2(w,h)},r:{value:r},L:{value:new V3(0,0,0)},lt:{value:0},rim:{value:.35},fill:{value:.62},op:{value:1},flash:{value:0},lift:{value:.012},warm:{value:0}};
  const q=mesh(mat(`uniform vec2 sz;uniform float r,lt,rim,fill,op,flash,lift,warm;uniform vec3 L;
  float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return min(max(q.x,q.y),0.)+length(max(q,0.))-r;}
  void main(){vec2 p=(v-.5)*(sz+${2*M}.);float d=sd(p,sz*.5,min(r,min(sz.x,sz.y)*.5)),aa=fwidth(d)+.6;float in_=1.-smoothstep(-aa,aa,d);
   float line=exp(-pow(d/2.2,2.)),halo=exp(-max(abs(d),0.)/26.)*smoothstep(${M}.,40.,abs(d)),near=exp(-pow(length((p-L.xy)*vec2(1.,.55))/(sz.y*.5+150.),2.))*lt;
   float top=smoothstep(-.1,.5,p.y/sz.y);vec3 g=vec3(.017,.0145,.013)*(1.+top*1.6)+lift*(1.+top*.8)+vec3(.55,.2,.02)*warm*smoothstep(.5,-.6,p.y/sz.y+ -.35*p.x/sz.x+.1);
   vec3 e=mix(vec3(.85,.46,.2),vec3(1.7,.62,.12),warm)*rim*(line+.13*halo)+vec3(2.6,1.25,.55)*near*(line*1.6+.34*halo);
   vec3 c=g*in_*fill+e;float a=in_*fill;c=mix(c,vec3(1.5,1.4,1.35),flash*in_)+vec3(.9,.5,.25)*flash*halo*.5;a=mix(a,in_,flash);gl_FragColor=vec4(c*op,a*op);}`,u,{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor}),order,par);
  q.scale.set(w+2*M,h+2*M,1);return{q,u,w,h,r,size(w2,h2){u.sz.value.set(w2,h2);q.scale.set(w2+2*M,h2+2*M,1);this.w=w2;this.h=h2}}}
// lines with a real width on screen
function Fat(n,width,col,order,par=S,o={}){const g=new THREE.BufferGeometry(),P=new Float32Array(n*6),N=new Float32Array(n*6),K=new Float32Array(n*4),ix=[];for(let i=0;i<n;i++){K.set([i/(n-1),1,i/(n-1),-1],i*4);if(i<n-1)ix.push(2*i,2*i+1,2*i+2,2*i+1,2*i+3,2*i+2)}
  g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('nx',new THREE.BufferAttribute(N,3));g.setAttribute('k',new THREE.BufferAttribute(K,2));g.setIndex(ix);
  const u={w:{value:width},c:{value:new V3(...col)},op:{value:1},tp:{value:o.taper?1:0},a:{value:0},b:{value:1},hot:{value:-1},pw:{value:o.world?1:0}};
  const m=mat(`uniform vec3 c;uniform float op,tp,a,b,hot;varying vec2 q;void main(){float e=1.-smoothstep(.35,1.,abs(q.y));if(q.x<a||q.x>b)discard;float h=exp(-pow((q.x-hot)/.07,2.))*step(0.,hot);gl_FragColor=vec4(c*(1.+h*5.)*e*op*mix(1.,pow(q.x,1.5),tp),1.);}`,u,{blending:ADD,
   vertexShader:`attribute vec3 nx;attribute vec2 k;uniform float w,tp,pw;varying vec2 q;void main(){vec4 A=projectionMatrix*modelViewMatrix*vec4(position,1.),B=projectionMatrix*modelViewMatrix*vec4(nx,1.);vec2 d=(B.xy/B.w-A.xy/A.w)*vec2(${W}.,${H}.);d=length(d)>1e-4?normalize(d):vec2(1.,0.);
   float ww=w*mix(1.,k.x,tp)*mix(1.,${BD.toFixed(1)}/A.w,pw);A.xy+=vec2(-d.y,d.x)*k.y*max(ww,1.3)/vec2(${W}.,${H}.)*A.w;q=k;gl_Position=A;}`});
  const q=mesh(m,order,par,g);return{q,u,set(f){let a=f(0);for(let i=0;i<n;i++){const b=i<n-1?f((i+1)/(n-1)):null,z=b||[a[0]*2-P[(i-1)*6],a[1]*2-P[(i-1)*6+1],a[2]*2-P[(i-1)*6+2]];for(const s of[0,3]){P.set(a,i*6+s);N.set(z,i*6+s)}a=b}g.attributes.position.needsUpdate=g.attributes.nx.needsUpdate=true}}}
// ---------- the world behind: folds of cloth lit from inside
const bgU={t:{value:0},en:{value:0},op:{value:0},sh:{value:new THREE.Vector2},zo:{value:1},sty:{value:0}};
const bg=mesh(mat(`uniform float t,en,op,zo,sty;uniform vec2 sh;
 float n1(float x){return sin(x)+.5*sin(x*2.17+1.3)+.25*sin(x*4.1+.7);}
 void main(){vec2 p=(v-.5)*vec2(1.7778,1.)*zo+sh;vec3 c=vec3(0.);
  for(int i=0;i<9;i++){float f=float(i);
   float ex=1.50-f*.455+p.y*.60+.088*n1(p.y*2.9+f*2.3+t*.16)+.05*sin(t*.14+f*1.7);
   float d=ex-p.x;float aa=fwidth(d)*1.1+.0012+sty;float cov=smoothstep(-aa,aa,d);
   float yc=.42*sin(f*2.399+t*.13+1.7),yc2=.62*sin(f*4.1+2.-t*.10);
   float g=exp(-pow((p.y-yc)/.25,2.))*exp(-pow((d-.10)/(d<.10?.10:.17),2.));
   float g2=exp(-pow((p.y-yc2)/.34,2.))*exp(-pow((d-.04)/.11,2.));
   float a=.5+.5*sin(f*1.9+.6),k=g*(.25+.75*a)*(1.+en*.8)+g2*(.13+.15*sin(f*3.1));k=max(k-.035,0.)*op*1.16;
   vec3 col=vec3(1.,.150,.005)*k*.56+vec3(.55,.42,.0)*pow(k,2.8)*.85;col.g=.60*(1.-exp(-col.g/.60));col+=vec3(.0035,.0012,.0004);c=mix(c,col,cov);}
  gl_FragColor=vec4(c,1.);}`,bgU,{blending:ADD,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy*2.,.999,1.);}'}),0);
// dust, big soft and small sharp
{const n=260,P=new Float32Array(n*3),Z=new Float32Array(n);for(let i=0;i<n;i++){P.set([(rnd(i)-.5)*4200,(rnd(i+500)-.5)*2600,-900+rnd(i+900)*2100],i*3);Z[i]=rnd(i+70)<.13?14+rnd(i)*14:2.4+rnd(i+20)*3.4}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('z',new THREE.BufferAttribute(Z,1));
 var dustU={t:{value:0},o:{value:new V3},op:{value:1}};const q=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:dustU,transparent:true,depthWrite:false,depthTest:false,blending:ADD,
 vertexShader:`attribute float z;uniform float t;uniform vec3 o;varying float b;void main(){vec3 p=position;p.x+=t*(8.+z);p.y+=t*(14.+fract(z*7.)*20.);p.xy=mod(p.xy-o.xy+vec2(2100.,1300.),vec2(4200.,2600.))-vec2(2100.,1300.)+o.xy;p.z+=o.z;b=z;vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=min(z*${BD.toFixed(1)}/-m.z,90.);}`,
 fragmentShader:`uniform float op;varying float b;void main(){float d=length(gl_PointCoord-.5)*2.;float a=1.-smoothstep(b>12.?.75:.2,1.,d);gl_FragColor=vec4(vec3(1.,.5,.22)*a*(b>12.?.030:.26)*op,1.);}`}));q.frustumCulled=false;q.renderOrder=5;S.add(q)}
// dot field that the dot lights up and the shock rings push away
{const nx=74,ny=44,st=84,P=new Float32Array(nx*ny*3);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)P.set([(i-(nx-1)/2)*st,(j-(ny-1)/2)*st,-20],(j*nx+i)*3);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));
 var gridU={D:{value:new V3},op:{value:0},r1:{value:new THREE.Vector4(0,0,0,0)},r2:{value:new THREE.Vector4(0,0,0,0)},o:{value:new V3}};const q=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:gridU,transparent:true,depthWrite:false,depthTest:false,blending:ADD,
 vertexShader:`uniform vec3 D,o;uniform vec4 r1,r2;varying float b;vec2 push(vec2 p,vec4 r,inout float l){vec2 d=p-r.xy;float L=length(d),e=exp(-pow((L-r.z)/70.,2.))*r.w;l+=e;return d/max(L,1.)*e*46.;}
 void main(){vec3 p=position+o;float l=0.;vec2 d=p.xy-D.xy;float L=length(d),n=exp(-pow(L/200.,2.));vec2 f=push(p.xy,r1,l)+push(p.xy,r2,l);p.xy+=f+d/max(L,1.)*n*26.;b=.30+n*1.0+l*1.0;vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=min((4.2+n*5.+l*4.6)*${BD.toFixed(1)}/-m.z,60.);}`,
 fragmentShader:`uniform float op;varying float b;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(mix(vec3(.55,.5,.5),vec3(1.35,.62,.3),smoothstep(.05,.5,b))*b*(1.-smoothstep(.45,1.,d))*op,1.);}`}));q.frustumCulled=false;q.renderOrder=4;S.add(q)}
// ---------- the dot
const dU={k:{value:1},w:{value:1}},dot=mesh(mat(`uniform float k,w;void main(){float d=length(v-.5)*1400.;float c=1.-smoothstep(9.,13.,d);vec3 g=vec3(2.6,1.05,.16)*exp(-d/15.)*1.5+vec3(1.3,.33,.028)*exp(-d/38.)*.62+vec3(.7,.14,.008)*exp(-d/100.)*.17*w;gl_FragColor=vec4((vec3(7.,5.4,3.2)*c+g*smoothstep(700.,400.,d))*k,1.);}`,dU,{blending:ADD}),80);
const irU={R:{value:.2},op:{value:0}},iris=mesh(mat(`uniform float R,op;void main(){vec2 p=(v-.5)*vec2(1.7778,1.);float d=length(p),e=d-R;float o=smoothstep(-.05*(.3+R),.02,e);vec3 g=mix(vec3(1.0,.215,.018),vec3(1.3,.72,.03),exp(-max(e,0.)/(.10+R*.35)))*mix(.5,1.,exp(-max(e,0.)/.45));vec3 c=mix(vec3(.035,.009,.001)*exp(-d*d/(R*R+.001)*.6),g,o);gl_FragColor=vec4(c,op*(1.-smoothstep(.9+R*3.,1.3+R*4.,d*1.6*step(R,.12))));}`,irU,{vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy*2.,0.,1.);}'}),95);
const TR=34,trail=Fat(TR,30,[1.5,.62,.27],78,S,{taper:true,world:true});
const lamp=new THREE.PointLight(0xffa040,0,0,1.2);S.add(lamp);
// rings and sparks, one per hit
const RN=5,rings=[...Array(RN)].map(()=>{const u={r:{value:10},w:{value:10},op:{value:0},fl:{value:0}};return{u,q:mesh(mat('uniform float r,w,op,fl;void main(){float d=length(v-.5)*2.*(r+w*4.);float e=d-r;float a=exp(-pow(e/(w*(e>0.?1.:1.25)),2.));gl_FragColor=vec4((vec3(.62,.145,.008)*a+vec3(.22,.10,.012)*pow(a,5.)+vec3(1.5,.75,.03)*fl*(1.-smoothstep(r-w,r+w,d))*mix(.45,1.,smoothstep(0.,r,d)))*op,1.);}',u,{blending:ADD}),76)}});
const SN=44,spG=new THREE.BufferGeometry(),spP=new Float32Array(RN*SN*3),spA=new Float32Array(RN*SN);spG.setAttribute('position',new THREE.BufferAttribute(spP,3));spG.setAttribute('a',new THREE.BufferAttribute(spA,1));
const sp=new THREE.Points(spG,new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,blending:ADD,vertexShader:`attribute float a;varying float b;void main(){b=a;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=(3.+3.*fract(a*91.))*${BD.toFixed(1)}/-m.z;}`,fragmentShader:'varying float b;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(2.6,1.5,.6)*b*(1.-smoothstep(.3,1.,d)),1.);}'}));sp.frustumCulled=false;sp.renderOrder=79;S.add(sp);
// ==================== TIMES (seconds). Voice lines sit on these: see sound.py ====================
export const TM={
 tap:[.40,.66,.98,1.76,2.02],stop1:2.74,sweep:[3.42,3.78],w2:[3.92,4.50],stop2:4.66,zoom:[5.42,6.02],
 say3:6.14,i1:6.88,i2:7.24,stop3:7.86,squeeze:[8.52,8.80],drop:9.40,
 pills:[9.92,10.74,11.56,12.38,13.20],dive:[13.98,14.42],
 g1:14.42,run:[15.24,16.80],g2:15.62,g3:[16.86,17.36],wide:17.6,leave:[19.10,19.62],
 b1:[19.82,21.02],send1:22.10,up:[22.14,22.66],card:22.62,live:23.80,
 box2:25.70,b2:[26.14,27.22],send2:27.84,b3:[28.84,29.90],send3:30.62,orbit:[30.7,32.05],fold:[32.05,32.38],
 b4:[32.72,33.34],hop4:34.42,fall:[34.42,34.86],boom:34.98,pill:35.35,tag:[36.98,37.44],tag2:38.2,jump:[38.58,39.18],END:40.6};
const T=TM;
let ready,A,B,C,C2,PT=[],PG=[],bar,E={},F={},G={},J_,K={},IM=[],SEG=[],CAM=[];
const gA=grp(),gB=grp(),gC=grp(),gD=grp(),gE=grp(),gF=grp(),gG=grp(),gJ=grp(),gK=grp(),TL=grp();
const OE=[0,-2600,0],OF=[3000,-2600,0],OG=[3000,-700,0];
gE.position.set(...OE);gF.position.set(...OF);gG.position.set(...OG);gJ.position.set(...OG);gK.position.set(...OG);
const add=(o,p)=>[o[0]+p[0],o[1]+p[1],(o[2]||0)+(p[2]||0)];
async function build(){
 await Promise.all(['600 100px "Inter Tight"','700 100px "Inter Tight"','500 100px "Inter Tight"','500 40px "JetBrains Mono"'].map(f=>document.fonts.load(f,'Lejıi')));
 const hit=(t,p,s=1,o={})=>IM.push({t,p,s,...o});
 const seg=(a,b,p,q,h=0,e=io,o={})=>SEG.push({a,b,p,q,h,e,...o});
 // --- 1. This little dot is you
 A=Text('This little dot is you',196,{par:gA});const wa=words(A,'This little dot is you'),topA=104,base=-A.size*.364+13;
 const st1=[A.right+30,base,0];let last=[-640,300,0];const tp=wa.map(w=>[w.x,topA,0]);
 seg(-1,.05,last,last);seg(.05,T.tap[0],last,tp[0],0,ei);
 tp.forEach((p,i)=>{hit(T.tap[i],p,.32,{ring:.32,word:i});if(i<4){const d=T.tap[i+1]-T.tap[i];seg(T.tap[i],T.tap[i+1],p,tp[i+1],70+d*170,lin,{hop:1})}});
 const hi1=[st1[0]-10,410,0];seg(T.tap[4],2.36,tp[4],hi1,0,eo);seg(2.36,2.56,hi1,hi1);seg(2.56,T.stop1,hi1,st1,0,ei);hit(T.stop1,st1,1);seg(T.stop1,T.sweep[0],st1,st1);
 const outL=[-1150,20,0];seg(T.sweep[0],T.sweep[1],st1,outL,40,k=>k*k*(3-2*k));
 // --- 2. You feel small
 B=Text('You feel small',236,{par:gB,res:3.2,depth:10});const st2=[B.right+40,-B.size*.364+15,0],inB=[B.left-60,-30,0];
 seg(T.sweep[1],T.w2[0],outL,inB,-60,io);seg(T.w2[0],T.w2[1],inB,[B.right+10,-10,0],0,k=>k);seg(T.w2[1],T.stop2,[B.right+10,-10,0],st2,20,eo);hit(T.stop2,st2,.42,{ring:.45});seg(T.stop2,T.zoom[1],st2,st2);
 // --- 3. But that's how it begins
 const s3='But that’s how ıt begıns';C=Text(s3,166,{par:gC});C2=Text('But that’s how it begins',166,{par:gC});
 const i1=C.L[15],i2=C.L[21],iy=-C.size*.364+C.size*.735+8,q1=[i1.x,iy,0],q2=[i2.x,iy,0],st3=[C.right+30,-C.size*.364+13,0];
 seg(T.zoom[1],T.i1-.62,[-520,900,0],[-520,900,0]);seg(T.i1-.62,T.i1,[-520,900,0],q1,-60,k=>k**1.6);hit(T.i1,q1,.35,{ring:.4});seg(T.i1,T.i2,q1,q2,150,lin,{hop:1});hit(T.i2,q2,.35,{ring:.4});
 const up3=[st3[0]-40,250,0];seg(T.i2,T.stop3-.2,q2,up3,40,eo);seg(T.stop3-.2,T.stop3,up3,st3,0,ei);hit(T.stop3,st3,1);seg(T.stop3,T.squeeze[0],st3,st3);
 const outC=[250,760,0];seg(T.squeeze[0],T.squeeze[0]+.3,st3,[700,760,0],0,k=>k**1.4);seg(T.squeeze[0]+.3,T.drop-.34,[700,760,0],outC,0,io);seg(T.drop-.34,T.drop,outC,[0,60,0],0,k=>k**2);hit(T.drop,[0,20,0],.95);
 // --- 4. pills
 bar=Glass(400,130,65,40,gC);const PN=['SQL','Data','Cloud','Code','AI'],PH=196;let x=0;const pw=[];PN.forEach(n=>{const tx=Text(n,94,{order:46,par:gD,weight:500});pw.push(Math.max(300,tx.w+190));PT.push(tx)});
 const tot=pw.reduce((a,b)=>a+b+44,-44);x=-tot/2;pw.forEach((w,i)=>{const g=grp(gD);PG.push({g,x:x+w/2,w,gl:Glass(w,PH,98,42,g),tx:PT[i]});g.add(PT[i].g);x+=w+44});
 const top=i=>[PG[i].x,PH/2+14,0];seg(T.drop,T.pills[0],[0,60,0],top(0),300,lin,{hop:1});
 PG.forEach((p,i)=>hit(T.pills[i],top(i),i===1?.75:i===4?.9:.35,{ring:i===1?.8:i===4?.7:.4,pill:i}));
 seg(T.pills[0],T.pills[1],top(0),top(1),330,lin,{hop:1});seg(T.pills[1],T.pills[2],top(1),top(2),230,lin,{hop:1});
 const cp=PG[2],per=2*(cp.w-PH)+Math.PI*PH,rim=k=>{let s=k*per,L=cp.w-PH,r=PH/2+12;if(s<L/2)return[cp.x+s,r,0];s-=L/2;if(s<Math.PI*PH/2){const a=Math.PI/2-s/(PH/2);return[cp.x+L/2+Math.cos(a)*r,Math.sin(a)*r,0]}s-=Math.PI*PH/2;if(s<L)return[cp.x+L/2-s,-r,0];s-=L;if(s<Math.PI*PH/2){const a=-Math.PI/2-s/(PH/2);return[cp.x-L/2+Math.cos(a)*r,Math.sin(a)*r,0]}s-=Math.PI*PH/2;return[cp.x-L/2+Math.min(s,L/2),r,0]};
 SEG.push({a:T.pills[2],b:T.pills[2]+.46,fn:k=>rim(io(k))});seg(T.pills[2]+.46,T.pills[3],top(2),top(3),110,lin,{hop:1});
 SEG.push({a:T.pills[3],b:T.pills[3]+.42,fn:k=>{const p=top(3),a=k*Math.PI*2;return[p[0]+Math.sin(a)*150,p[1]-110+Math.cos(a)*110,-Math.sin(k*Math.PI)*260]}});seg(T.pills[3]+.42,T.pills[4],top(3),top(4),170,lin,{hop:1});
 seg(T.pills[4],T.dive[0],top(4),top(4));
 // --- 5. the curve, going up
 const CU=[[-470,-292],[-60,-292],[-150,292],[260,292]],bz=(k,i)=>{const m=1-k;return m**3*CU[0][i]+3*m*m*k*CU[1][i]+3*m*k*k*CU[2][i]+k**3*CU[3][i]};E.bz=k=>[bz(k,0),bz(k,1),0];
 E.t1=Text('Start small',98,{par:gE,align:1});E.t1.g.position.set(-500,-292+16,0);E.t2=Text('Learn fast',118,{par:gE,align:1});E.t2.g.position.set(-178,60,0);E.ec=[1,2,3].map(i=>{const x=Text('Learn fast',118,{par:gE,align:1,order:40-i*2,color:[.80,.20,.015]});x.g.position.set(-178,60,0);return x});E.t3=Text('Go far',98,{par:gE,align:-1});E.t3.g.position.set(292,292+16,0);
 E.ln=Fat(70,5,[1.5,.62,.2],30,gE,{world:true});E.ln.set(k=>E.bz(k));E.a=Fat(70,3,[.95,.36,.08],29,gE,{world:true});E.a.set(k=>add(E.bz(k),[0,0,-34]));E.b=Fat(70,3,[.95,.36,.08],29,gE,{world:true});E.b.set(k=>add(E.bz(k),[0,0,34]));
 E.rg=[];for(let i=0;i<46;i++){const p=E.bz(i/45),f=Fat(2,2,[.6,.24,.06],28,gE,{world:true});f.set(k=>add(p,[0,0,mix(-34,34,k)]));E.rg.push(f)}
 E.pt=[];for(let i=0;i<=24;i++){const k=i/24,e=k*k*(3-2*k),q=mesh(mat('uniform float h;void main(){float d=length(v-.5)*2.;gl_FragColor=vec4(mix(vec3(.9,.62,.42),vec3(4.,2.2,.4),h),(1.-smoothstep(.6,.95,d)));}',{h:{value:0}}),33,gE);q.position.set(...E.bz(e));q.scale.setScalar(11);E.pt.push({q,k:e})}
 const hA=Fat(2,2.6,[.55,.52,.52],27,gE),hB=Fat(2,2.6,[.55,.52,.52],27,gE);hA.set(k=>[mix(-470,40,k),-292,0]);hB.set(k=>[mix(-250,260,k),292,0]);E.hd=[hA,hB];
 E.dia=[0,1].map(i=>{const q=mesh(mat('void main(){gl_FragColor=vec4(1.6,.95,.45,1.);}',{}),34,gE);q.rotation.z=Math.PI/4;q.scale.setScalar(19);q.position.set(...E.bz(i));return q});
 E.tk=[0,1,2,3,4].map(i=>{const tx=Text('class '+(i+1),25,{par:gE,fam:'JetBrains Mono',weight:500,ls:0,res:3,color:[.2,.19,.19]});tx.g.position.set(mix(-470,260,i/4),-392,0);return tx});
 E.gu={D:{value:new V3},op:{value:1},w:{value:1}};E.gr=mesh(mat(`uniform vec3 D;uniform float op,w;varying vec3 P;float ln(vec2 p,float s,float w){vec2 g=abs(fract(p/s-.5)-.5)*s,f=fwidth(p);vec2 a=(1.-smoothstep(vec2(w),vec2(w)+f*1.2,g))*min(vec2(1.),w*2./f+.35);return max(a.x,a.y);}
  void main(){float n=exp(-pow(length((P.xy-D.xy)*vec2(1.,.8))/330.,2.));float far=exp(-pow(length(P.xy)/1900.,2.));vec3 c=mix(vec3(.040,.037,.042),vec3(.40,.115,.03),min(n*1.05,1.));gl_FragColor=vec4((c*ln(P.xy,88.,.9)+vec3(.05,.047,.05)*ln(P.xy,440.,1.4)+vec3(.055,.012,.001)*n)*far*op*(.22+.78*exp(-pow(length((P.xy-D.xy)*vec2(.8,1.))/760.,2.))),1.);}`,E.gu,{blending:ADD,vertexShader:'varying vec3 P;void main(){vec4 w=modelMatrix*vec4(position,1.);P=w.xyz-vec3(0.,-2600.,0.);gl_Position=projectionMatrix*viewMatrix*w;}'}),10,gE);E.gr.scale.set(6400,4200,1);E.gr.position.z=-60;
 const s0=add(OE,E.bz(0));seg(T.dive[0],T.g1,top(4),s0,0,k=>k*k*(3-2*k));hit(T.g1,s0,.8,{ring:.6,yaw:1});seg(T.g1,T.run[0],s0,add(s0,[6,0,0]));
 SEG.push({a:T.run[0],b:T.run[1],fn:k=>add(OE,E.bz(io(k)*.985+.015*k))});const s1=add(OE,E.bz(1)),t3e=add(OE,[292+E.t3.w+24,292-20,0]);hit(T.run[1],s1,.4,{ring:.4});
 seg(T.run[1],T.g3[0]+.04,s1,s1);seg(T.g3[0]+.04,T.g3[1],s1,t3e,0,lin);seg(T.g3[1],T.leave[0],t3e,t3e);
 // --- 6. the message box
 const mkBox=(par,w,h,fs,order)=>{const g=grp(par),gl=Glass(w,h,h*.2,order,g),bt=Glass(h*.54,h*.54,h*.14,order+3,g);bt.q.position.set(w/2-h*.52,0,0);const k=h/316;
   const bm=mesh(mat(`uniform float hot;float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return min(max(q.x,q.y),0.)+length(max(q,0.))-r;}
    void main(){vec2 p=(v-.5)*200.;float d=sd(p,vec2(84.),44.),a=1.-smoothstep(-1.,1.,d);vec3 c=mix(vec3(.80,.21,.025),vec3(1.05,.36,.05),v.y);c+=vec3(.5,.3,.12)*exp(-pow((d+3.)/3.,2.));
    float s=min(min(max(abs(p.x)-3.6,abs(p.y)-24.),max(abs(abs(p.x)*.7071+(p.y-24.)*.7071)-3.6,abs(-abs(p.x)*.7071+(p.y-24.)*.7071)-26.)),1e3);float ar=1.-smoothstep(-1.,1.,s);ar*=step(-27.,p.y)*step(abs(p.x),25.);c=mix(c,vec3(1.),ar);c=mix(c,vec3(3.2,2.3,1.2),hot);gl_FragColor=vec4(c,a);}`,{hot:{value:0}}),order+5,g);bm.position.set(w/2-h*.52,0,0);bm.scale.setScalar(200*k);bt.u.fill.value=0;bt.u.rim.value=.8;
   const av=(lj)=>mesh(mat(lj?`void main(){vec2 p=v-.5;float d=length(p);vec3 c=vec3(1.5,.75,.18)*(1.-smoothstep(.13,.2,d))+vec3(.75,.27,.03)*exp(-d*d*28.);gl_FragColor=vec4(c,(1.-smoothstep(.40,.44,d)));}`:
    `void main(){vec2 p=v-.5;float d=length(p),a=1.-smoothstep(.46,.49,d);float b=1.-smoothstep(.15,.165,length(p-vec2(0.,.08)));b=max(b,1.-smoothstep(.27,.285,length((p-vec2(0.,-.36))*vec2(1.,1.05))));gl_FragColor=vec4(mix(vec3(.13,.12,.135),vec3(.022),b),a);}`,{}),order+4,g);
   const a1=av(0),a2=av(1);for(const a of[a1,a2]){a.position.set(-w/2+h*.385,h*.27,0);a.scale.setScalar(58*k)}
   const l1=Text('You',54*k,{par:g,order:order+4,align:-1,weight:500,res:2.4,color:[.3,.29,.31],ls:0}),l2=Text('LEJIEND',54*k,{par:g,order:order+4,align:-1,weight:600,res:2.4,color:[.62,.42,.2],ls:.02});l1.g.position.set(-w/2+h*.385+48*k,h*.27,0);l2.g.position.copy(l1.g.position);
   const tx=(s)=>{const t=Text(s,fs,{par:g,order:order+6,align:-1,res:2});t.g.position.set(-w/2+h*.29,-h*.115,0);return t};return{g,gl,bt,bm,a1,a2,l1,l2,tx,w,h,btn:[w/2-h*.52,0],tx0:-w/2+h*.29,ty:-h*.115}};
 F.mk=mkBox;F.b=mkBox(gF,1790,316,140,60);F.t=F.b.tx('I want to build an app');
 const type=(o,b,tx,tm,inP,t0)=>{const y=b.ty-6,s=add(o,[b.tx0-8,y,0]),e=add(o,[b.tx0+tx.w+22,y-tx.size*.3,0]),m=add(o,[b.tx0+tx.w+10,y,0]);seg(t0,tm[0],inP,s,-60*b.h/316,k=>k**1.5);hit(tm[0],s,.45,{ring:.55*b.h/316+.1});seg(tm[0],tm[1],s,m,0,lin);seg(tm[1],tm[1]+.12,m,e,0,eo);return e};
 const send=(o,b,e,t)=>{const p=add(o,[...b.btn,0]);seg(t-.42,t,e,p,170*b.h/316,k=>k**1.35);hit(t,p,.7,{ring:.62*b.h/316+.15});return p};
 const mid=add(OF,[-500,330,0]);seg(T.leave[0],T.leave[1],t3e,mid,60,io);let e1=type(OF,F.b,F.t,T.b1,mid,T.leave[1]);seg(T.b1[1]+.12,T.send1-.42,e1,e1);const p1=send(OF,F.b,e1,T.send1);
 // --- rows that rush past while the card is made
 const RW=['prompt','plan','data','database','design','code','login','test','fix','deploy','domain','share'],RC=[[.95,.28,.04],[1.1,.55,.18],[.8,.07,.02],[.72,.66,.62]];
 S.add(TL);RW.forEach((n,i)=>{const g=grp(TL),y=-1900+(i*1500/12)+OG[1]+70,c=RC[i%4],lx=((i*37)%7-3)*42;g.position.set(OG[0]+lx,y,0);const tx=Text(n,34,{par:g,order:21,fam:'JetBrains Mono',weight:500,ls:0,align:-1,color:[.62,.58,.56]});tx.g.position.x=-560;
  const pt=mat(`uniform vec3 c;void main(){gl_FragColor=vec4(c,1.);}`,{c:{value:new V3(...c)}});const m0=mesh(pt,20,g);m0.position.set(-584,0,0);m0.scale.set(7,30,1);const ln=mesh(pt,20,g);const w=560+((i*83)%5)*50;ln.position.set(-190+w/2,0,0);ln.scale.set(w,4,1);for(let k=0;k<6;k++){const d=mesh(pt,20,g);d.position.set(-190+w*(k/5*.94+.03+.02*Math.sin(i*3+k*5)),0,0);d.rotation.z=Math.PI/4;d.scale.setScalar(17)}});
 // --- 7. the card
 const CW=1234,CH=694;G.c=grp(gG);G.gray=Glass(CW,CH,58,40,G.c);G.gray.u.fill.value=1;G.gray.u.lift.value=.055;G.gray.u.rim.value=.22;G.lit=Glass(CW,CH,58,41,G.c);G.lit.u.fill.value=.9;G.lit.u.warm.value=1;G.lit.u.rim.value=1.5;
 G.t1=Text('Your',176,{par:G.c,align:-1,order:46,res:2,depth:9,weight:700});G.t1.g.position.set(-CW/2+132,CH/2-166,0);G.t2=Text('app',176,{par:G.c,align:-1,order:46,res:2,depth:9,weight:700});G.t2.g.position.set(-CW/2+132,CH/2-336,0);
 const flat=(w,h,r,o,s)=>mesh(mat(`uniform vec2 z;uniform float r,w;uniform vec3 c,c2;float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return min(max(q.x,q.y),0.)+length(max(q,0.))-r;}void main(){float d=sd((v-.5)*z,z*.5,r);gl_FragColor=vec4(mix(c,v.x<.62||r>20.?c2:c2*.13,w),1.-smoothstep(-1.2,.2,d));}`,{z:{value:new THREE.Vector2(w,h)},r:{value:r},w:{value:0},c:{value:new V3(.135,.13,.14)},c2:{value:new V3(...s)}}),o,G.c);
 G.l1=flat(496,20,10,45,[1.15,.42,.05]);G.l1.scale.set(496,20,1);G.l1.position.set(-CW/2+132+248,-104,1);G.l2=flat(326,20,10,45,[1.15,.42,.05]);G.l2.scale.set(326,20,1);G.l2.position.set(-CW/2+132+163,-150,1);G.bt=flat(248,92,46,45,[1.0,.30,.035]);G.bt.scale.set(248,92,1);G.bt.position.set(-CW/2+132+124,-240,1);
 G.bl=Text('Open',42,{par:G.c,order:47,res:2.4,color:[.9,.88,.86]});G.bl.g.position.set(-CW/2+132+124,-240,3);
 const shp=['1.-smoothstep(.485,.5,length(v-.5))','1.-smoothstep(-.01,.005,length(max(abs(v-.5)-.40,0.))-.095)','smoothstep(-.004,.012,min(v.y-.03,min((v.x-.02)*.895-(v.y-.03)*.447,(.98-v.x)*.895-(v.y-.03)*.447)))','smoothstep(.235,.25,length(v-.5))*(1.-smoothstep(.485,.5,length(v-.5)))'];
 const sp4=[[245,140],[450,140],[245,-88],[450,-88]];G.sh=shp.map((f,i)=>{const q=mesh(mat(`uniform float op;void main(){gl_FragColor=vec4(vec3(.21,.20,.215),(${f})*op);}`,{op:{value:1}}),45,G.c);q.scale.setScalar(178);q.position.set(...sp4[i],1);return q});
 // things on the card: real 3D, lit by the studio picture
 const env=await studio();S.environment=env;const pm=o=>new THREE.MeshPhysicalMaterial({envMapIntensity:1,transparent:true,...o});
 const mO=pm({color:0xff3a08,roughness:.24,clearcoat:.45,clearcoatRoughness:.05,emissive:0x5a1000,emissiveIntensity:.55}),mK=pm({color:0x0a0807,roughness:.34,envMapIntensity:.45,clearcoat:.22,clearcoatRoughness:.22}),mC=pm({color:0xc99f8a,roughness:.5,clearcoat:.2,envMapIntensity:.8,emissive:0x2a1408,emissiveIntensity:.4}),mG=pm({color:0xffa62e,metalness:1,roughness:.12,envMapIntensity:1.8,emissive:0x3a1500,emissiveIntensity:.7});G.mats=[mO,mK,mC,mG];
 const ob=(g,m,p,s,rot)=>{const q=new THREE.Mesh(g,m);q.renderOrder=52;G.c.add(q);q.userData={p,s,rot};return q};
 G.ob=[ob(new THREE.SphereGeometry(1,96,64),mO,[262,232,130],150,[0,0,0]),ob(new RoundedBoxGeometry(1.62,1.62,1.62,8,.16),mK,[700,236,90],138,[.5,.7,.1]),ob(coneGeo(),mC,[330,-228,150],132,[.9,.2,-1.1]),ob(new THREE.TorusGeometry(.74,.27,48,120),mG,[668,-236,90],146,[.35,-.5,.2])];
 const mix4=[mG,mK,mC,mO];G.sm=[];for(let i=0;i<24;i++){const a=rnd(i+3)*6.28,rr=rnd(i+31),in_=i<4,p=in_?[[90,60,60],[560,-60,60],[300,335,40],[610,-345,60]][i]:[Math.cos(a)*(820+rr*560),Math.sin(a)*(430+rr*330),-260+rnd(i+77)*520];G.sm.push(ob(G.ob[0].geometry,mix4[(in_?[1,1,0,0][i]:(i*7)%4)],p,in_?22:9+rnd(i+11)**2*30,[0,0,0]))}
 S.add(new THREE.AmbientLight(0xffb070,.25));const kl=new THREE.DirectionalLight(0xffe0c0,1.3);kl.position.set(-.5,.9,1);S.add(kl);for(const[x,y,z,i]of[[1,.35,-.55,7],[-.8,.7,-.8,4]]){const l=new THREE.DirectionalLight(0xff8a2a,i);l.position.set(x,y,z);S.add(l)}
 // dot: from the button, up through the rows, into the card
 const ce=add(OG,[95,40,60]);seg(T.send1,T.up[1],p1,add(OG,[-40,-160,60]),0,io,{bend:[430,0,0]});seg(T.up[1],T.up[1]+.42,add(OG,[-40,-160,60]),ce,0,eo);seg(T.up[1]+.42,T.live,ce,ce);hit(T.live,ce,1.7,{ring:1.7});
 const P=i=>G.ob[i].userData.p,ov=(i,dy,dz=0)=>add(OG,[P(i)[0]*1.0,P(i)[1]+dy,P(i)[2]+dz]);
 const tour=[[T.live,ce],[T.live+.36,ov(0,176)],[T.live+.8,ov(1,178)],[T.live+1.16,ov(3,40,60)],[T.live+1.52,add(OG,[-520,330,20])]];tour.slice(1).forEach(([t,p],i)=>{seg(tour[i][0],t,tour[i][1],p,130,lin,{hop:1});hit(t,p,.28,{ring:.38,ob:[0,1,3,-1][i]})});
 // --- 8. what if I break it / we fix it together
 G.b=mkBox(gG,1234,222,94,60);G.b.g.position.y=-560;const OB=add(OG,[0,-560,0]);G.q1=G.b.tx('What if I break it?');G.q2=G.b.tx('We fix it together');
 let e2=type(OB,G.b,G.q1,T.b2,add(OG,[-520,330,20]),T.live+1.52);seg(T.b2[1]+.12,T.send2-.42,e2,e2);const p2=send(OB,G.b,e2,T.send2);
 const u1=ov(0,150);seg(T.send2,T.send2+.42,p2,u1,120,eo);seg(T.send2+.42,T.send2+.5,u1,u1);let e3=type(OB,G.b,G.q2,T.b3,u1,T.send2+.5);seg(T.b3[1]+.12,T.send3-.42,e3,e3);const p3=send(OB,G.b,e3,T.send3);
 // once round the card, then everything folds into the dot
 const or=[p3,ov(3,30,80),add(OG,[-40,60,240]),add(OG,[-760,-60,120]),add(OG,[-120,-330,240]),add(OG,[330,-60,260]),add(OG,[60,30,80])].map(p=>new V3(...p)),cv=new THREE.CatmullRomCurve3(or,false,'centripetal');SEG.push({a:T.send3,b:T.orbit[1],fn:k=>cv.getPoint(cl(k*k*(3-2*k)*.6+k*.4)).toArray()});
 const o0=OG,c0=add(OG,[60,30,80]);seg(T.orbit[1],T.fold[1],c0,o0,0,io);hit(T.fold[1],o0,.5,{ring:0});
 // --- 9. Still feel small?
 J_=Text('Still feel small?',232,{par:gJ});const inJ=add(OG,[J_.left-70,0,0]),qx=J_.L.at(-1),st4=add(OG,[qx.x-3,-J_.size*.364+13,0]),mJ=add(OG,[J_.right+20,-10,0]);
 seg(T.fold[1],T.b4[0],o0,inJ,-90,io);seg(T.b4[0],T.b4[1],inJ,mJ,0,lin);seg(T.b4[1],T.b4[1]+.16,mJ,st4,0,eo);seg(T.b4[1]+.16,T.hop4-.06,st4,st4);const top4=add(OG,[0,400,0]);seg(T.hop4-.06,T.hop4+.28,st4,top4,-40,eo);seg(T.hop4+.28,T.boom-.16,top4,top4);
 const KS=246;K.a=Text('LEJIEND',KS,{par:gK,align:1,order:64,weight:700,ls:.004});K.b=Text('link',KS,{par:gK,align:-1,order:64,weight:700,ls:-.01});const gap=50,sh=(K.b.w-K.a.w)/2;K.x=-sh;K.a.g.position.x=K.x-gap/2;K.b.g.position.x=K.x+gap/2;
 const kd=add(OG,[K.x,-KS*.364+18,0]);seg(T.boom-.16,T.boom,top4,kd,0,ei);hit(T.boom,kd,2,{ring:2});seg(T.boom,T.jump[0],kd,kd);seg(T.jump[0],T.jump[1],kd,kd,230,lin,{hop:1});hit(T.jump[1],kd,.6,{ring:.6});seg(T.jump[1],99,kd,kd);
 const kw=K.a.w+K.b.w+gap+240;K.p=Glass(kw,410,205,60,gK);K.t=Text('Start small.',96,{par:gK,order:64,weight:500,res:2});K.t.g.position.y=-300;K.t2=Text('Free and paid classes',60,{par:gK,order:64,weight:500,res:2.4,color:[.70,.64,.60],ls:-.005});K.t2.g.position.y=-408;
 // ---------- camera: [time, x, y, distance, yaw, pitch, roll]
 const px=i=>PG[i].x*.92;CAM=[[0,-10,30,1.03,0,0,0],[T.stop1-.2,10,20,1,0,0,0],[T.stop1+.5,30,10,.985,0,0,0],[T.sweep[0],30,10,.98,0,0,0],[T.sweep[1],0,0,1,0,0,0],[T.w2[1],0,0,1,0,0,0],[T.zoom[0],10,0,.97,0,0,0],
  [T.zoom[1]-.001,st2[0],st2[1],.026,-.42,.08,.05,k=>k**1.7],[T.zoom[1],0,0,.80,0,0,.03,lin],[T.zoom[1]+.55,0,0,1,0,0,0,eo],[T.squeeze[0],0,0,.97,0,0,0],[T.drop-.1,0,40,1,0,0,0],[T.drop+.02,0,10,1.02,0,0,0],[T.pills[0],px(0)+230,40,.86,.16,0,-.02],[T.pills[1]-.1,px(0)+430,50,.80,.10,0,-.02],[T.pills[1]+.35,px(1)+110,40,.78,0,0,.02],[T.pills[2]+.1,px(2)-20,20,.80,-.06,0,0],[T.pills[3]-.2,px(2)+190,20,.80,-.05,0,0],[T.pills[3]+.35,px(3),20,.78,-.12,0,.03],[T.pills[4]+.1,px(4)-130,40,.82,-.02,0,0],[T.dive[0]-.05,px(4)-60,40,.72,0,0,0],
  [T.g1,OE[0]-660,OE[1]-250,.72,-.62,-.05,0,k=>k*k*(3-2*k)],[T.run[0],OE[0]-600,OE[1]-240,.66,-.74,-.02,.03,lin],[mix(...T.run,.55),OE[0]-250,OE[1]+20,.60,-.42,.1,-.10],[T.run[1],OE[0]+190,OE[1]+250,.62,-.12,.06,-.04],[T.wide,OE[0]-30,OE[1]-20,1.03,0,0,0],[T.leave[0],OE[0]-30,OE[1]-20,1.0,0,0,0],
  [T.leave[1]+.06,OF[0]-110,OF[1]+20,1.12,0,0,0,k=>io(k)],[T.b1[0],OF[0]-40,OF[1]+20,1.10,0,0,0],[T.send1,OF[0]+20,OF[1]+10,1.01,0,0,0],[T.up[1],OG[0],OG[1]-10,1.06,0,.02,.02,io],[T.live-.12,OG[0],OG[1]-20,.96,0,0,0],[T.live+.30,OG[0]+110,OG[1]+30,1.28,0,0,0,eo],[T.live+1.7,OG[0]+110,OG[1]+20,1.24,0,0,0],[T.box2+.4,OG[0]+110,OG[1]-180,1.42,0,0,0],[T.send2-.05,OG[0]+110,OG[1]-180,1.36,0,0,0],[T.send2+.25,OG[0]+90,OG[1]-170,1.52,0,0,.03,eo],[T.b3[0],OG[0]+110,OG[1]-180,1.42,0,0,0],[T.send3-.05,OG[0]+110,OG[1]-180,1.36,0,0,0],[T.send3+.3,OG[0]+90,OG[1]-60,1.56,0,0,-.03,eo],[T.orbit[1],OG[0]+80,OG[1],1.26,0,0,0],[T.fold[1],OG[0],OG[1],1,0,0,0],
  [T.b4[1],OG[0],OG[1],1,0,0,0],[T.hop4,OG[0],OG[1],.955,0,0,0],[T.boom-.05,OG[0],OG[1],1,0,0,0],[T.boom+.02,OG[0],OG[1],.90,0,0,0],[T.boom+.7,OG[0],OG[1]-40,1.09,0,0,0,eo],[T.END,OG[0],OG[1]-60,1.005,0,0,0,lin]];
 IM.sort((a,b)=>a.t-b.t);
}
function coneGeo(){const p=[],r=.09;p.push(new THREE.Vector2(0,-.95));p.push(new THREE.Vector2(.86-r,-.95));for(let i=0;i<=8;i++){const a=-Math.PI/2+i/8*(Math.PI/2+.45);p.push(new THREE.Vector2(.86-r+Math.cos(a)*r,-.95+r+Math.sin(a)*r))}for(let i=0;i<=8;i++){const a=.45+i/8*(Math.PI/2-.45);p.push(new THREE.Vector2(Math.cos(a)*.07,.92+Math.sin(a)*.07))}return new THREE.LatheGeometry(p,96)}
async function studio(){const im=new Image();const ok=await new Promise(r=>{im.onload=()=>r(1);im.onerror=()=>r(0);im.src='./env/studio.png'});const c=document.createElement('canvas');c.width=1024;c.height=512;const x=c.getContext('2d',{willReadFrequently:true});
 if(ok)x.drawImage(im,0,0,1024,512);else{x.fillStyle='#050302';x.fillRect(0,0,1024,512);x.filter='blur(3px)';x.fillStyle='#fff4e4';x.fillRect(330,120,46,230);x.fillRect(640,90,60,190);x.fillStyle='#ff9a30';x.fillRect(820,150,120,200);x.fillStyle='#ffd9a8';x.fillRect(420,60,170,12)}
 const d=x.getImageData(0,0,1024,512).data,f=new Float32Array(1024*512*4);for(let i=0;i<d.length;i+=4){const l=[0,1,2].map(k=>(d[i+k]/255)**2.2),m=Math.max(...l),g=1+7*cl((m-.55)/.4)**2;const j=((511-((i>>2)/1024|0))*1024+((i>>2)%1024))*4;for(let k=0;k<3;k++)f[j+k]=l[k]*g;f[j+3]=1}
 const t=new THREE.DataTexture(f,1024,512,THREE.RGBAFormat,THREE.FloatType);t.mapping=THREE.EquirectangularReflectionMapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;const p=new THREE.PMREMGenerator(R),e=p.fromEquirectangular(t).texture;return e}
// ---------- where the dot is
function dotAt(t){let s=SEG[0];for(const q of SEG)if(t>=q.a)s=q;const k=pr(t,s.a,s.b);if(s.fn)return s.fn(k);const e=s.hop?k:s.e(k),p=s.p.map((v,i)=>mix(v,s.q[i],e));p[1]+=s.h*4*e*(1-e);if(s.bend)for(let i=0;i<3;i++)p[i]+=s.bend[i]*4*e*(1-e);return p}
const DOTK=t=>t>T.i1-.7&&t<0?0:1;
function camAt(t){let i=0;while(i<CAM.length-2&&t>=CAM[i+1][0])i++;const a=CAM[i],b=CAM[i+1],k=(b[7]||(k=>k*k*(3-2*k)))(pr(t,a[0],b[0]));return[1,2,3,4,5,6].map(j=>mix(a[j],b[j],k))}
const age=(t,x)=>t-x;
const wave=(t,l,hits)=>{let y=0;for(const[h,x,s]of hits){const d=Math.abs(l.x-x)/1500;y+=s*spring(t-h-d,2.6,5)}return y};
function write(tx,t,tm,o={}){const a=tx.left,b=tx.right;return(l)=>{const ti=tm[0]+(tm[1]-tm[0])*(l.x-a)/(b-a)-.01,k=pr(t,ti,ti+.30),q=t-ti,sz=tx.size;if(q<0)return{op:0};return{y:-sz*.42*(1-back(eo(k)))+(o.wave?o.wave(l):0),s:mix(.55,1,eo(k)),bl:3.2*(1-k)**2,op:Math.min(1,.35+k*1.6),heat:q<.05?.5+q*10:Math.max(0,1-(q-.05)/.62)}}}
function scene(t){
 const D=dotAt(t),rel=(o)=>[D[0]-o[0],D[1]-o[1],D[2]];let en=0;for(const h of IM)if(t>=h.t)en+=h.s*Math.exp(-(t-h.t)*3.2)*.6;
 const vis=(g,a,b)=>g.visible=t>=a&&t<b;
 // camera
 const c=camAt(t),dr=[Math.sin(t*.7)*3,Math.cos(t*.53)*2.4],dist=c[2]*BD;cam.position.set(c[0]+dr[0]*c[2]+Math.sin(c[3])*Math.cos(c[4])*dist*-1,c[1]+dr[1]*c[2]+Math.sin(c[4])*dist,Math.cos(c[3])*Math.cos(c[4])*dist);cam.up.set(Math.sin(c[5]),Math.cos(c[5]),0);cam.lookAt(c[0],c[1],0);cam.updateMatrixWorld();
 // cloth
 const inC=t>=T.zoom[1]-.0005,cloth=(t>=T.zoom[1]&&t<T.fold[1])||t>=T.boom;let op=.88;op*=mix(1,.48,pr(t,T.squeeze[0],T.drop+.3));op*=1-.75*pr(t,T.pills[4]-.05,T.pills[4]+.15);op=t>T.g1-.2&&t<T.boom?.20+.16*pr(t,T.leave[0],T.leave[1]+.2):op;if(t>T.up[0]&&t<T.live)op*=mix(1,.35,pr(t,T.up[0],T.card));if(t>=T.live&&t<T.fold[1])op=.62;if(t>T.orbit[1]&&t<T.fold[1])op*=1-pr(t,T.orbit[1],T.fold[1]);if(t>=T.boom)op=mix(1.15,.55,pr(t,T.boom+.1,T.boom+1.3));
 bg.visible=cloth;bgU.op.value=op;bgU.sty.value=t<T.squeeze[0]?0:t<T.boom?.035*pr(t,T.squeeze[0],T.drop):.02*pr(t,T.boom+.4,T.boom+1.4);bgU.t.value=t*(t>T.boom?1.0:1.1)+(t>T.boom?9:0);bgU.en.value=Math.min(en,1.5)*(t>=T.zoom[1]&&t<T.zoom[1]+1?1.2:1)+(t>=T.zoom[1]?1.1*Math.exp(-(t-T.zoom[1])*3):0);bgU.zo.value=t<T.fold[1]?1.02-.62*Math.exp(-Math.max(0,t-T.zoom[1])*7):1.04+.1*pr(t,T.boom,T.END);
 bgU.sh.value.set((c[0])/5200+(t>=T.boom?.13:0),(c[1])/5200+(t>=T.boom?.1:0));
 dustU.t.value=t;dustU.o.value.set(c[0],c[1],0);
 {const k=pr(t,T.zoom[1]-.13,T.zoom[1]);iris.visible=k>0&&t<T.zoom[1];irU.R.value=.02+1.05*k**2.1;irU.op.value=pr(k,0,.28)}
 // dot field
 const field=t<T.zoom[1]||(t>=T.fold[1]-.02&&t<T.boom);gridU.op.value=field?(t>1&&t>T.fold[0]?pr(t,T.fold[1]-.02,T.fold[1]+.25)*(1-pr(t,T.hop4,T.boom-.1)):1):0;gridU.D.value.set(...D);gridU.o.value.set(t>20?OG[0]:0,t>20?OG[1]:0,0);
 // rings, sparks
 const act=IM.filter(h=>t>=h.t&&t<h.t+1.15).slice(-RN);spA.fill(0);let gr=[];rings.forEach((r,i)=>{const h=act[i];r.q.visible=false;if(!h)return;const a=t-h.t,sz=(h.ring??1)*430,k=eo(pr(a,0,.75));if(sz>0){const rad=14+sz*k;r.u.r.value=rad;r.u.fl.value=h.s>=1.6?1-pr(a,.03,.26):0;r.u.w.value=mix(20,15,k)*(.62+.55*(h.ring??1));r.u.op.value=(1-pr(a,.08,.78))**1.6*Math.min(1,.55+.5*h.s);r.q.position.set(...h.p);r.q.rotation.set(0,h.yaw?-.35:0,0);const s=2*(rad+r.u.w.value*4);r.q.scale.set(s,s,1);r.q.visible=true;if(h.s>.6||h.ring>.4)gr.push([h.p[0],h.p[1],rad,(1-pr(a,.1,.75))*Math.min(1,h.s)])}
  const n=Math.round(SN*Math.min(1,.25+h.s*.6));for(let j=0;j<n;j++){const q=i*SN+j,w=rnd(j*3.1+h.t*17)*6.283,v=(60+rnd(j+h.t*31)*330)*(.5+.6*h.s),e=1-Math.exp(-a*4.2);spP.set([h.p[0]+Math.cos(w)*v*e,h.p[1]+Math.sin(w)*v*e-150*a*a,h.p[2]+(rnd(j+9)-.5)*200*e],q*3);spA[q]=Math.max(0,1-a/(.35+rnd(j+5)*.75))*(.4+.6*rnd(j+2))}});
 spG.attributes.position.needsUpdate=spG.attributes.a.needsUpdate=true;for(const[u,i]of[[gridU.r1,1],[gridU.r2,2]]){const g=gr[gr.length-i];u.value.set(...(g||[0,0,0,0]))}
 // dot and tail
 let dk=1;if(t>T.zoom[0])dk=t<T.zoom[1]?1:1;if(t>T.up[1]&&t<T.live)dk=1+1.7*pr(t,T.up[1],T.live-.1);if(t>=T.live&&t<T.live+.3)dk=2.7-1.7*pr(t,T.live,T.live+.3);if(t>T.orbit[1]&&t<T.fold[1]+.35)dk=1+2.2*pr(t,T.orbit[1],T.fold[1]-.03)*(1-pr(t,T.fold[1],T.fold[1]+.35));if(t>T.pills[4]&&t<T.dive[0])dk=.75;const inText=(t>T.stop1&&t<T.sweep[0])||(t>T.stop3&&t<T.squeeze[0])||(t>T.g3[1]&&t<T.leave[0])||(t>T.b4[1]&&t<T.hop4);
 dot.position.set(...D);dot.quaternion.copy(cam.quaternion);dot.scale.setScalar(1400*(1+(dk-1)*.42)*(inText?.8:1)*(t>=T.boom?mix(1,1.75,pr(t,T.boom,T.boom+.4)):1));dU.k.value=Math.min(dk,1.6)*(t>=T.boom?.92:1)*(t>T.zoom[0]&&t<T.zoom[1]?1:1);dU.w.value=(t>T.g1&&t<T.fold[0])||t>=T.boom?1:.8;
 const TL_=.17,p0=[];trail.set(k=>dotAt(t-TL_*(1-k)));trail.u.op.value=t<.06||(t>T.zoom[1]&&t<T.zoom[1]+.2)?0:1;trail.u.w.value=30*(dk>1?1+(dk-1)*.6:1);
 lamp.position.set(D[0],D[1],D[2]+90);lamp.intensity=t>T.live&&t<T.fold[1]?5200:0;
 // 1
 vis(gA,0,T.sweep[1]+.55);if(gA.visible)A.set((l,i)=>{const w=words_A.findIndex(w=>i>=w.a&&i<=w.b),ht=T.tap[w],q=t-ht;let s={dim:q<0?.27:1,heat:q<0?0:Math.max(0,.85-q/.42),y:q<0?0:-24*spring(q,2.7,6.5)};s.y+=wave(t,l,[[T.stop1,A.right,34]]);const cx=T.sweep[0]+(T.sweep[1]-T.sweep[0])*pr(l.x,A.right+30,-1150)**.72,z=t-cx;if(z>0){const a=rnd(i+3)*6.28,v=170+rnd(i*7)*260;s={x:Math.cos(a)*v*eo(pr(z,0,.6))+120*z,y:Math.sin(a)*v*.8*eo(pr(z,0,.6))-160*z*z,r:(rnd(i+40)-.5)*7*z,heat:.75-z*.6,op:1-pr(z,.12,.5),bl:2.6*z,s:1-.35*pr(z,0,.5)}}return s});
 // 2
 vis(gB,T.w2[0]-.05,T.zoom[1]);if(gB.visible)B.set(write(B,t,T.w2,{wave:l=>wave(t,l,[[T.stop2,B.right,20]])}));
 // 3
 vis(gC,T.zoom[1],T.drop);if(gC.visible){const sq=pr(t,T.squeeze[0],T.squeeze[1]),f=(l,i)=>{const k=pr(t,T.zoom[1]+.06+(l.x-C.left)/(C.w)*.26,T.zoom[1]+.36+(l.x-C.left)/(C.w)*.26);return{x:(1-eo(k))*150-l.x*io(sq)*.8,bl:4*(1-k)**1.5+sq*2.5,op:Math.min(1,k*1.3)*(1-pr(sq,.55,1)),heat:(1-k)*.45,y:wave(t,l,[[T.stop3,C.right,30],[T.i1,C.L[15].x,-10],[T.i2,C.L[21].x,-10]]),s:1-.45*io(sq)}};
  C.set((l,i)=>i===15&&t>=T.i1||i===21&&t>=T.i2?{op:0}:f(l,i));C2.set((l,i)=>i===15&&t>=T.i1||i===21&&t>=T.i2?{...f(l,i),heat:Math.max(0,.9-(t-(i===15?T.i1:T.i2))/.5)}:{op:0});
  const b=pr(t,T.squeeze[0]+.12,T.squeeze[1]+.16);bar.q.visible=b>0;bar.size(mix(1500,400,eo5(b)),mix(6,128,back(eo(b))));bar.u.r.value=80;bar.u.flash.value=1;bar.u.rim.value=.5;bar.u.op.value=Math.min(1,b*5)}
 // 4
 vis(gD,T.drop,T.g1);if(gD.visible){const k=back(eo(pr(t,T.drop,T.drop+.42))),fl=1-pr(t,T.drop,T.drop+.22);PG.forEach((p,i)=>{const h=t-T.pills[i],next=t-(T.pills[i+1]||T.dive[0]);let y=0,z=0,s=mix(.35,1,k);if(h>0){y=-(i===1?70:i===4?10:34)*spring(h,2.3,6);if(i===3)s*=1+.26*Math.sin(Math.PI*pr(h,0,.5))}p.g.position.set(p.x*k,y,z);p.g.scale.setScalar(s);p.g.rotation.z=h>0?.05*spring(h,1.9,5)*(i%2?1:-1):0;
   const lt=h>0?Math.max(i===4?1.5:0,1.9*Math.exp(-h*(i===2?2.2:4.2))):Math.exp(-Math.max(0,-h)*9)*.8,dark=i<4?1-.86*pr(t,T.pills[4],T.pills[4]+.22):1,u=p.gl.u;u.L.value.set((D[0]-p.x*k)/s,(D[1]-y)/s,0);u.lt.value=lt;u.rim.value=(i===4&&h>0?1.9:.62)*dark;u.flash.value=fl*.8;u.lift.value=.012;u.warm.value=i===4?.8*pr(h,0,.15):0;
   p.tx.set((l,j)=>({dim:dark,heat:h>0?Math.max(0,.8-h/.4):0,y:h>0?26*spring(h-j*.035,3,7):0,bl:3*(1-pr(t,T.drop+.05,T.drop+.4)),op:pr(t,T.drop+.02,T.drop+.2)}))})}
 // 5
 vis(gE,T.dive[0],T.leave[1]+.12);if(gE.visible){const q=rel(OE),run=cl(t<T.run[0]?.0:(q[0]+470)/730),wd=pr(t,T.run[1],T.wide);E.gu.D.value.set(...q);E.gu.op.value=pr(t,T.dive[0]+.1,T.g1+.1);
  E.t1.set((l,j)=>{const h=t-T.g1;return{op:pr(t,T.dive[0]+.18,T.g1),y:h>0?16*spring(h-Math.abs(l.x)*.0004,2.6,6):0,heat:Math.max(0,.6-Math.max(0,h)/.4)*(h>-.1?1:0)}});
  E.t2.set((l,j)=>{const h=t-T.g2-j*.022;const k=pr(h,0,.3);return{op:Math.min(1,k*2),heat:h<0?0:Math.max(0,1-h/.6),x:-90*(1-eo(k)),bl:3*(1-k)}});E.ec.forEach((x,n)=>{const q=t-T.g2-.05,k=eo(pr(q,0,.42)),o=(1-pr(q,.12+.03*(4-n),.62+.04*(4-n)))*(q>0?1:0);x.set(()=>({x:-(n+1)*84*(1-pr(q,.25,.8)*.6)*k,y:(n+1)*62*k*(1-pr(q,.25,.8)*.6),z:-(n+1)*26,bl:.8+n*1.0,op:o*(.55-n*.13)}))});E.t3.set(write(E.t3,t,T.g3));
  const pul=t>T.wide+.2?pr(t,T.wide+.2,T.wide+.75):-1,on=pul>=0&&pul<1?io(pul):-1;for(const l of[E.ln,E.a,E.b])l.u.hot.value=t<T.wide?run:on;E.ln.u.op.value=.95;E.rg.forEach((r,i)=>r.u.op.value=1-wd);E.a.u.op.value=E.b.u.op.value=1-wd*.9;
  E.pt.forEach(p=>{const s=pr(t,T.run[1]-.1+p.k*.35,T.run[1]+.15+p.k*.35),h=on>=0?Math.exp(-(((p.k-on)/.07)**2)):0;p.q.scale.setScalar(12*s*(1+h*1.4));p.q.material.uniforms.h.value=h});E.hd.forEach((h,i)=>{h.u.op.value=pr(t,T.wide-.5,T.wide);h.u.b.value=1});E.tk.forEach((x,i)=>x.set(()=>({op:pr(t,T.wide-.3+i*.06,T.wide+.1+i*.06)})));E.dia.forEach((d,i)=>d.scale.setScalar(19*(i?pr(t,T.run[1]-.05,T.run[1]+.1):1)))}
 // boxes
 const box=(b,o,cls,opts)=>{const q=rel(o),near=t<opts.off;b.gl.u.L.value.set(q[0],q[1],0);b.gl.u.lt.value=opts.lt??1.15;b.gl.u.rim.value=.26;b.gl.u.fill.value=.86;b.gl.u.lift.value=.006;const p=opts.hits.reduce((a,h)=>a+(t>h?Math.exp(-(t-h)*5):0),0),dn=opts.hits.reduce((a,h)=>a+(t>h?spring(t-h,2.6,7):0),0);b.bm.material.uniforms.hot.value=Math.min(1,p*1.1);b.bm.scale.setScalar(200*b.h/316*(1-.13*dn));b.bt.u.lt.value=p;b.bt.u.L.value.set(0,0,0);const lj=opts.lj;b.a1.visible=!lj;b.a2.visible=!!lj;b.l1.set(()=>({op:lj?0:1}));b.l2.set(()=>({op:lj?1:0}))};
 vis(gF,T.leave[0]-.1,T.up[1]+.1);if(gF.visible){box(F.b,OF,0,{off:T.send1,hits:[T.send1]});const out=pr(t,T.send1,T.send1+.12);F.t.set(l=>{const s=write(F.t,t,T.b1)(l);return out>0?{...s,op:1-out,bl:3*out,y:30*out}:s})}
 TL.visible=t>T.send1-.05&&t<T.live+.1;if(TL.visible){const k=t<T.up[1]?0:(t-T.up[1]);TL.position.y=mix(500,0,pr(t,T.send1,T.up[1]))-k*150;TL.position.z=0;TL.rotation.set(0,0,0)}
 // 7 and 8
 vis(gG,T.up[0]+.1,T.fold[1]);if(gG.visible){const L=t>=T.live,q=t-T.live,brk=t<T.send2?0:t<T.send3?back(eo(pr(t,T.send2,T.send2+.5))):1-back(eo(pr(t,T.send3,T.send3+.45))),fo=ei(pr(t,...T.fold));
  const yaw=L?.34*Math.exp(-q*1.1)*1.0+.27*Math.sin(q*.62+2.2)*Math.min(1,q)-.02:0,pit=L?.05*Math.sin(q*.8):0;G.c.rotation.set(pit+brk*.10,yaw+brk*.12,(L?-.03*Math.exp(-q*2):.0)-brk*.085+fo*.55);G.c.position.set(brk*-14+fo*0,(1-eo(pr(t,T.up[0]+.12,T.card)))*560,0);G.c.scale.setScalar((L?1+.05*spring(q,2.4,5):1)*(1-fo)+.0001);
  const li=pr(q,0,.16);G.gray.u.op.value=1-li;G.lit.u.op.value=li;G.lit.u.flash.value=0;G.lit.u.rim.value=1.35+Math.min(1,en)*.9;const lq=[D[0]-OG[0],D[1]-OG[1],0];for(const g of[G.gray,G.lit]){g.u.L.value.set(...lq);g.u.lt.value=L?.5:.35*pr(t,T.up[1],T.live)}
  for(const[tx,o]of[[G.t1,0],[G.t2,5]])tx.set((l,j)=>({dim:L?1:.34,heat:L?Math.max(0,.8-q/.45):0,y:(L?18*spring(q-(j+o)*.03,2.6,5.5):0)+brk*(rnd(j+o+14)-.5)*46,r:brk*(rnd(j+o+2)-.5)*.75,x:brk*(rnd(j+o+8)-.5)*34}));G.bl.set(()=>({dim:L?1:.12}));for(const m of[G.l1,G.l2,G.bt])m.material.uniforms.w.value=li;
  G.sh.forEach(s=>s.material.uniforms.op.value=1-li);const all=[...G.ob,...G.sm];all.forEach((o,i)=>{const u=o.userData,big=i<4,k=back(eo(pr(q,.0+(big?i*.035:.02),.42+(big?i*.035:.2))));o.visible=L;if(!L)return;const src=big?sp4_[i]:[95,40,60],f=1+brk*(big?.24+.13*i:.12),bob=Math.sin(t*1.3+i*1.7)*(big?9:14);let hop=0;for(const h of IM)if(h.ob===i&&t>h.t)hop-=26*spring(t-h.t,2.2,5);
   o.position.set(mix(src[0],u.p[0],k)*f+brk*(big?[-60,150,-30,110][i]:0),mix(src[1],u.p[1],k)*f+bob+hop+brk*(big?[150,70,-70,-110][i]:0),mix(src[2]||20,u.p[2],k)+brk*(big?[60,120,120,60][i]:0));o.scale.setScalar(Math.max(.001,u.s*k));const sr=big?.55:.3;i===3?o.rotation.set(u.rot[0]+.35*Math.sin(t*.9)+brk*1.4,u.rot[1]+.45*Math.sin(t*.7+1)+brk*1.1,t*.5):o.rotation.set(u.rot[0]+t*sr*[0,.5,.35,.7][i%4]+brk*(1+i*.6),u.rot[1]+t*sr*.8+brk*1.5,u.rot[2]+t*sr*.25)});
  const bi=pr(t,T.box2-.35,T.box2+.1),bo=pr(t,T.send3+.05,T.send3+.5);G.b.g.visible=bi>0&&bo<1;G.b.g.position.y=-560-260*(1-back(eo(bi)))-420*ei(bo);G.b.g.rotation.z=-brk*.03+bo*.1;if(G.b.g.visible){const lj=t>T.send2+.35;box(G.b,add(OG,[0,G.b.g.position.y,0]),0,{off:99,hits:[T.send2,T.send3],lj,lt:1.1});
   const cv=(tx,tm,se)=>tx.set(l=>{const s=write(tx,t,tm)(l),o=pr(t,se,se+.12);return o>0?{...s,op:s.op*(1-o),bl:3*o,y:20*o}:s});cv(G.q1,T.b2,T.send2);cv(G.q2,T.b3,T.send3)}}
 // blue while it is broken
 const bl=t>=T.send2&&t<T.send3+.6;pOut.u.bl.value=0;pOut.u.rad.value=-1;if(bl){const s=t<T.send3?T.send2:T.send3,back_=t>=T.send3;const v=new V3(OG[0]+G.b.btn[0],OG[1]-560,0).project(cam);pOut.u.ctr.value.set(v.x*.5+.5,v.y*.5+.5);pOut.u.rad.value=ei(pr(t,s,s+.42))*1.2+eo(pr(t,s,s+.42))*1.1;pOut.u.bl.value=back_?1:0}
 // 9
 vis(gJ,T.fold[1],T.boom);if(gJ.visible)J_.set((l,i)=>{const s=write(J_,t,T.b4,{wave:l=>wave(t,l,[[T.b4[1]+.16,J_.right,14]])})(l);const z=t-T.fall[0]-(l.x-J_.left)/J_.w*.16;if(z>0){s.y-=900*z*z*3.2;s.r=(rnd(i+4)-.5)*3.4*z+.5*z;s.bl=5*pr(z,0,.4);s.op=1-pr(z,.14,.42);s.dim=1-.4*pr(z,0,.3)}return s});
 // 10
 vis(gK,T.boom,99);if(gK.visible){const f=(tx,sx)=>(l,i)=>{const gx=l.x+sx,d=Math.abs(gx-K.x)/800,k=pr(t,T.boom+.05+d*.05,T.boom+.5+d*.14),e=back(eo(k));return{x:-(gx-K.x)*(1-e)*.92,y:110*Math.sin(Math.PI*Math.min(1,k*1.05))*(1-k)+(1-e)*50+wave(t,{x:gx},[[T.boom+.32,K.x,16],[T.jump[1],K.x,18]]),heat:Math.max(0,1-(t-T.boom-.1)/.62),op:Math.min(1,k*4),bl:3*(1-k)**2,s:mix(.5,1,e)}};K.a.set(f(K.a,K.a.g.position.x));K.b.set(f(K.b,K.b.g.position.x));
  const pk=pr(t,T.pill-.1,T.pill+.45),u=K.p.u;K.p.q.visible=pk>0;K.p.u.op.value=Math.min(1,pk*1.6);const b=back(eo(pk));K.p.q.scale.set((K.p.w+340)*mix(.9,1,b),(K.p.h+340)*mix(.82,1,b),1);const tr=(t-T.pill)/.85,per=tr<1.3;u.fill.value=.55;u.lift.value=.02;u.rim.value=.62*pr(t,T.pill+.3,T.pill+1.1)+.05+.3*Math.min(1,en);const ang=mix(.9,-5.4,cl(tr));u.L.value.set(per?Math.cos(ang)*K.p.w*.5:D[0]-OG[0],per?Math.sin(ang)*200:0,0);u.lt.value=per?1.7*(1-pr(tr,.9,1.3)):.0+.35*pr(tr,1.3,1.8);
  K.t.set(write(K.t,t,T.tag));K.t2.set((l,i)=>{const k=pr(t,T.tag2+i*.012,T.tag2+.35+i*.012);return{op:k,y:-14*(1-eo(k)),bl:2*(1-k)}})}
}
const sp4_=[[245,140,20],[450,140,20],[245,-88,20],[450,-88,20]];let words_A;
// ---------- one frame = several moments added together (real motion blur), then bloom, then screen colours
const FAST=[[T.sweep[0],T.sweep[1]+.1],[T.zoom[1]-.3,T.zoom[1]+.2],[T.squeeze[0],T.drop+.12],[T.dive[0],T.g1+.05],[T.leave[0]+.1,T.leave[1]],[T.send1,T.up[1]+.1],[T.live-.02,T.live+.25],[T.send2,T.send2+.3],[T.send3,T.fold[1]+.1],[T.boom-.2,T.boom+.4]];
function frame(t,sub,shutter=.62){sub=sub||(FAST.some(f=>t>=f[0]&&t<=f[1])?24:10);R.setRenderTarget(RA);R.setClearColor(0,1);R.clear();for(let i=0;i<sub;i++){let ts=t+(i/sub-.5)*shutter/60;const cut=T.zoom[1];if(t>=cut&&ts<cut)ts=cut;if(t<cut&&ts>=cut)ts=cut-.0006;ts=Math.max(0,ts);scene(ts);R.setRenderTarget(RS);R.clear();R.render(S,cam);pAcc.u.k.value=1/sub;draw(pAcc,RA)}
 let src=RA;for(let i=0;i<7;i++){pDn.u.a.value=src.texture;pDn.u.th.value=i?0:1;pDn.u.p.value.set(1/src.width,1/src.height);draw(pDn,MIP[i]);src=MIP[i]}let u=MIP[6];for(let i=5;i>=0;i--){pUp.u.a.value=u.texture;pUp.u.b.value=MIP[i].texture;pUp.u.p.value.set(1/u.width,1/u.height);pUp.u.w.value=.92;draw(pUp,UP[i]);u=UP[i]}pOut.u.seed.value=(t*60)%97;draw(pOut,null)}
window.READY=(async()=>{await build();words_A=words(A,'This little dot is you');frame(1);return true})();
window.J=(t,q=.95,sub)=>{frame(t,sub);return R.domElement.toDataURL('image/jpeg',q).split(',')[1]};window.TM=TM;window.IM=()=>IM.map(h=>({t:h.t,s:h.s,p:h.p}));
