#version 430
#include common.glsl
uniform sampler2D scene, artwork, sky, rays;
uniform int kind;
vec3 film(vec3 x){
    x=max(x,0.);
    return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),.0,1.);
}
float value(vec3 c){return dot(c,vec3(.26,.62,.12));}
void main(){
    vec2 p=(uv-vec2(center,horizon))*vec2(2.,1.);
    float off=log2(res.y/1030.);
    float grain0=hash(gl_FragCoord.xy+floor(sec*24.)*vec2(.173,.64));
    vec3 col=textureLod(scene,uv,.0).rgb;
    vec3 glow=textureLod(scene,uv,max(.0,off+2.53)).rgb*.29+textureLod(scene,uv,off+4.417).rgb*.27+
      textureLod(scene,uv,off+5.857).rgb*.219+textureLod(scene,uv,off+7.325).rgb*.148+textureLod(scene,uv,off+8.546).rgb*.073;
    if(kind==1){
        col+=textureLod(rays,uv,.0).rgb+.6*textureLod(rays,uv,off+2.47).rgb+.46*textureLod(rays,uv,off+4.7).rgb;
    }
    vec3 white=col+.24*glow;
    float Y=value(white);
    white=mix(white,vec3(Y),.37*smoothstep(1.4,5.1,Y));
    vec3 real=pow(film(white*.763),vec3(.486));
    vec3 c=real;
    if(kind!=1){
        vec3 style=textureLod(artwork,uv,.0).rgb;
        vec3 spread=textureLod(artwork,uv,off+4.).rgb*.61+textureLod(artwork,uv,off+6.8).rgb*.39;
        vec3 floorlight=textureLod(artwork,vec2(.51,.51),12.).rgb;
        float mean=value(floorlight);
        // Gain compensates large swings from white paper to dark screens during the fast cuts.
        float limit=smoothstep(14.,19.,sec);
        float gamma=mix(.225,.241,limit);
        float weight=clamp((gamma+.06)/(mean+.06),.18,2.15);
        style+=spread*(.11+.32*(1.-smoothstep(.06,.25,mean)));
        style+=.167*pow(max(vec3(.0),textureLod(sky,uv,0.).rgb),vec3(.74))*(1.-smoothstep(.12,.45,value(style)));
        style=mix(style,style*weight,.085+.825*limit);
        c=mix(style,real,.031+.182*limit)+.025*real;
        c+=real*bell(length(p)*24.)*.32;
        c+=exp(-length(p)*106.)*vec3(.69,.812,1.);
        c+=.057*bell(p.y*935.)*exp(-abs(p.x)*11.);
    }
    c*=1.-.246*dot(p,p);
    c+=.021*(grain0-.5);
    c*=smoothstep(.0,.42,sec)*(1.-smoothstep(28.27,29.464,sec));
    frag=vec4(clamp(c,0.,1.),1.);
}
