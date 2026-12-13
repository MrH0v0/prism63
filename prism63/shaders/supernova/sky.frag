#version 430
#include common.glsl
vec3 field(vec2 p,float cells,float seed,float prob,float gain){
    vec2 grid=p*cells+vec2(seed,.459*seed);
    vec2 i=floor(grid), f=fract(grid);
    float sel=hash(i);
    if(sel<prob)return vec3(0.);
    vec2 q=(f-.13-.74*vec2(hash(i+13.573),hash(i-23.129)))*res.y/cells;
    float k=pow((sel-prob)/(1.-prob),10.);
    float d=length(q);
    float w=.43+.78*k;
    float a=bell(d/w)+.066*bell(d/(3.*w));
    if(cells<44.)a+=.46*pow(k,4.)*(bell(q.x/.48)*bell(q.y/4.)+bell(q.y/.48)*bell(q.x/4.)+.04*bell(d/8.));
    float hue=hash(i-89.);
    vec3 tint=mix(vec3(.38,.64,1.),vec3(.96,.95,1.),smoothstep(.09,.62,hue));
    tint=mix(tint,vec3(1.,.55,.19),smoothstep(.68,1.,hue));
    return tint*gain*(.22+.78*k)*a;
}
void main(){
    vec2 p=(uv-.5)*vec2(2.,1.);
    vec2 q=rot(.37)*p;
    float a=f2(p*4.37+73.4);
    float b=f2(9.*p+a*2.92+2.47);
    float c=f2(18.*p+b*2.87);
    float comb=f2(p*69.+2.7*c+4.14*b);
    float ring=exp(-abs(q.y+.36*(a-.47)-.03)*4.6);
    vec3 tint=mix(vec3(.113,.17,.38),vec3(.51,.223,.11),smoothstep(.35,.71,a));
    float cloud=pow(sat(1.45*b+.75*c-.53),3.)*(.32+ring)*(.43+.75*comb);
    float voids=smoothstep(.26,.59,.58*c+.42*comb);
    vec3 str=field(p,33.,8.,.869,3.9)+field(p,71.,57.,.706,1.34)+field(p,152.,62.,.78,.598)+field(p,237.,3.,.813,.34);
    vec3 col=(vec3(.002,.003,.006)+tint*(.076*cloud+.077*ring*ring*ring*c))*voids;
    col+=str*(.16+voids*(.19+.57*cloud+.63*ring));
    frag=vec4(col,1.);
}
