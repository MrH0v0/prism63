float edgeMask(vec2 p,float d,float lod){
    vec2 h=vec2(d,0.);
    vec4 dx=F(p+h/factor,lod)-F(p-h/factor,lod);
    vec4 dy=F(p+h.yx,lod)-F(p-h.yx,lod);
    return length(vec2(dot(dx.xyz,vec3(.64,.51,.48)),dot(dy.xyz,vec3(.64,.51,.48))));
}
vec3 typecase(){
    float sz=.0209;
    vec2 q=uv*factor/sz;
    float move=hash(floor(q.x)+73.);
    float jump=floor((.54+move)*clock*8.)*.32;
    q.y-=jump;
    vec2 pos=(floor(q)+vec2(.5,jump+.5))*sz/factor;
    vec4 g=F(pos,3.);
    float stamp=dot(g.xyz,vec3(.23,.63,.31));
    int id=int(mod(37.*floor(q.x)-floor(q.y)+floor(stamp*9.),64.));
    vec2 st=fract(q);
    float character=textureLod(characters,(vec2(id%8,7-id/8)+st)*.125,clamp(log2(91.*pixel/sz)-.29,0.,4.)).r;
    float mist=cloudlets(pos);
    vec3 paper=vec3(1.,.911,.754)*(.942+.083*flick+.083*(fracNoise-.5));
    float red=step(.495,hash(floor(q)*14.847)+.356*stamp);
    vec3 pigment=mix(vec3(.071,.031,.035),vec3(.88,.119,.029),red);
    float opacity=sat(.023+.085*move+.59*smoothstep(.56,.77,mist)+hill(pos,0)*.61+hill(pos,1)*.25);
    if(pos.y<ground)opacity=.34+.36*hash(floor(q));
    float cloud=smoothstep(.06,.44,g.r);
    paper=mix(paper,pigment,cloud*(.53+.35*stamp));
    vec3 pen=mix(vec3(.108,.061,.067),mix(vec3(.091,.019,.021),cream,step(.465,stamp)),cloud);
    paper*=1.-.16*thin((st.x-.5)*sz,.00026)*.71;
    return mix(paper,pen,smoothstep(.03,.57,character)*max(opacity,cloud));
}
vec3 plasma(){
    vec2 p=fromHead/lengthR;
    float r=length(p*vec2(1.,1.32));
    float a=angle/pi;
    float q=f2(p*2.1-sec*.71)-.5;
    vec3 c=vec3(.012,.004,.053)+.43*night()*ice;
    float outer=0.;
    for(int i=0;i<4;i++){
        float x=a+.019*float(i)+.132*q+.097*f2(vec2(r*3.-sec*1.69,a*23.+float(i)*17.13));
        float d=abs(sin(x*float(i+13)*pi));
        float bolt=(.031+smoothstep(.31,.0,d)*.1)/(.044+19.*d*d);
        outer+=bolt*smoothstep(2.8,.56,r+q*.53+.16*float(i));
    }
    vec3 beam=mix(vec3(.112,.168,1.3),vec3(.05,1.2,1.6),sat(f.y+q));
    c+=outer*beam*.49+vec3(.062,.043,.431)*halo;
    float body=.64*edgeMask(uv,.005,1.)+.31*edgeMask(uv,.018,3.)+.34*f.y;
    float fil=pow(sat(1.-abs(sin(heat*16.+q*4.-2.9*sec))),8.)*ink;
    c+=beam*body+vec3(.416,.619,.945)*fil;
    c+=vec3(.844,.914,1.)*pow(sat(body),3.);
    c+=ice*(.68*thin(ringD,.0014)+.62*dustbit(uv,.855));
    return mix(hills(c,dusk),c,.35);
}
float fans(vec2 p){
    vec2 u=p*factor*13.;
    u.x+=.5*mod(floor(u.y),2.);
    vec2 d=vec2(fract(u.x)-.5,fract(u.y));
    float r=length(d);
    return max(thin((r-.472)*.04,.00088),line(r*9.)*step(r,.46));
}
float levelAt(vec2 p){
    vec4 v=F(p,2.5);
    return (v.r*.38+.44*v.g+.38*v.b+v.a*.19)+.027*sin(p.x*148.+sin(p.y*118.));
}
vec3 cutpaper(){
    vec3 red=vec3(.722,.033,.052);
    vec3 c=mix(vec3(.269,.006,.045),red,clamp(.61*flick+halo*.38,0.,1.));
    c+=.101*gold*fans(uv)+.062*sunbeam(42.)*orange;
    float sun=length((uv-vec2(.731,.694))*factor);
    c=mix(c,gold*.98,smoothstep(.086,.083,sun));
    c+=gold*thin(sun-.102,.0014);
    for(int j=0;j<3;j++){
        float d=uv.y-mountains(uv,j);
        c*=1.-.38*bell(d*73.);
        c=mix(c,red*(.76-.21*float(j)),smoothstep(.001,-.001,d));
        c+=gold*thin(d-.0001,.0016);
    }
    float v=levelAt(uv),u=levelAt(uv+vec2(.0033,.008));
    for(int i=0;i<8;i++){
        float a=.125+.103*float(i);
        vec3 paper=mix(vec3(.445,.004,.012),vec3(1.,.459,.084),float(i)/7.);
        if(i==1||i==5||i==7)paper=gold+vec3(.0,.072,.104);
        if(i==3)paper=red;
        c*=1.-.46*smoothstep(a-.03,a+.026,u);
        c=mix(c,paper,smoothstep(a-.006,a+.006,v));
        c+=.22*gold*smoothstep(.017,.0,abs(v-a));
    }
    c+=gold*(.67*thin(ringD,.002)+dustbit(uv,.835));
    float border=min(min(uv.x,1.-uv.x)*2.,min(uv.y,1.-uv.y));
    c=mix(c,gold,thin(border-.032,.002)+thin(border-.042,.0009));
    return c*(.96+.092*fracNoise);
}
vec3 deco(){
    float k=floor(32.*angle/pi);
    float y=uv.y;
    vec3 c=mix(vec3(.021,.136,.162),vec3(.059,.28,.286),mod(k,2.));
    vec3 brass=gold*(.69+.23*uv.y+.15*sin(4.*angle+5.*radial));
    c+=.42*brass*(line(32.*angle/pi)+line(9.*dist))*smoothstep(.2,.51,dist);
    for(int j=0;j<4;j++){
        float z=float(j)*.031+.09;
        float hd=abs(fromBase.x);
        float h=ground+z+.192*hd+.126*hash(floor(hd*(26.+4.*float(j))));
        float s=floor(h*33.)/33.-.087;
        c=mix(c,vec3(.016,.076,.092),step(y,s));
        c+=brass*(thin(y-s,.0015)+thin(y-s+.022,.0008)+step(y,s)*.57*line(hd*46.));
    }
    vec4 v=F(uv,3.);
    float a=fireVal(v);
    c=mix(c,mix(vec3(.056,.165,.194),brass,step(.53,fract(4.*a))),v.x);
    c+=brass*(1.12*edgeMask(uv,.005,2.)+aureole(fromHead));
    c+=.61*brass*thin(max(abs(screen.x),2.*abs(screen.y))-.91,.002);
    c+=.81*brass*thin(max(abs(screen.x),2.*abs(screen.y))-.937,.004);
    return c;
}
vec3 manga(){
    float bg=sat(.48+flick-.27*radial);
    float speed=hash(floor(244.*angle)+floor(beat*15.));
    float flint=smoothstep(.98,1.18,radial*(.48+.62*speed));
    float rays=step(.26,speed)*smoothstep(.16,.0,abs(fract(angle*244.)-.5))*flint;
    float v=step(.238,heat)*step(heat,.531)+step(.675,heat);
    float tone=step(length(fract(rot(.656)*screen*174.)-.5),.26)*step(.39,heat)*step(heat,.53);
    float border=step(.153,edgeMask(uv,.0038,.24));
    float groundInk=smoothstep(.65,.51,bg)*hill(uv,0);
    float paper=sat(1.-v-.9*rays-border-.87*groundInk-tone-.64*step(.58,speed)*flint+.97*thin(ringD,.008));
    return mix(vec3(.014,.009,.024),vec3(.983,.955,.878),paper);
}
vec3 pcb(){
    vec2 p=fromHead;
    vec2 q=abs(p);
    float x=max(q.x,q.y),y=min(q.x,q.y);
    float a=atan(q.y,q.x);
    float count=53.;
    float n=floor(y*count);
    float rnd=hash(n+step(q.x,q.y)*317.);
    float viaX=.127+.77*rnd;
    float k=.039*floor(hash(n+13.)*6.);
    float Y=y-min(k,max(0.,x-.19-k*.58));
    vec2 id=vec2(x,Y)*count;
    vec2 tile=floor(id);
    float strip=thin((fract(id.y)-.5)/count,.0017)*step(x,viaX);
    float hole=length(vec2(x-viaX,(fract(id.y)-.5)/count));
    float ring=thin(hole-.005,.0024);
    float power=.29+.49*sin(24.*x+2.*n-clock*9.);
    vec3 c=vec3(.005,.061,.057)+.093*grating(screen*120.)*vec3(.247,.47,.244);
    vec3 copper=mix(vec3(.516,.233,.038),vec3(1.,.882,.347),sat(.61*ink+power));
    c+=copper*(strip*.91+ring+step(hole,.002));
    float pad=step(max(abs(fract(id.x)-.5),abs(fract(id.y)-.5)),.348);
    c+=vec3(.07,.85,.481)*ink*(.167+.56*pad*hash(tile));
    c+=gold*(edgeMask(uv,.005,2.)+.56*heat)+.36*ice*thin(ringD,.0012);
    return c;
}
vec4 mosaic(vec2 coord){
    vec2 g=floor(coord),f=fract(coord);
    float m=8.,l=8.;
    vec2 center=vec2(0.);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        vec2 u=vec2(i,j);
        vec2 st=u+.164+.677*vec2(hash(g+u),hash(g+u+.411));
        float d=length(st-f);
        if(d<m){l=m;m=d;center=g+st;}
        else l=min(l,d);
    }
    return vec4(center,l-m,m);
}
vec3 cathedral(){
    float size=37.;
    vec4 p=mosaic(uv*factor*size);
    vec2 v=p.xy/factor/size;
    vec4 g=F(v,2.22);
    float h=hash(p.xy);
    vec3 glass=mix(vec3(.028,.057,.256),vec3(.036,.452,.71),h);
    if(h<.18)glass=vec3(.335,.076,.51);
    if(hill(v,0)>.1)glass*=.29;
    vec3 radiance=mix(vec3(.976,.088,.042),vec3(1.18,.932,.253),sat(fireVal(g)+h-.41));
    glass=mix(glass,radiance,smoothstep(.24,.46,g.x));
    glass*=.686+.68*f2(screen*63.)+.45*pow(p.w,2.);
    float lead=1.-smoothstep(.056,.151,p.z);
    glass=mix(glass,vec3(.011,.004,.017),lead);
    float arch=length(fromHead*vec2(.94,1.));
    glass=mix(glass,gold,.74*max(thin(arch-lengthR*1.23,.005),thin(arch-lengthR*1.28,.002)));
    return glass;
}
vec3 illustration(){
    if(kind==28)return typecase();
    if(kind==29)return plasma();
    if(kind==30)return cutpaper();
    if(kind==37)return deco();
    if(kind==40)return manga();
    if(kind==41)return pcb();
    return cathedral();
}
