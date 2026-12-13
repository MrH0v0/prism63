#version 430
#include common.glsl
#include blackhole/universe.glsl
layout(location=1) out vec4 gbuf;
uniform sampler2D sky,bending,stream;
vec2 q=(uv-vec2(center,horizon))*vec2(2.,1.);
vec2 plane=rot(-roll)*q;
float d=length(q);
float b=d/B;
float tiny=1./res.y;
float Y(vec3 c){return dot(c,vec3(.239,.667,.094));}
float field(float phi, float idx){
    float halfStep=.5/float(textureSize(bending,0).y);
    return textureLod(bending,vec2(idx,mix(halfStep,1.-halfStep,phi/(3.*pi))),0.).r;
}
vec3 belt(float r,float az,int layer){
    // Differential rotation shears compact eddies into long streaks.
    float u=log(r);

    float clock0=sec*.76+2.*smoothstep(16.,25.,sec);
    float turn=az-clock0*1.34*pow(r,-.82)-u*4.;
    float det=sec*.159;
    vec2 p=pole(az-sec*.47-1.8*u);
    vec2 m=pole(turn);
    float t1=fb(vec3(3.1*p,u*6.8-det));
    float t2=fb(vec3(5.7*m,u*9.3-4.7*t1-.3*sec));
    float radial=u+.048*(t1-.46)+.068*(t2-.51)+.014*sin(az*7.-3.*sec+u*20.);
    float swirl=fb(vec3(2.4*p,radial*48.+.258*sec));
    float a=fb(vec3(3.6*p,radial*141.+1.6*swirl+sec*.55));
    float l=fb(vec3(5.2*m,u*28.+.68*sec));
    float lace=fb(vec3(p*5.61,radial*362.+.67*a+1.25*sec));
    float s=fb(vec3(m*12.62,radial*110.2+sec*.39+swirl*2.5));
    float clump=.38*swirl+.21*a+.18*lace+.23*s;
    float broad=.48*t1+.32*t2+.20*l;
    float cloudiness=pow(clamp(.125+.93*clump+.73*broad,0.,2.),4.44);
    float hotLine=pow(max(0.,a*1.42-.47),4.)*.435+pow(max(0.,lace*1.31-.36),8.)*.46;
    float current=.73+.27*cos(u*33.+2.2*t1+3.3*l-.73*sec);
    float radialFlux=(cloudiness*current+.211*hotLine+.038)*smoothstep(.985,1.26,r)
            *exp(-.906*(r-1.26))*(1.-smoothstep(4.1,6.9,r));
    float dop=pow(1.+.43*cos(az)*sqrt(1./r),-2.08);
    float afterglow=.00041+.264*smoothstep(25.49,27.18,sec);
    float light=(1.78+1.35*take+1.46*windup)*(afterglow+.996*alive)+7.2*blastWave;
    float eu=exp(-.97*max(0.,r-1.18));
    float blue=smoothstep(.6,1.5,clump+.86*broad)*smoothstep(.0,.91,eu)*windup;
    float copper=sat(.031+.49*eu+.43*clump+.27*(dop-.86)+.25*blastWave);
    vec3 tint=mix(vec3(.62,.028,.002),vec3(1.45,.376,.047),smoothstep(.13,.69,copper));
    tint=mix(tint,vec3(1.35,1.07,.726),smoothstep(.57,1.34,copper));
    tint=mix(tint,vec3(.37,.761,1.44),blue*.53);
    float wave=bell((r-1.-4.1*(sec-24.94))*2.5);
    float factor=layer==0?1.:layer==1?.64:.32;
    tint=mix(tint,tint*vec3(.89,.4,.3),smoothstep(25.,26.9,sec));
    return tint*radialFlux*dop*light*factor*(1.+3.*wave);
}
vec3 sphere(out float coverage){
    vec2 r=pole(starA);
    vec2 a=vec2(-r.y,r.x);
    vec2 delta=q-sun;
    float twist=smoothstep(4.,15.7,sec);
    float bend=smoothstep(8.,19.4,sec);
    float phi=atan(dot(q,a),dot(q,r));
    vec2 spherep=vec2(dot(delta,r),dot(delta,a));
    spherep=mix(spherep,vec2(d-orbitR,phi*orbitR),bend);
    float angle=mix(-.29,-1.42,twist);
    vec2 v=rot(-angle)*spherep/max(.0005,starSize);
    float stretch=1.+.81*shear+1.13*windup+3.36*sink;
    v*=vec2(1./stretch,sqrt(stretch));
    v.y+=.141*(1.-bend)*take*v.x*v.x;
    v.y*=1.+take*.275*max(0.,-v.x);
    v+=.041*shear*var3(vec3(v*5.3,.7*sec)).xy;
    float dist=length(v);
    coverage=0.;
    if(dist>3.2 || alive<.0001)return vec3(0.);
    vec2 dir=normalize(v+.00001);
    vec3 n=normalize(vec3(v,sqrt(max(.0001,1.-dist*dist))));
    n.xz=rot(-sec*.37)*n.xz;
    n.xy=rot(.079*sec)*n.xy;
    vec3 u=4.6*n+.93*var3(n*4.6+.17*sec);
    u+=.67*var3(u*2.14-.074*sec);
    float bright=cloud(u+.14*sec);
    float temp=cloud(u*4.33);
    float spic=fb(u*9.37+.072*sec);
    float cells=fb(u*18.9);
    float ridges=bell((.53-temp+.17*(spic-.5))*19.);
    float heat=sat(bright*.86+temp*.61+spic*.29+cells*.21-.56);
    float limb=fb(vec3(dir*16.5,sec*.71));
    float surface=1.-smoothstep(.983,1.01,dist-(limb-.47)*.037);
    float facing=.42+.59*sqrt(max(0.,1.-dist*dist));
    vec3 hot=mix(vec3(.013,.116,.675),vec3(.115,.614,1.83),smoothstep(.12,.53,heat));
    hot=mix(hot,vec3(1.07,1.37,1.58),smoothstep(.43,.83,heat));
    hot*=facing*(1.+take*.32)*(.232+2.69*heat+10.52*pow(heat,4.3)+.94*ridges);
    float y=dist-1.;
    vec3 p=vec3(dir*(6.1+1.6*y),y*5.71-sec*.469);
    p+=1.17*var3(p*1.6);
    float smoke=cloud(p);
    float fil=cloud(vec3(dir*33.3,8.7*y-sec*.67)+1.6*p);
    float spur=fb(vec3(dir*91.,y*6.2-sec*1.31));
    float t=pow(sat(.08+.76*smoke+.29*fil+.23*spur),5.);
    vec3 cap=vec3(.087,.391,1.44)*(exp(-abs(y)*14.)*(.89+3.46*fil)
                +exp(-max(y,0.)*(11.8-7.6*smoke))*t*4.3*(1.-surface));
    cap+=vec3(.15,.39,1.28)*bell(abs(y)*2.7)*t*.49;
    float van=(1.-smoothstep(2.,3.19,dist))*alive;
    coverage=surface*van;
    hot=mix(hot,vec3(1.8,.424,.19)*hot.b, .35*sink);

    float weft=fb(vec3(dir*23.,y*6.1+sec*.21));
    float fray=bell((dist-1.-.133*(smoke-.49))*23.)*pow(sat(.14+weft),4.6);
    cap+=vec3(.04,.27,1.74)*fray;
    cap+=vec3(.17,.55,1.28)*shear*exp(-abs(y)*6.)*spur;
    return (hot*surface+cap)*van;
}
void main(){
    vec2 axis=plane/max(d,.00001);
    float idx=clamp(log(max(.01,b))/7.5+.5,.0,1.);
    float halfStep=.5/float(textureSize(bending,0).x);
    idx=mix(halfStep,1.-halfStep,idx);
    float sweep=textureLod(bending,vec2(idx,.5),0.).g;
    // A light ray lies in the plane through its impact vector and the observer.
    float phi=atan(incl,-axis.y*sqrt(1.-incl*incl));
    float diskAngle=atan(-cos(phi),axis.x*sin(phi));
    float capture=smoothstep(.996,1.006,b);
    vec2 bent=(q/max(d,.0001))*(d-.536*sin(sweep)-.234*(1.-cos(sweep)));
    vec2 bg=rot(-.073+.0048*sec)*bent*vec2(.375,.746)+vec2(.496+.021*cos(.18*sec),.52+.015*sin(.3*sec));
    vec3 fieldLight=textureLod(sky,clamp(bg,.002,.998),0.).rgb;
    vec3 color=fieldLight*(.13+.29*smoothstep(340.,1190.,res.y)+.16*afm)*capture;
    vec3 energy=vec3(0.);
    float occ=0.;
    for(int j=0;j<3;j++){
        float u=field(phi+float(j)*pi,idx);
        float r=.38490018/max(.000001,u);
        if(r>1.0&&r<6.95){
            vec3 add=belt(r,diskAngle+pi*float(j),j);
            energy+=add*(1.-occ);
            occ+=smoothstep(.01,.91,Y(add))*(1.-occ)*.82;
        }
    }
    color*=1.-occ;
    float ring=(b-1.)*B;
    float limb=pow(.47+.53*(.5-.5*axis.x),2.34);
    float thin=bell(ring/max(.00093,.91*tiny));
    float iris=bell((ring-.0017)/.0047);
    vec3 photon=vec3(1.94,1.22,.62)*thin*(.39+2.45*limb+.48*blastWave)+vec3(1.16,.31,.042)*iris*.427;
    photon+=vec3(.19,.071,.036)*bell(abs(ring)*44.)*limb;
    vec3 gas=textureLod(stream,uv,0.).rgb+.41*textureLod(stream,uv,2.18).rgb+.23*textureLod(stream,uv,4.).rgb;
    float cov=0.;
    vec3 star=sphere(cov);
    float window=smoothstep(.99,1.018,b);
    float opening=smoothstep(24.83,25.4,sec)*(1.-smoothstep(25.7,27.1,sec));
    photon*=1.-.49*opening;
    float hotphase=bell((b-1.035)*26.)*(.24+.76*pow(.5+.5*cos(starA-atan(q.y,q.x)),7.));
    photon+=vec3(.25,.79,2.42)*hotphase*smoothstep(23.56,24.81,sec)*(1.-smoothstep(25.02,25.28,sec))*2.7;
    float jetW=.00087+.015*abs(plane.y);
    float jet=exp(-abs(plane.x)/jetW)*exp(-abs(plane.y)*2.32);
    vec3 eject=vec3(.18,.5,1.3)*jet*(.186+1.93*blastWave)*smoothstep(23.6,25.1,sec)*(1.-smoothstep(25.5,28.27,sec))*window;
    float motion=atan(q.y,q.x)-starA;
    float wake=pow(.5+.5*cos(motion),4.)*bell((d-orbitR)/(.082+.51*starSize))*windup*alive;
    energy*=1.-.805*wake;
    energy+=vec3(.006,.124,.413)*wake*window;
    color+=energy+photon+eject;
    color=color*(1.-cov*window)+((1.-.88*cov)*gas+star)*window;
    float l=Y(energy+photon+eject);
    float core=Y(gas+star)*window;
    float fieldMask=sat((1.-exp(-2.34*l))+.32*sqrt(l));
    float matter=sat(cov+.67*sqrt(core)) * window;
    gbuf=vec4(max(matter,fieldMask),sat(.54*log(1.+5.*(core+l))),sat(.48*fieldMask+.36*sqrt(l)+matter),sat(.21*l+1.14*core));
    frag=vec4(max(color,vec3(0.)),1.);
}
