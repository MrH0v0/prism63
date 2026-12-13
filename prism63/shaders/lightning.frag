#version 430
#include common.glsl
uniform sampler2D photograph,field,lightMap;
uniform float clock;
float channel(vec2 p,float l,float s,float size){
    float y=p.y;
    if(y<0.||y>l)return 0.;
    float g=y/l;
    float x=(.12*n2(vec2(4.*g,s))+.047*n2(vec2(15.*g,s))
           +.026*n2(vec2(36.*g,s))+.013*n2(vec2(98.*g,s))+.007*n2(vec2(217.*g,s))-.106);
    float d=abs(p.x-x*size*sqrt(g));
    return (bell(d/.0012)*1.3+.49*bell(d/.0033)+.23*bell(d/.014))*(1.-g*g*g);
}
void main(){
    vec3 c=textureLod(photograph,uv,0.).rgb;
    float t0=clock-23.5;
    vec2 crown=vec2(center,horizon+(H-eye)/(slope*cam));
    vec2 p=(uv-crown)*vec2(aspect,1.);
    float w=R/(slope*cam);
    if(t0<2.45){
        float arc=0.;float glow=0.;
        for(int i=0;i<5;i++){
            float j=float(i);
            float start=.21+j*.431+.076*sin(j*9.);
            float age=clock-23.5-start;
            if(age<0.||age>.41)continue;
            float power=smoothstep(.0,.034,age)*exp(-age*9.)*(.54+.46*cos(age*54.));
            vec2 src=vec2(w*(i%2==0?-1.:1.)*(.75+.15*sin(j*4.87)),.025+.105*cos(j*1.5));
            float a=(i%2==0?-1.:1.)*(2.07+.45*cos(j));
            vec2 q=rot(a)*(p-src);
            float seed=3.1+j*13.19+floor(age*13.);
            arc+=power*(channel(q,.19+.16*cos(j)*cos(j),seed,1.)+.57*channel(rot(.73)*q,.176,seed+.21,1.7)
                 +.71*channel(rot(-.83)*q,.146,seed-.32,1.23));
            glow+=power*exp(-8.*length(p-src));
        }
        float charge=exp(-2.3*t0);
        float front=length(p)-.19-1.1*t0;
        float sweep=bell(front/.044)*charge*.35;
        c+=vec3(.39,.63,1.)*(arc+.52*glow)+sweep*vec3(1.,.65,.25);
        c+=vec3(.21,.081,.015)*charge;
    }
    frag=vec4(c,1.);
}
