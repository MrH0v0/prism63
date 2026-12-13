#version 430
#include common.glsl
#ifdef SPACE_SCENE
#include supernova/matter.glsl
#else
#include fire.glsl
#endif
uniform int kind;
uniform ivec2 divs;
out vec3 xyz;
out vec3 bar;
out vec4 tint;
out vec2 coord;
flat out float seed;
uvec3 jumble(uvec3 v){
    v=v*1664525u+1013904223u;
    v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16;
    v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;
    return v;
}
vec3 numbers(int id){return vec3(jumble(uvec3(id,id+3277,id-453)))*(1./4294967296.);}
#ifdef BLACKHOLE
#include blackhole/universe.glsl
#include blackhole/geometry.glsl
#elif defined(SPACE_SCENE)
float rollT=.5*sin(t*.624)+.26*t;
float openCap=.0;
float scaleF=.28*radius;
float tall=.89*radius;
vec3 warp(vec3 p){return distort(p+vec3(.0,.052*t,0.));}
float shadeD(vec3 pos){
    vec3 p=shellPoint(pos/radius);
    float d=length(p);return d-lobes(normalize(p+1.e-6));
}
vec3 gridPoint(vec2 c,bool stem){
    float a=c.x*2.*pi+.037*t;
    float b=(c.y-.5)*pi;
    vec3 n=vec3(cos(a)*cos(b),sin(b),sin(a)*cos(b));
    float env=lobes(n);
    float r=env+.068*sin(10.*a+6.*b-1.39*t)*cos(b)+.026*cos(39.*b+.86*t);
    r+=.22*(fb(n*6.78+.049*t)-.5);
    if(stem)r*=.674;
    return radius*viewShell(n*r);
}
#else
vec3 gridPoint(vec2 c,bool stem){
    float a=c.x*2.*pi;
    float b=(c.y-.5)*pi;
    vec2 radial=vec2(cos(a),sin(a));
    float v=(a+2.0*t)*5.;
    float y=altitude+sin(b)*tall-radius*.046*openCap;
    float rho=radius*cos(b);
    vec3 n=normalize(vec3(radial*.652*cos(b),sin(b)).xzy);
    if(stem){
        y=c.y*altitude;
        rho=stemR*(.88+.9*sq(2.*c.y-.85))+.62*exp(-y);
        n=vec3(radial,0.).xzy;
    }
    vec3 p=vec3(radial*rho,y).xzy;
    float f=0.,h=0.;
    for(int j=0;j<4;j++){
        vec3 q=p+n*h;
        float r=length(q.xz);
        float d=stem?shaftD(q,r):capD(q,r);
        vec4 flow=surf(q,r,stem?0.:1.);
        f=d-scaleF*flow.x*.83;
        h=clamp(h-f*.49,-1.27*scaleF,1.17*scaleF);
    }
    return p+n*h;
}
#endif
const ivec2 corners[6]=ivec2[6](ivec2(0),ivec2(1,0),ivec2(1),ivec2(1),ivec2(0,1),ivec2(0));
