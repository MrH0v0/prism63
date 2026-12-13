#include surface.glsl
#ifdef BLACKHOLE
vec3 surface(vec2 st,bool stem){
    vec3 p=gridPoint(st,stem);
    float k=kind==54?.085:kind==34?.036:.006;
    return p+radius*k*warp(p*2.+t*.26);
}
#elif defined(SPACE_SCENE)
vec3 surface(vec2 st,bool stem){
    float a=2.*pi*st.x+.037*t;
    float b=pi*(st.y-.5);
    vec3 n=vec3(cos(a)*cos(b),sin(b),sin(a)*cos(b));
    float rough=kind==54?.83:kind==34?.34:.085;
    float ripple=.063*sin(4.*a-1.19*t+4.*b)*cos(b)+.04*cos(14.*b-1.7*t);
    vec3 s=radius*viewShell(n*(.94+.083*n.x*n.x+ripple));
    return mix(s,gridPoint(st,false),rough)*(stem?.67:1.);
}
#else
vec3 surface(vec2 st,bool stem){
    float a=st.x*2.*pi;
    float b=(st.y-.5)*pi;
    vec2 radial=vec2(cos(a),sin(a));
    float h=altitude+sin(b)*tall-.05*openCap*radius;
    float r=radius*cos(b);
    if(stem){
        h=st.y*altitude;
        r=stemR*(.89+.93*sq(2.*st.y-.85))+.56*exp(-h);
    }else{
        float ripple=sin(a*10.+t*.7+b*2.17)+.61*cos(a*7.-.42*t-b*3.91);
        r+=.047*radius*ripple*cos(b);
        h+=.11*tall*(ripple+.65*cos(3.*a-2.*b+t))*cos(b);
        h-=.11*tall*cos(5.*b);
    }
    vec3 p=vec3(radial*r,h).xzy;
    p+=warp(p*.31)*.57*scaleF;
    float rough=kind==54?.79:kind==34?.17:.059;
    return mix(p,gridPoint(st,stem),rough);
}
#endif
void main(){
    int q=gl_VertexID/6;
    bool stem=q>=divs.x*divs.y;
    ivec2 ij=ivec2(q%divs.x,(q/divs.x)%divs.y)+corners[gl_VertexID%6];
    coord=vec2(ij)/vec2(divs);
    xyz=surface(coord,stem);
    vec2 e=vec2(.0025,0.);
    vec3 a=surface(coord+e,stem)-surface(coord-e,stem);
    vec3 b=surface(coord+e.yx,stem)-surface(coord-e.yx,stem);
    bar=normalize(cross(a,b)+vec3(1.e-8));
    seed=stem?1.:0.;
    vec3 v=xyz-origin();v.xz=rot(-yaw)*v.xz;
    float z=-v.z;
    gl_Position=vec4(v.xy*2./vec2(slope*aspect,slope)+(2.*vec2(center,horizon)-1.)*z,z-.5,z);
}
