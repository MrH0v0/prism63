#version 430
in vec3 xyz,bar;
in vec4 tint;
in vec2 coord;
flat in float seed;
out vec4 frag;
void main(){
    vec2 p=coord;
    vec2 edge=min(p,1.-p);
    float v=min(edge.x,edge.y);
    float light=.55+.55*max(0.,dot(bar,normalize(vec3(-.53,.73,.41))));
    vec3 c=tint.rgb*light;
    c*=.41+.62*smoothstep(.0,.064,v);
    c+=vec3(.29)*smoothstep(.024,.0,abs(v-.056))*step(1.,p.x+p.y);
    if(seed>.5){
        p=seed>1.5?p:p.yx;
        p.x=fract(p.x*2.);
        vec2 delta=p-.5;
        float d=length(delta);
        float l=dot(delta,vec2(-.677,.737));
        c*=1.-.47*smoothstep(.09,.0,abs(d-.299));
        if(d<.28)c+=.065+.51*l;
        c+=.3*smoothstep(.054,.0,abs(d-.247))*step(0.,l);
    }
    frag=vec4(c,1.);
}
