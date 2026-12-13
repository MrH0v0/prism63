#include surface.glsl
void main(){
    int id=gl_VertexID;
    xyz=vec3(0);seed=0.;coord=vec2(0.);bar=vec3(0.);tint=vec4(1);
    bar[id%3]=1.;
    if(kind==7){
#ifdef SPACE_SCENE
        vec3 r=numbers(id),v=numbers(id+1975095);
        vec3 p=gridPoint(vec2(r.x,asin(2.*r.y-1.)/pi+.5),false);
        p=p*(.83+.24*r.z)+warp(p*1.2)*scaleF*.51;
#ifdef BLACKHOLE
        if(v.x<.18)p=vec3(tail(.84*r.x,r,.0)*(cam*slope),.12);
#else
        if(v.x<.24)p*=.38+.54*v.y;
#endif
        if(v.x>.88)p=radius*vec3(cos(r.x*2.*pi)*1.426,.02*(r.y-.5),sin(r.x*2.*pi)*1.42);
        if(v.x>.88){p.yz=rot(.316)*p.yz;p.xy=rot(tilt())*p.xy;}
        float k=fb(p*.61)+.24*p.y/radius;
        vec3 light=mix(vec3(1.2,.14,.012),vec3(.08,.54,1.),smoothstep(.47,.58,k));
        float power=.016+.23*pow(v.z,13.);
        gl_PointSize=max(1.,(.9+1.19*pow(v.z,12.))*res.y/900.);
        tint=vec4(light*power*clamp(res.y/840.,.24,1.16),.01);
        xyz=p;
#else
        // Long lived, independently seeded tracers travel up the core and around the lip.
        vec3 r=numbers(id),v=numbers(id+1975095);
        float angle=6.283185*r.x+rollT*(.47+v.y*.17);
        float a=2.*pi*r.y-rollT*(.65+.64*r.z);
        float dist=sqrt(r.z);
        float rho=radius*(.658+.417*cos(a)*dist);
        float y=altitude+tall*(1.04*sin(a)*dist-.119);
        if(v.x<.263){
            y=altitude*fract(r.y+rollT*.281);
            float k=y/altitude;
            rho=stemR*sqrt(r.z)*(.94+.9*sq(2.*k-.85))+.36*exp(-y);
            angle+=.49*y;
        }else if(v.x>.91){
            rho=shock*pow(r.y,.74);
            y=abs(.79*cos(a)+.91*dist)*(.22+.55*r.y);
        }else if(v.x>.79){
            rho=.63*radius*sqrt(r.z);
            y=altitude+tall*(r.y*2.-1.)*sqrt(1.-sq(rho/radius));
        }
        vec3 p=vec3(cos(angle)*rho,y,sin(angle)*rho);
        p+=warp(p*.58)*.74*scaleF;
        float d=shadeD(p);
        float emit=1.-smoothstep(-.072,.46,d);
        if(v.x>.91)emit=.42;
        float h=(y-altitude)/tall;
        float heat=sat(.43-.79*h-.43*abs(rho/radius-.56)+.46*(fb(p*.7)-.5));
        if(y<altitude-tall)heat=.32+.31*fb(p*.53);
        vec3 light=mix(vec3(.065,.35,.94),vec3(.04,1.,1.28),smoothstep(.04,.43,heat));
        light=mix(light,vec3(1.55,.254,.026),smoothstep(.45,.622,heat));
        light=mix(light,vec3(1.82,1.21,.35),smoothstep(.66,1.,heat));
        float power=.031+.34*pow(v.z,10.);
        float skin=.18+2.97*exp(-abs(d)*3.8);
        gl_PointSize=max(1.,(.74+1.08*pow(v.z,12.))*res.y/900.);
        if(v.x>.91)skin=.96;
        if(v.x<.263)skin*=.44;
        tint=vec4(light*power*emit*skin*(.6+fb(p*1.47)),.02*emit);
        xyz=p;
#endif
    }else if(kind==13){
        // Cubes share one lattice in world space, using the same density test as the smoke.
        int block=id/36,face=id%36/6,axis=face/2;
#ifdef SPACE_SCENE
        vec3 grid=vec3(block%62-31,block/3844-25,block/62%62-31);
#else
        vec3 grid=vec3(block%62-31,block/3844,block/62%62-31);
#endif
        mat2 axes=rot(.47+t*.047);
#ifdef BLACKHOLE
        float side=.107*radius;
#elif defined(SPACE_SCENE)
        float side=.048*radius;
#else
        float side=.369;
#endif
        vec3 p=grid*side;p.xz=axes*p.xz;
        float d=shadeD(p);
        if(d>.002){gl_Position=vec4(-10.,0.,0.,1.);return;}
        vec3 disp=vec3(0);
        disp[axis]=float(face%2)-.5;
        disp[(axis+1)%3]=float(corners[id%6].x)-.5;
        disp[(axis+2)%3]=float(corners[id%6].y)-.5;
        disp.xz=axes*disp.xz;
        xyz=p+side*.493*disp;
        float h=(p.y-altitude)/tall;
        float heat=.48-.36*h+(fb(p*.69)-.5)*1.4+(numbers(block).z-.5)*.36;
        if(h<-1.)heat=.4+.25*fb(p*.81);
        vec3 light=mix(vec3(.064,.081,.137),vec3(.55,.13,.08),smoothstep(.27,.53,heat));
        light=mix(light,vec3(1.,.36,.016),smoothstep(.54,.66,heat));
        light=mix(light,vec3(1.23,1.07,.44),smoothstep(.67,.93,heat));
        tint=vec4(light*(axis==1?(face==3?1.33:.57):(axis==0?.68:1.)),1.);
    }else{
        int quad=id/6;
        bool stem=quad>=divs.x*divs.y;
        ivec2 ij=ivec2(quad%divs.x,(quad/divs.x)%divs.y)+corners[id%6];
        coord=vec2(ij)/vec2(divs);
        if(kind==11)coord+=vec2(.52,.44)*(numbers(ij.x%divs.x+ij.y*300).xy-.5)/vec2(divs);
        xyz=gridPoint(coord,stem);
        xyz.xz*=1.+.053*openCap;
        if(!stem)xyz.y+=(xyz.y-altitude)*.049*openCap;
        seed=numbers(id/3).x;
    }
    vec3 viewPos=xyz-origin();viewPos.xz=rot(-yaw)*viewPos.xz;
    float z=-viewPos.z;
    gl_Position=vec4(viewPos.xy*2./vec2(slope*aspect,slope)+(2.*vec2(center,horizon)-1.)*z,z-.5,z);
}
