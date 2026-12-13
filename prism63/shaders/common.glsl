in vec2 uv;
layout(location=0) out vec4 frag;
uniform sampler3D tex;
uniform sampler2D grain;
uniform float sec, t, slope, cam, eye, yaw, aspect, center, horizon, flash, level, quality, aperture;
uniform vec2 res;
const float pi=3.141592654;
float sat(float x){ return clamp(x,0.,1.); }
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
float hash(float x){
    vec3 p=fract(vec3(x)*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973)); q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
mat2 rot(float a){ float s=sin(a),c=cos(a);return mat2(c,s,-s,c); }
float n2(vec2 p){
    vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
    return textureLod(grain,(i+f+.5)/1024.,0.).r;
}
float f2(vec2 p){
    float n=0.; float a=.5;
    for(int i=0;i<7;i++){
        n+=a*n2(p);p=mat2(1.6,-1.2,1.2,1.6)*p+16.36;a*=.507;
    }
    return n;
}
vec4 noise4(vec3 p){return textureLod(tex,p*.125,0.);}
float fb(vec3 p){return noise4(p).g;}
float curl(vec3 p){return noise4(p).b;}
float jitter(){return fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))+sec*.71));}
vec2 view(vec2 p){return (p-vec2(center,horizon))*vec2(aspect,1.)*slope;}
vec3 ray(vec2 p){vec3 v=normalize(vec3(view(p),-1.));v.xz=rot(yaw)*v.xz;return v;}
vec3 origin(){return vec3(-cam*sin(yaw),eye,cam*cos(yaw));}
float time0=max(0.,t);
float age=1.-exp(-.11*time0);
float flare=1.-exp(-2.35*time0);
uniform float R,H;
float radius=R;
float altitude=H;
float hot=level*(1.-.57*age);
float shock=34.*(1.-exp(-.047*time0))+.89*time0+2.6*(1.-exp(-1.25*time0));
