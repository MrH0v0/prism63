#include surface.glsl
uniform int objects;
uniform float clock;
flat out vec3 variant;
void main(){
    int id=gl_VertexID/6;
    vec3 rnd=numbers(id+6), r=numbers(id+230081);
    bool stem=rnd.z<.152*smoothstep(.33,3.,altitude);
    float lat=stem?fract(rnd.y+.125*t):acos(rnd.y*2.-1.)/pi;
    vec2 st=vec2(rnd.x+rollT*.233,lat);
    if(!stem)st.y+=.029*sin(5.*t+17.*rnd.x);
#ifdef BLACKHOLE
    vec3 p=gridPoint(st,r.z<.15);
    if(r.z>.827)p=vec3(tail(.8*rnd.x,rnd,0.)*(cam*slope),.04);
#else
    vec3 p=gridPoint(st,stem);
#endif
    p+=warp(p*.57)*.46*scaleF;
    float ext=smoothstep(.853,1.,r.x);
    if(kind==36)ext*=.36;
    vec3 bias=vec3(p.x,p.y-H,p.z);
    p+=normalize(bias+vec3(.0001))*radius*ext*(.43+.21*sin(clock*1.7+r.y*37.));
    float size=.023+.034*r.y;
    if(kind==36)size=.008+.028*pow(r.y,3.);
    if(kind==38||kind==43)size=.063+.042*r.y;
    if(kind==62)size=.026+.033*r.y;
    if(kind==56)size=.024+.044*r.y;
    float wob=sin(6.12*clock+53.*r.y);
    size*=radius*(.81+.19*r.z);
    if(stem)size*=.76;
    float a=(12.*r.z+clock*2.9)*.832;
    if(kind==38)a=.243*wob+(r.z-.5)*.82;
    if(kind==62)a=.126*wob;
    if(kind==43)a=rnd.x*14.+wob*.6;
    // A few close, deliberately sparse objects cross the lens at a different speed.
    if(id<34 && kind!=36){
        p=vec3((rnd.x<.5?-1.:1.)*(.53+.58*r.y),-.22+r.z,.0)*(cam*slope*.59);
        p.x+=.79*sin(clock*2.4+r.x*17.);
        p.y+=eye+.57*cos(clock*4.+r.z*13.);
        p.z=cam*.41;
        p.xz=rot(yaw)*p.xz;
        size*=1.49;
    }
    if(kind==62)p.y+=.21*sin(2.2*t+17.*r.z);
    if(kind==38)p.y+=.16*wob;
    vec3 v=p-origin();v.xz=rot(-yaw)*v.xz;
    float z=-v.z;
    coord=vec2(corners[gl_VertexID%6])*2.-1.;
    vec2 shape=coord;
    if(kind==31)shape*=vec2(.79,.88+.29*wob);
    if(kind==62)shape.x*=.72;
    if(kind==43)shape.x*=.76+.23*sin(clock*18.+17.*rnd.x);
    if(kind==60)shape*=vec2(1.39,.16);
    vec2 q=rot(a)*shape;
    float u=(p.y-H)/radius;
    xyz=p;
    seed=r.x;variant=rnd;
    float heated=sat(.49-u*.88+.79*(fb(p*.52)-.5)+.23*(r.y-.5));
    tint=vec4(heated,.53+.69*r.z,.44+.57*sat(.71+(cam-z)/radius),size);
    vec2 vp=(v.xy+size*q)*2./vec2(slope*aspect,slope);
    gl_Position=vec4(vp+(2.*vec2(center,horizon)-1.)*z,z-.5,z);
}
