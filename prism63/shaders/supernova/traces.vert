#version 430
#include common.glsl
#include supernova/matter.glsl
uniform float blast,pinch;
out vec3 intensity;
out vec2 strip;
const vec2 quad[6]=vec2[6](vec2(0,-1),vec2(1,-1),vec2(1,1),vec2(1,1),vec2(0,1),vec2(0,-1));
vec2 corona(float u,float arc,vec3 rnd,vec3 group){
    float h=(.082+.243*pow(group.y,2.2))*(.8+.2*sin(group.x*31.+sec*1.43));
    float twist=u*3.4+4.16*group.y;
    float start=group.x*6.28318+sec*.046-.13;
    float a=start-(.045+.21*group.z)*cos(3.14159*u)+.021*(rnd.z-.5)*cos(12.*u+.86*sec);
    float d=sin(pi*u)*(h*(.68+.47*rnd.y)+.014*sin(14.*u+sec*3.+group.x*3.)+.019*sin(twist*3.8+rnd.x*3.6+sec*1.77));
    vec2 v=vec2(cos(a),sin(a))*(.985+d);
    v+=distort(vec3(v*16.,1.4*group.z+sec*.72)).xy*.022;
    return v;
}
void main(){
    vec2 corner=quad[gl_VertexID%6];
    int id=gl_VertexID/6;
    float size=radius/(cam*slope);
    vec2 pos;
    if(blast<.5){
        int tid=id/72;
        float arc=float(tid/47),j=float(tid);
        vec3 rnd=vec3(hash(j+.847),hash(j+.53),hash(j+1.564));
        vec3 group=vec3(hash(arc+2.5),hash(arc+3.6),hash(arc+11.42));
        float u=(float(id%72)+corner.x)/72.;
        vec2 p=corona(u,arc,rnd,group);
        vec2 tan0=normalize(corona(u+.004,arc,rnd,group)-p+1.e-7);
        float w=(.00072+.00234*rnd.z*rnd.z)*size/.29;
        pos=p*size+vec2(-tan0.y,tan0.x)*corner.y*w;
        float l=.18+.88*pow(.5+.5*cos(rnd.z*12.+13.23*u-sec*4.),3.);
        l*=(.1+.9*rnd.x*rnd.x)*smoothstep(.96,1.03,length(p));
        intensity=mix(vec3(1.,.18,.004),vec3(.156,.33,1.),pinch)*l*(1.-pinch)*.478;
        strip=vec2(.72,corner.y);
    }else{
        float j=float(id);
        float a=hash(j+.112),b=hash(j+1.97),c=hash(j+21.34),d=hash(j+10.18);
        float peak=exp(-t*1.1);
        float which=floor(j/115.);
        float angle=6.28318*hash(which+5.874)+(.033+.071*a)*(b-.5);
        if(a>.725)angle=a*26.4;
        vec2 radial=vec2(cos(angle),sin(angle));
        float speed=.32+1.61*d*d;
        float life=t*(.51+.32*c)+a;
        float born=fract(life);
        float energy=smoothstep(.0,.2,born)*(1.-smoothstep(.61,1.,born));
        float ext=1.04+fb(vec3(radial*2.,.96))*.52;
        float tip=mix(.31+1.53*born,1.17+speed*.64*c,.47);
        float radius0=tip*size*ext;
        float streak=(.00065+.051*pow(a,7.))*(.25+peak*2.21+.52*exp(-t*.21));
        vec2 n=vec2(-radial.y,radial.x);
        float w=(.00042+.00085*pow(c,14.));
        vec2 p=radial*(radius0-(1.-corner.x)*streak)+n*corner.y*w;
        p=rot(tilt())*(p*vec2(1.176,.779));
        pos=p;
        vec3 tint=mix(vec3(1.,.253,.049),vec3(.117,.451,1.),smoothstep(.46,.67,c));
        float k=.008+.119*pow(b,9.);
        float gate=(.2+3.*peak+1.1*exp(-t*.28)+.83*bell((t-21.62)*1.28));
        intensity=tint*k*energy*gate*(.42+.67*sat(tip-1.));
        strip=corner;
    }
    gl_Position=vec4(pos*vec2(1.,2.)+vec2(center,horizon)*2.-1.,.0,1.);
}
