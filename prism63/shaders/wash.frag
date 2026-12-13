#version 430
#include common.glsl
uniform sampler2D field,prev;
void main(){
    vec2 q=view(uv)*cam;
    q.y+=eye-altitude;
#ifdef SPACE_SCENE
    vec2 velocity=(vec2(0.,.013)+.84*normalize(q+vec2(.0001))+.24*vec2(q.x*.48,-q.y*.67));
#else
    vec2 velocity=(vec2(0.,.76)+.39*normalize(q+vec2(.0001))+.24*vec2(q.x*.48,-q.y*.67));
#endif
    velocity+=.68*vec2(f2(uv*18.+sec*.24)-.5,f2(uv*26.-sec*.12)-.5);
    vec2 p=uv-velocity/(vec2(aspect,1.)*cam*slope)*.022;
    vec2 fibre=vec2(n2(uv*480.),n2(uv*571.))-.5;
    vec2 r=vec2(.00092,.00184);
    p+=fibre*r;
    vec3 wet=texture(prev,p).rgb;
    vec3 diffuse=.25*(texture(prev,p+r).rgb+texture(prev,p-r).rgb+
            texture(prev,p+r*vec2(1,-1)).rgb+texture(prev,p-r*vec2(1,-1)).rgb);
    vec4 hot=textureLod(field,uv,1.72);
    vec4 cold=textureLod(field,uv,4.);
    float pigment=clamp(.61-.28*hot.y+.16*hot.z+1.32*(cold.z-hot.z)+.63*(f2(uv*32.+vec2(0,-sec*1.3))-.5),.07,1.);
    float edge=sat(3.3*abs(cold.x-hot.x)+3.*abs(cold.z-hot.z));
    float water=hot.x*.85+hot.a*.53;
    vec3 deposit=vec3(pigment*hot.x,edge,water);
    vec3 carried=mix(wet,diffuse,.45+fibre.x*.3);
    vec3 absorb=max(deposit,carried*vec3(.85,.825,.97));
    frag=vec4(absorb,1.);
}
