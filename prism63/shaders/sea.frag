#version 430
#include common.glsl
uniform sampler2D land,room;
// Sea spray shoots ahead of the dense, rolling pressure front.
vec4 spindrift(vec2 q){
    vec4 acc=vec4(0.,0.,0.,1.);
    float lead=14.65+3.213*((sec-2.75)-13.75);
    if((sec-2.75)<12.||(sec-2.75)>21.5||q.y>.186)return acc;
    float front=cam-lead;
    float z=max(.12,front-1.28)+jitter()*.093;
    float end=q.y<-.001?min(-eye/q.y,front+7.):front+7.;
    for(int k=0;k<88;k++){
        if(z>end||acc.a<.012)break;
        vec3 pos=vec3(q.x*z,eye+q.y*z,cam-z);
        float r=length(pos.xz);
        float d=lead-r;
        if(d>-.9){
            float base=1.05+.18*sin(pos.x*1.2+(sec-2.75)*.52)+.25*sin(pos.x*2.9+(sec-2.75));
            vec3 p=pos*vec3(1.05,.95,1.);
            p.z-=.82*lead;p.y-=(sec-2.75)*.69;
            vec4 w=noise4(p*1.25);
            vec4 b=noise4(p*3.2+1.2*(w.a-.5));
            vec4 m=noise4(p*10.7+.54*(b.g-.5));
            float N=(w.b-.43)*1.05+(w.g-.5)*.89+(b.b-.43)*.61+(m.g-.5)*.4;
            float sd=pos.y-base*exp(-sq((d-.87)/2.05))-N;
            float a=smoothstep(.08,-.28,sd)*smoothstep(-.66,.47,d+N*.71)*smoothstep(4.,1.6,d);
            float shine=sat(.46+sd*.39+(b.b-.44)*1.7+(m.b-.44)*1.15);
            vec3 c=mix(vec3(.009,.012,.018),vec3(.27,.102,.066),sq(shine));
            c+=vec3(.81,.245,.073)*shine*pow(sat(pos.y*.74),3.)*max(.44,exp(-abs(q.x)));
            c+=vec3(.111,.087,.064)*smoothstep(.6,-.6,d)*shine;
            a=1.-exp(-a*.30);
            acc.rgb+=a*acc.a*c;acc.a*=1.-a;
        }
        z+=max(.093,(-d-.65)*.78);
    }
    float f=smoothstep(12.,14.22,(sec-2.75))*smoothstep(21.42,20.42,(sec-2.75));
    return mix(vec4(0,0,0,1),acc,f);
}
void main(){
    vec2 q=view(uv);
    vec2 epic=q+vec2(0,eye/cam);
    float dist=length(epic);
    vec2 normal=epic/max(.0001,dist);
    float rShell=shock*1.28/cam;
    float arc=dist-rShell;
    float a=level*smoothstep(.44,.02,rShell)*smoothstep(.35,1.4,t);
    float front=a*bell(arc/.014);
    float wobble=front*(.003+.003*f2(q*88.));
    float bend=level*.00067*smoothstep(.3,.03,dist-altitude/cam)*(2.*n2(uv*vec2(133.,107.)-vec2(0,(sec-2.75)*1.1))-1.);
    vec2 st=uv+(wobble*normal+vec2(bend,0))/vec2(aspect,1.);
    vec4 scene=texture(land,st);
    float d=-eye/min(q.y,-.0001);
    if(scene.a<.5){
        vec2 p=vec2(q.x*d,cam-d);
        p=rot(yaw)*p;
        vec2 st=p*vec2(1.,2.5);
        float t1=(sec-2.75)*.58;
        vec2 warp=vec2(n2(st*1.3-t1*.41),n2(st*2.0+vec2(0.,t1*.7)));
        float rip=0.;
        float size=.55;
        st+=warp*.42;
        for(int i=0;i<5;i++){
            rip+=(n2(st-vec2(0,t1))-.5)*size;
            size*=.66;st=mat2(1.93,-.32,.29,2.06)*st;t1*=1.69;
        }
        float h=jitter()-.5;
        float r=length(p);
        float wave=bell((r-14.65-3.213*((sec-2.75)-13.75))*.77)*level;
        rip+=wave*(warp.x-.5)*.82;
        vec2 v=vec2(uv.x,2.*horizon-uv.y);
        v.x+=.031*(rip+warp.x-.5)+h*.003;
        v.y+=.55*rip+.13*h;
        v.y=max(v.y,horizon-.051/slope);
        vec3 refl=texture(land,v).rgb;
        float lit=pow(max(0.,.39+warp.y-.25*warp.x),4.);
        vec3 c=refl*(.18+.28*lit)+vec3(.002,.009,.014)*(.6+lit);
        c+=vec3(1.6,.31,.041)*hot*(.07+lit)*exp(-abs(q.x)*9.);
        c+=vec3(.155,.109,.079)*wave*lit;
        scene.rgb=c;
    }
    vec4 spray=spindrift(q);
    scene.rgb=scene.rgb*spray.a+spray.rgb;
    scene.rgb+=vec3(.84,.52,.33)*(front*.46+a*bell((arc-.004)/.0022)*.44)*
        (.30+f2(q*47.))*smoothstep(-.036,.06,epic.y);

        if(aperture>0.){
            vec4 roomLight=textureLod(room,uv,0.);
            if(roomLight.a>0.)scene.rgb=roomLight.rgb;
        }
        frag=vec4(scene.rgb,1.);
    }
