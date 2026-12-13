float alongRay=0.;

// Optical coefficients are in scene units. Shape space follows the rising vortex.
float smin(float a,float b,float k){
    float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;
}
vec2 sphereHit(vec3 ro, vec3 rd, float r){
    float b=dot(ro,rd), d=b*b+r*r-dot(ro,ro);
    return d<0.?vec2(1e4,-1e4):-b+vec2(-1,1)*sqrt(d);
}
float openCap=smoothstep(.8,7.5,time0);
float tall=mix(radius,(.368-.042*smoothstep(5.,16.,t))*radius+.19,openCap);
float rollT=.63*log(1.+time0)+.082*time0;
float stemR=(.57+1.51*age)*flare;
vec3 warp(vec3 p){
    vec4 a=noise4(p);
    return vec3(a.g,a.a,fb(p+3.34))-.5;
}
// Deform the radial section about its vortex core, carrying detail up and over the lip.
vec3 roll(vec3 p,float rho){
    vec2 q=vec2(rho-.641*radius,p.y-altitude+.02*radius);
    float a=(.32+.46*openCap)*rollT+.23*openCap*exp(-dot(q,q)*.12);
    vec2 u=rot(a)*q;
    vec2 dir=p.xz/max(.001,rho);
    vec3 r=vec3(dir*(u.x+radius*.641),u.y).xzy;
    return mix(p-vec3(0,altitude,0),r,smoothstep(.06,.62,rho/radius))*.96;
}
float capD(vec3 p,float rho){
    float y=p.y-altitude;
    float dent=.09*openCap*radius*smoothstep(.38,.96,rho/radius);
    float m=length(vec2(rho/radius,(y+dent)/tall));
    float over=length(vec2(rho-.69*radius,y+.135*radius))-(.32*radius);
    return mix((m-1.)*tall,smin((m-1.)*tall,over,.5),openCap);
}
float shaftD(vec3 p,float rho){
    float v=sat(p.y/max(altitude,.1));
    float w=stemR*(.88+.9*sq(2.*v-.85))+.62*exp(-max(p.y,0.));
    return max(rho-w,p.y-altitude);
}
float scaleF=clamp(.178*radius,.15,1.62);
vec3 ember(float a){
    // Black, charred red, orange, incandescent cream.
    vec3 c=vec3(.046,.002,.0004)*smoothstep(-.05,.18,a);
    c+=vec3(1.22,.064,.002)*pow(sat(a*1.7-.18),2.);
    c+=vec3(4.9,1.05,.045)*pow(sat((a-.33)*1.75),2.);
    c+=vec3(9.,5.25,1.32)*pow(sat((a-.64)*2.2),2.);
    c+=vec3(9.,10.,7.)*smoothstep(.87,1.35,a);
    return c;
}
// Sample the two flows independently at the turbulent shear layer.
vec4 field(vec3 q,float rad){
    vec3 w=warp(q*.64+vec3(.092*rollT,.05*rollT,0));
    vec3 u=q+.81*w;
    vec4 n=noise4(u*.74);
    vec4 m=noise4(u*1.86-vec3(0,.29*rollT,.086*rollT));
    vec3 b=u+.158*warp(u*2.46);
    vec4 k=noise4(b*5.74);
    vec4 l=noise4(b*17.7+1.72);
    float bubble=(n.b-.46)*1.54+(m.b-.45)*1.04;
    float fine=(k.b-.43)*.415+(l.b-.43)*.175+(l.a-.5)*.095;
    float detail=bubble+fine+1.3*(n.g-.5)+.51*(m.g-.5)+.22*(k.a-.5);
    float te=(m.g-.5)*.83+(n.a-.5)*.87+(k.g-.5)*.45+(k.a-.5)*.32+
        (l.g-.5)*.31-.20*bubble+.21*(l.b-.46);
    return vec4(detail,te,.48+1.4*(m.b-.4)+1.37*(k.b-.45)+1.12*(l.b-.45),k.g);
}
vec4 surf(vec3 p,float rho,float cap){
    vec4 f=vec4(0.);
    if(cap>.0)f=field(roll(p,rho)/scaleF+vec3(1.7,3.8,1.25),rho);
    if(cap<1.){
        vec3 ps=p*vec3(1.,.81,1.);
        ps.y-=rollT*4.1;
        ps.x+=.21*sin(ps.y+.7*rollT);
        ps.xz=rot(p.y*.18+rollT*.48)*ps.xz;
        f=mix(field(ps/scaleF*1.37,rho),f,cap);
    }
    return f;
}
float shadeD(vec3 p){
    float r=length(p.xz);
    float a=capD(p,r), b=shaftD(p,r);
    float cap=smoothstep(-1.55,1.55,b-a);
    float d=smin(a,b,1.47*openCap+.065);
    if(abs(d)>1.57*scaleF)return d/scaleF;
    return d/scaleF-surf(p,r,cap).x;
}
vec4 flame(vec3 p,float rho,float dc,float ds,float farStep){
    float cap=smoothstep(-1.55,1.55,ds-dc);
    vec4 n=surf(p,rho,cap);
    float sd=smin(dc,ds,1.47*openCap+.065);
    float d=sd/scaleF-n.x;
    if(d>.061) return vec4(0.);
    float den=smoothstep(.06,-.20,d);
    float v=(p.y-altitude)/tall;
    float st=sat(p.y/max(altitude,.15));
    float deep=sat(-sd/scaleF*.83);
    float hotSpot=.51*bell((rho/radius-.61)*2.51)*bell((v+.404)*2.7);
    float temp=.28+.055*smoothstep(6.,14.,time0)+.31*exp(-.155*time0)+.69*exp(-.93*time0);
    temp+=hotSpot-.18*max(v,0.)+.19*deep-.29*age;
    float core=(.245+.18*st+.73*bell(p.y/1.31))*(1.-.62*age);
    temp=mix(core,temp,cap);
    temp+=1.19*n.y+.43*sat(-d)-.19*age;
    temp+=.068*bell((v+.26)*4.7)+.21*bell((v+.88)*5.1)*sat(.29-.7*n.x);
    // Transmittance along two short secondary rays, sky fill and hot underlight.
    vec3 top=scaleF*normalize(vec3(-.24,1.,.15));
    vec3 bot=scaleF*normalize(vec3(-p.x*.48,-4.,-p.z*.27));
    float sky0=shadeD(p+top*.122)-d;
    float sky1=shadeD(p+top*.39);
    float sky2=shadeD(p+top*.94);
    float sky=sat(.38+sky0*1.71)*sat(.74+sky1*1.4)*sat(.83+sky2*.94);
    float underneath=shadeD(p+bot*.17)-d;
    float shortLight=shadeD(p+bot*.47);
    float longLight=shadeD(p+bot*.91);
    float light=sat(.47+underneath*1.6)*sat(.61+shortLight*1.23)*sat(.71+longLight*1.1);
    float under=1.-smoothstep(-.64,.28,v);
    float rough=.64+.60*sat(n.z);
    vec3 soot=vec3(.005,.005,.007)+vec3(.084,.092,.114)*sky*rough;
    soot+=vec3(.181,.035,.003)*light*(.31+1.24*under)*rough;
    soot+=vec3(.025,.006,.001)*rough*(.35+sky+under);
    vec3 radiance=soot+ember(temp)*(.91+.31*rough);
    radiance+=vec3(2.65,1.48,.59)*flash;
    den*=mix(5.2,9.7,sat(1.-temp))/sqrt(scaleF);
    return vec4(radiance,den);
}
vec4 column(vec3 ro,vec3 rd,float end){
    vec2 ball=sphereHit(ro-vec3(0,altitude,0),rd,radius+1.6*scaleF);
    vec2 spine=sphereHit(ro-vec3(0,altitude*.45,0),rd,altitude*.52+2.7);
    vec2 hit=vec2(min(ball.x,spine.x),max(ball.y,spine.y));
    vec4 sum=vec4(0,0,0,1);
    float stepSize=.066*quality*max(.33,sqrt(scaleF));
    float z=max(hit.x,.1)+jitter()*stepSize;
    for(int i=0;i<440;i++){
        if(z>=min(hit.y,end)||sum.a<.006)break;
        vec3 p=ro+rd*z;
        float rho=length(p.xz);
        float a=capD(p,rho), b=shaftD(p,rho);
        float sd=min(a,b);
        if(sd>1.29*scaleF+.22){
            z+=max(stepSize, .72*(sd-scaleF));
            continue;
        }
        float dz=stepSize*(.85+min(.96,max(0.,sd/scaleF-.19)));
        vec4 mat=flame(p,rho,a,b,dz);
        float alpha=1.-exp(-dz*mat.a);
        alongRay+=sum.a*alpha*z; sum.rgb+=sum.a*alpha*mat.rgb;
        sum.a*=1.-alpha;
        z+=dz;
    }
    return sum;
}
// Low dust swept out across the bay, with a leading bank and a trailing turbulent skirt.
vec4 dust(vec3 ro,vec3 rd,float end){
    vec4 sum=vec4(0,0,0,1);
    float span=shock;
    float amp=.59*flare+1.08*age;
    float start=max(0.,cam-span-4.);
    float stop=min(cam+span+1.,end);
    if(rd.y>0.)stop=min(stop,(3.6*amp-eye)/rd.y);
    if(stop<=start)return sum;
    float z=start+.17*quality*jitter();
    for(int i=0;i<247;i++){
        if(z>=stop||sum.a<.018)break;
        vec3 p=ro+rd*z;float rho=length(p.xz);
        float front=rho-span;
        float dz=max(.15*max(.98,quality),.6*max(0.,front-1.2));
        if(front<1.6){
            float h=amp*(.47+.76*bell(front/1.82)+.51*bell(rho/(radius+.2)));
            vec3 v=vec3(p.x,p.y*.97,p.z);
            v.xz-=.61*span*p.xz/max(rho,.1);
            v.y-=time0*.32;
            vec4 s=noise4(v*.71);
            vec4 k=noise4(v*1.52+1.4*(s.g-.5));
            float n=(s.g-.5)*1.25+(s.b-.42)*.87+(k.b-.43)*.53+
                (k.g-.5)*.43+(fb(v*6.7)-.5)*.24;
            float a=(p.y-h)/max(.27,amp)-n;
            float m=smoothstep(.21,-.24,a)*smoothstep(.76,-.71,front-1.22*n);
            m*=.83+.31*smoothstep(-2.,-.1,front);
            float light=sat(.64+(s.g-.5)*1.8+(k.b-.51)*.92+(p.y-h)*.6);
            float back=exp(-rho*.153);
            vec3 c=vec3(.026,.035,.049)*(.09+light);
            c+=hot*vec3(1.,.21,.031)*(.024+back*1.94)*(.13+2.75*light*light);
            c+=vec3(1.,.72,.45)*flash;
            float alpha=1.-exp(-dz*1.24*m);
            sum.rgb+=sum.a*alpha*c;
            sum.a*=1.-alpha;
        }
        z+=dz;
    }
    return sum;
}
