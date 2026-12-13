#version 430
#include common.glsl
uniform sampler2D photo;

vec3 curve(vec3 c){
    c=max(vec3(0.),c);
    return clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
}
vec3 ash(vec2 p){
    bool macro=false;
    bool room=sec>=23.51;
    float amt=room?smoothstep(23.52,23.99,sec):smoothstep(16.75,18.93,sec);
    if(amt<=0.)return vec3(0.);
    vec3 c=vec3(0);
    float age=room?max(0.,sec-23.5):sec-16.75;
    float hit=room?exp(-age*1.15):0.;
    for(int j=0;j<6;j++){
        float l=float(j)/5.;
        float speed=.067+.34*l*l;
        vec2 dir=macro?vec2(-1.23,.36):room?vec2(-.59,-.43):vec2(.18,.37);
        dir.x+=.45*sin(float(j)*2.4+.41*sec);
        vec2 q=p-age*speed*dir;
        q+=.011*vec2(sin(8.*q.y+1.7*sec),cos(7.*q.x+sec));
        q+=hit*vec2(-.94,.26)*l;
        float freq=(11.-6.*l);
        q=q*freq+float(j)*17.04;
        vec2 id=floor(q);
        float k=hash(id);
        if(k<.46+.41*l)continue;
        vec2 dx=fract(q)-.21-.58*vec2(hash(id+7.43),hash(id-81.));
        float z=(.006+.012*l*l)*(.52+.62*hash(id-.36));
        dx=rot(-atan(dir.y,dir.x))*dx;
        dx.x/=(1.8+hit*10.+float(macro)*1.7);
        float glow=.34*bell(length(dx)/(.032+.039*l));
        float energy=(.65+.35*sin(k*291.+sec*6.4))*(.37+1.9*k);
        vec3 tint=mix(vec3(.102,.103,.118),vec3(2.95,.396,.033),smoothstep(.63,.94,hash(id+3.17)));
        c+=tint*(bell(length(dx)/z)+glow*.092)*energy*(1.-l*.53);
    }
    return c*amt;
}
void main(){
    float hit=sec-23.5;
    float slam=hit<0.?0.:exp(-hit*2.59);
    float tail=hit<0.?0.:exp(-hit*.9);
    vec2 n=vec2(sin(sec*87.)+cos(sec*52.9)*.52,cos(sec*102.)+.35*sin(sec*44.55));
    bool macro=false;
    float sh=.00047*level+.0011*smoothstep(20.,23.49,sec)+.033*slam+.006*tail;
    sh*=sec<23.5?1.:max(.26,tail);
    vec2 p=(uv-.5)*vec2(aspect,1.);
    float angle=(macro?mix(-.083,.052,(sec-10.625)/3.125):0.)+.0017*sin(sec*1.6);
    angle+=slam*.040*sin(hit*43.);
    float bulge=dot(p,p);
    p=rot(angle)*p*(.997-.004*bulge-(macro?.131:0.)-.12*slam-.017*tail);
    vec2 g=(p+n*sh)/vec2(aspect,1.)+.5;
    vec2 chroma=vec2(.00048,.00072)*p*(bulge+slam*6.);
    float blur=slam*2.73+(.61+.31*sin(3.*sec))*tail;
    vec3 c=vec3(textureLod(photo,g+chroma,blur).r,textureLod(photo,g,blur).g,textureLod(photo,g-chroma,blur).b);
    vec3 bloom=vec3(0);
    for(int j=0;j<5;j++){
        float lod=2.17+1.56*float(j)+log2(res.x/1200.);
        vec2 r=exp2(lod)/res;
        for(int i=0;i<6;i++){
            vec2 dir=rot(float(i)*1.0472)*vec2(1.,0.);
            bloom+=textureLod(photo,g+dir*r,lod).rgb*.2/6.;
        }
    }
    // Horizontal diffusion and lens ghost at the brightest point of the flash.
    vec3 streak=vec3(0);
    for(int i=-8;i<=8;i++){
        float dx=float(i)/8.;
        vec3 v=textureLod(photo,g+vec2(.23*dx*abs(dx),0.),log2(res.x/203.)+abs(dx)*1.8).rgb;
        streak+=max(vec3(0),v-vec3(.72))*(1.-abs(dx)*.72);
    }
    c+=bloom*.121+streak*vec3(.0036,.0035,.0032);
    vec2 lightPos=vec2((center-.5)*aspect,horizon-.5+(altitude-eye)/cam/slope);
    vec2 offset=p-lightPos;
    float glow=level*exp(-time0*1.86);
    c+=vec3(1.,.406,.13)*glow*(.27*exp(-abs(offset.y)*19.)+2.1*exp(-abs(offset.y)*286.))*exp(-.69*abs(offset.x));
    float ghost=bell((length(p+.64*lightPos)-.129)*32.)+bell(length(p+.91*lightPos)*12.)+.32*bell(length(p+.26*lightPos)*7.);
    c+=vec3(.078,.13,.19)*glow*ghost*.43;
    c+=flash*.108*vec3(1.,.75,.41)+slam*.083*vec3(1.,.39,.14);
    c+=ash(p);
    c*=1.-.33*bulge;
    c=curve(max(vec3(0.),c-vec3(.0038,.0038,.0026))*vec3(1.04,1.046,1.145)*.747);
    c=pow(c,vec3(.456));
    c+=vec3(.011,.017,.027)*exp(-3.*c.r);
    float grain0=hash(gl_FragCoord.xy+floor(sec*24.)*vec2(.72,.54));
    c+=.026*(grain0-.5);
    c*=smoothstep(25.94,25.18,sec);
    frag=vec4(c,1.);
}
