#version 430
in vec3 P,N;
in vec4 M;
in vec2 coord;
in float depth;
out vec4 frag;
uniform sampler2D monitor;
uniform vec3 location;
uniform float t,sec,flash,level;
float sat(float v){return clamp(v,0.,1.);}
float sq(float x){return x*x;}
void main(){
    int id=int(M.x+.5);
    vec3 v=normalize(location-P),n=normalize(N);
    if(dot(n,v)<0.)n=-n;
    vec3 l=normalize(vec3(1.62,min(3.76,1.+max(t,0.)*.22),-4.52)-P);
    float sun=level*(.23+.54*exp(-max(t,0.)*.163))+flash;
    vec3 fire=vec3(2.82,.631,.077)*sun+flash*vec3(1.,2.73,1.18);
    vec3 lit=vec3(.071,.122,.186)+fire;
    vec3 r=reflect(-v,n);
    float nl=sat(dot(n,l)),nv=sat(dot(n,v));
    float spec=pow(sat(dot(l,r)),id==7?44.:17.);
    float rim=pow(1.-nv,3.48);
    vec3 monitorPos=vec3(.707,1.07,-.522);
    vec3 a=monitorPos-P;
    float d=length(a);
    a/=max(d,.01);
    vec3 lcd=vec3(.064,.16,.29)*(.27+sat(dot(n,a)))*sat(dot(a,vec3(.827,0,-.563))+.12)/(1.+6.*sq(d));
    float wrap=(id==2?.37:id==3?.16:.076);
    float f=(.024+rim*.92)*(wrap+nl);
    float reflection=(id==7?.93:id==3?.074:.186);
    vec3 c=M.yzw*(vec3(.012,.018,.034)+.74*lcd+.35*lit*nl);
    c+=lit*(.26*spec*reflection+f*.54+wrap*rim*1.22);
    c+=lcd*(.12+rim)*reflection;
    if(id==1){
        c+=lit*(.1+nl)*pow(1.-nv,5.31)*.52;
    }
    if(id==1)c*=.56;
    if(id==2){c*=.095+.36*smoothstep(1.32,1.49,P.y);c+=lit*.085*rim*sat(n.y*.5+.5);}
    if(id==3)c*=.55;
    if(id==3)c+=vec3(.28,.039,.004)*rim*sun;
    if(id==4){
        vec3 display=texture(monitor,coord).rgb;
        c=pow(display,vec3(2.13))*1.68;
        c*=.935+.065*sin(coord.y*1567.);
        c+=.014*fire+vec3(.003,.006,.013);
    }
    if(id==5)c=2.14*M.yzw;
    if(id==6)c=(c+lit*.076)*.55;
    if(id==8||id==6||id==7){
        vec2 q=mat2(.56,-.828,.828,.56)*P.xz;
        float ao=1.;
        ao-=.85*exp(-length((q-vec2(-.01,-.81))*vec2(4.6,6.)));
        ao-=.69*exp(-length((q-vec2(.58,-.46))*vec2(14.,21.)));
        ao-=.75*exp(-length((q-vec2(.84,-.67))*vec2(5.2,6.5)));
        ao-=.51*exp(-length((q-vec2(-.52,-.72))*vec2(6.,8.)));
        float beam=smoothstep(-.45,.02,q.x)*smoothstep(-.36,-1.2,q.y);
        c*=mix(.48,1.,smoothstep(.72,.944,P.y));
        if(id==8)c=(c*clamp(ao,.15,1.)*(.15+beam*.77)
            +vec3(.44,.172,.033)*.186*exp(-5.9*length(q-vec2(-.78,-.73))));
    }
    if(id==0)c*=.47;
    frag=vec4(c,depth);
}
