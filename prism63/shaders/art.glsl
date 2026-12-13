#version 430
#include common.glsl
uniform sampler2D field,lightMap,glyphs,equations,characters,meshMap,paintMap,paperMap;
uniform int kind,frameIndex;
uniform float beat;
const vec3 black=vec3(.009,.015,.036);
const vec3 cream=vec3(1.,.947,.787);
const vec3 orange=vec3(1.,.252,.054);
const vec3 ice=vec3(.256,.84,.992);
vec2 factor=vec2(aspect,1.);
vec2 base=vec2(center,horizon-eye/cam/slope);
vec2 head=base+vec2(0.,H/(cam*slope));
vec2 fromHead=(uv-head)*factor;
vec2 fromBase=(uv-base)*factor;
vec2 screen=(uv-.5)*factor;
float pixel=1./res.y;
float ratio=log2(res.y/1060.);
float lengthR=R/(cam*slope);
#ifdef SPACE_SCENE
float ground=-1.33;
#else
float ground=base.y-.027;
#endif
float angle=atan(fromHead.y,fromHead.x);
#ifdef BLACKHOLE
float ringD=length(fromBase)-lengthR;
#elif defined(SPACE_SCENE)
float ringD=length(fromBase)-lengthR*1.21;
#else
float ringD=length(fromBase)-shock*1.28/cam/slope;
#endif
float fracNoise=textureLod(grain,gl_FragCoord.xy/1024.,0.).g;
float grey(vec3 x){return dot(x,vec3(.272,.635,.093));}
float thin(float z,float w){return 1.-smoothstep(max(0.,w-pixel),w+pixel,abs(z));}
float line(float x){float d=abs(fract(x+.5)-.5);return 1.-smoothstep(0.,max(.0001,fwidth(x)),d);}
float grating(vec2 p){return max(line(p.x),line(p.y));}
vec4 F(vec2 p,float scale){return textureLod(field,p,max(.0,scale+ratio));}
vec4 L(vec2 p,float scale){return textureLod(lightMap,p,max(.0,scale+ratio));}
float fireVal(vec4 f){return dot(f.xyz,vec3(.15,.64,.22));}
float lum(vec2 p){return sat(log(1.+L(p,2.).r)*.72);}
float slopeNoise(float a){
    return f2(vec2(a,.2))-.5;
}
#ifdef SPACE_SCENE
float mountains(vec2 p,int j){return -2.;}
float hill(vec2 p,int j){return 0.;}
float cityHeight(float x){return -3.;}
#else
float mountains(vec2 p,int j){
    float x=(p.x-.5)*2.;
    float r=smoothstep(.18,.98,abs(x));
    float fj=float(j);
    return ground+.027-.026*fj+(.12+.23*r)*(.25+.31*r+.82*slopeNoise(x*7.24+37.4*fj-3.*yaw))*(1.-.13*fj);
}
float hill(vec2 p,int j){
    return smoothstep(.001,-.001,p.y-mountains(p,j));
}
float cityHeight(float x){
    float k=floor(x*234.);
    float shape=.012+.045*pow(hash(k),4.)+.015*hash(floor(x*80.));
    return ground+shape;
}
#endif
float cloudlets(vec2 p){
    vec2 q=vec2(p.x*4.,p.y*13.)-.097*vec2(sec,0.);
    return .57*f2(q)+.43*f2(q*2.6+.85*f2(q));
}
float fleck(vec2 p, float cells,float threshold){
    vec2 q=p*cells;
    vec2 j=floor(q);
    float h=hash(j);
    vec2 d=fract(q)-.27-.46*vec2(hash(j+1.77),hash(j-4.23));
    return smoothstep(threshold,1.,h)*bell(length(d)*11.);
}
float dustbit(vec2 p,float a){
    vec2 q=p*factor-(p-head)*min(1.,beat)*.16;
    return fleck(q-vec2(.016,.096)*sec,38.,a)+fleck(q+vec2(.063,-.174)*sec,22.,a+.03);
}
float ellipse(vec2 p,float h,float w,float ht,float width){
    float d=length((p-vec2(0.,h))/vec2(w,ht));
    return thin((d-1.)*ht,width);
}
float aureole(vec2 p){
#ifdef BLACKHOLE
    return 0.;
#else
    float start=smoothstep(2.1,3.86,t);
#ifdef SPACE_SCENE
    float w=lengthR*1.42;
    p=rot(-.265-.057*sin(.27*t))*p;
#else
    float w=lengthR*(1.14+.60*smoothstep(3.,11.8,t));
#endif
    float ht=w*(.12+.135*smoothstep(3.,10.,t));
    return start*ellipse(p,lengthR*(.035+.078*smoothstep(6.,12.,t)),w,ht,.0024);
#endif
}
float groundGrid(vec2 p,float warp){
#ifdef SPACE_SCENE
    return 0.;
#else
    float d=horizon-p.y;
    if(d<.001)return 0.;
    float z=eye/(slope*d);
    vec2 wp=vec2((p.x-.5)*z*aspect*slope,z-cam);
    float r=length(wp);
    float wave=exp(-sq((r-shock)*.49))*warp;
    vec2 grid=wp*.56;
    grid.y+=wave*1.86;
    return grating(grid)*smoothstep(.014,.147,d)*(.68+.81*wave);
#endif
}
