#version 430
#include common.glsl
#include blackhole/universe.glsl
out vec3 hotGas;
out vec2 xy;
const vec2 quad[6]=vec2[6](vec2(0,-1),vec2(1,-1),vec2(1,1),vec2(1,1),vec2(0,1),vec2(0,-1));
void main(){
    int n=gl_VertexID/6;
    float id=float(n/128);
    vec3 rnd=vec3(hash(id+.119),hash(id+3.73),hash(id+6.372));
    vec2 corner=quad[gl_VertexID%6];
    float back=step(.777,rnd.z);
    float g=(float(n%128)+corner.x)/128.;
    float f=g*(.92+.08*rnd.x)*mix(1.,.99,back);
    vec2 p=tail(f,rnd,back);
    vec2 v=tail(f+.001,rnd,back)-tail(f-.001,rnd,back);
    vec2 t0=normalize(v+vec2(.0000001));
    float w=(.00032+.0028*pow(rnd.z,5.)+.006*pow(rnd.y,12.))*(1.-back*.57);
    w=max(.72/res.y,w);
    vec2 pos=p+vec2(-t0.y,t0.x)*w*corner.y;
    float wet=pow(.51+.49*cos(27.*f+14.*rnd.y-sec*9.+2.*sin(-sec+23.*rnd.z+31.*f)),2.);
    float energy=(.085+.93*wet)*(.15+.85*pow(hash(id+.86),2.2));
    float progress=.074+1.12*smoothstep(.33,5.4,sec);
    float growth=1.-smoothstep(progress-.15,progress+.16,f);
    float trail=smoothstep(.28,1.,f);
    float flux=energy*growth*(.22+1.1*take)*(.4+shear*.82)*(1.-.7*trail)*(1.-back*.81);
    flux*=smoothstep(.01,.127,f)*(1.-smoothstep(.71,.985,f))*alive;
    flux*=mix(.353,.097,windup)*min(1.,res.y/920.);
    vec3 ice=mix(vec3(.028,.218,1.4),vec3(.325,.951,1.74),rnd.x);
    hotGas=mix(ice,vec3(1.82,.423,.03),smoothstep(.322,.81,f))*flux*(1.16+windup);
    xy=vec2(f,corner.y);
    gl_Position=vec4(pos*vec2(1.,2.)+2.*vec2(center,horizon)-1.,0.,1.);
}
