#version 430
#include common.glsl
uniform sampler2D field,lightMap;
uniform int tier;
out vec2 st;
flat out vec3 pigment;
flat out float brush;
const vec2 points[6]=vec2[6](vec2(-1),vec2(1,-1),vec2(1),vec2(1),vec2(-1,1),vec2(-1));
uint pcg(uint v){
    v=v*747796405u+2891336453u;
    uint w=((v>>((v>>28u)+4u))^v)*277803737u;
    return (w>>22u)^w;
}
float rnd(int i){return float(pcg(uint(i)))/4294967296.;}
void main(){
    int id=gl_VertexID/6+tier*512000;
    vec2 p=vec2(rnd(id),rnd(id+201337));
    p+=vec2(.004*cos(p.y*11.+t*1.2),.004*sin(p.x*22.+t*1.33));
    st=points[gl_VertexID%6];
    float lod=4.42-1.54*float(tier)+log2(res.x/1920.);
    vec4 v=textureLod(field,p,lod);
    vec3 l=textureLod(lightMap,p,lod).rgb;
    float seed=rnd(id+47603);
    float bright=log(1.+l.r*1.5);
    vec2 pos=view(p)*cam+vec2(0,eye-altitude);
    float a=atan(pos.y,pos.x)+pi*.5;
    float n=f2(p*vec2(11.,5.)+vec2(.05,-.11)*sec);
    vec3 color=mix(vec3(.018,.048,.164),vec3(.156,.488,.682),sat((n-.38)*2.73+.37*bright));
    color=mix(color,vec3(1.,.68,.22),sat((bright-.28)*1.91+.75*(n-.51)));
#ifndef SPACE_SCENE
    if(p.y<horizon-.023){color*=.59;color+=vec3(.77,.37,.088)*exp(-abs(p.x-.5)*12.)*seed;}
#endif
    vec3 volume=mix(vec3(.157,.021,.122),vec3(.836,.119,.042),smoothstep(.03,.41,v.y));
    volume=mix(volume,vec3(1.08,.737,.024),smoothstep(.31,.61,v.y));
    volume=mix(volume,vec3(1.24,1.07,.73),smoothstep(.64,.98,v.y));
    color=mix(color,volume,sat(v.x*1.43));
    color=mix(color,vec3(.219,.145,.176),v.a*.64);
    float theta=mix(.08,a,clamp(v.r+.46*bright,.0,1.))+(n-.52)*5.;
    theta+=.56*(seed-.5);
#ifndef SPACE_SCENE
    if(p.y<horizon-.062)theta=.25*(seed-.5);
#endif
    vec2 sz=mix(vec2(.036,.015),vec2(.009,.00225),float(tier)*.5)*(.62+seed*.66);
    vec2 d=rot(theta)*(st*sz);
    pigment=color*(.71+.54*rnd(id+20))+(seed-.49)*vec3(.11,.088,.038);
    brush=rnd(id+431);
    gl_Position=vec4(p*2.-1.+vec2(1.,2.)*d,0,1);
}
