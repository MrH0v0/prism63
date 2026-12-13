#include surface.glsl
uniform float clock;
#ifdef BLACKHOLE
vec3 position(float u,vec3 A,vec3 C){
    if(C.x<.24){
        float f=clamp((.73*u+.24*A.y),.0,1.);
        return vec3(tail(f,C,.0)*(cam*slope),0.);
    }
    float a=A.x+.29*u*(.43+C.y)+.029*t;
    vec3 x=gridPoint(vec2(a,A.y+.062*sin(u*8.+A.z*6.+sec)),C.y<.2);
    if(kind==32)x*=.91+pow(u,2.)*.4;
    return x+radius*.06*warp(x*.61+A.z);
}
#elif defined(SPACE_SCENE)
vec3 position(float u,vec3 A,vec3 B){
    if(kind==32){
        vec3 p=gridPoint(vec2(A.x,asin(2.*A.y-1.)/pi+.5),false);
        p.xy=rot(.27*(1.-u)*B.y)*p.xy;
        return p*(.23+.94*u)*(.72+.61*B.z);
    }
    float a=A.x+(.59+.39*B.x)*(1.-u)+.023*t;
    float b=.5+asin(A.y*2.-1.)/pi+.15*cos(7.*u+6.28*B.z+.67*t);
    vec3 n=vec3(cos(a*6.283)*sin(pi*b),-cos(pi*b),sin(a*6.283)*sin(pi*b));
    return viewShell(n*radius*(lobes(n)*.69+.18+.27*B.y+.067*cos(11.*u+6.*B.y)));
}
#else
vec3 position(float u,vec3 A,vec3 B){
    float a=2.*pi*A.x;
    float b=asin(2.*A.y-1.);
    float y,r;
    if(kind==32){
        float v=u*(.57+.52*sqrt(A.z));
        r=radius*cos(b)*v;
        y=altitude+tall*(sin(b)*v+.73*v*(1.-v)-.14*v*v);
        a+=.17*v;
        if(B.z<.152){
            y=altitude*v;
            r=stemR*sqrt(A.y)*(.71+1.41*sq(2.*v-.9));
        }
    }else{
        a+=.58*rollT-2.7*(1.-u)*(.55+.88*B.x);
        b+=.39*sin(3.*u+6.*B.x+.63*t);
        y=altitude+tall*(sin(b)*(.85+.24*A.z)-.034+.082*sin(4.*a+b+t));
        r=radius*cos(b)*(.87+.21*A.z+.052*cos(4.*a-b+t));
        if(B.z<.221){
            float h=A.y+.55*(u-.5);
            y=h*altitude;
            a+=2.*h+.92*t;
            r=stemR*sqrt(A.z)*(.89+.63*sq(2.*h-.87));
        }
    }
    vec3 p=vec3(cos(a)*r,y,sin(a)*r);
    if(kind==33)p+=.35*scaleF*warp(p*.37);
    return p;
}
#endif
vec3 projectPoint(vec3 p){
    vec3 v=p-origin();v.xz=rot(-yaw)*v.xz;
    return vec3(v.xy/(-v.z*slope)+vec2(center*aspect,horizon),-v.z);
}
void main(){
    int id=gl_VertexID/384;
    vec3 A=numbers(id+714),B=numbers(id+81421);
    vec2 uv0=vec2(corners[gl_VertexID%6]);
    float s=(float((gl_VertexID/6)%64)+uv0.x)/64.;
    float u=s;
    if(kind==32)u=(.13+.87*s)*(.85+.21*sin(.57*t+6.*A.z));
    xyz=position(u,A,B);
    vec3 v=projectPoint(xyz);
    vec2 tangent=projectPoint(position(u+.006,A,B)).xy-v.xy;
    vec2 n=normalize(vec2(-tangent.y,tangent.x)+1.e-9);
    float width=kind==32?(.69+1.24*B.x+3.3*pow(s,49.)):(1.1+3.5*pow(B.y,4.));
    width=max(width/965.,1.6/res.y);
    coord=vec2(s,uv0.y*2.-1.);
    seed=B.y;
    float z=v.z;
    vec3 color=mix(vec3(1.,.13,.027),vec3(1.,.72,.284),A.x);
    if(B.y<.25)color=vec3(.163,.637,1.);
    if(kind==33){
        color=.52+.49*cos(vec3(.0,4.35,2.14)+5.*A.y+2.*B.z+2.7*u+.25*clock);
        color=pow(color,vec3(2.3))*.42;
    }
    tint=vec4(color,(.21+.89*pow(B.x,6.)));
    gl_Position=vec4(((v.xy+n*width*coord.y*.5)*2./vec2(aspect,1.)-1.)*z,z-.5,z);
}
