#include surface.glsl
void main(){
    int id=gl_VertexID,block=id/36,face=id%36/6,axis=face/2;
#ifdef SPACE_SCENE
    ivec3 grid=ivec3(block%53-26,block/2809-20,block/53%53-26);
#ifdef BLACKHOLE
    vec3 size=radius*vec3(.131,.104,.112);
#else
    vec3 size=radius*vec3(.107,.061,.062);
#endif
#else
    ivec3 grid=ivec3(block%53-26,block/2809,block/53%53-26);
    vec3 size=vec3(.78,.339,.39);
#endif
    mat2 turn=rot(.575+.073*t);
    vec3 p=(vec3(grid)+vec3(.5*float(grid.y%2),.5,0.))*size;
    p.xz=turn*p.xz;
#ifdef BLACKHOLE
    const float extent=3.4;
#else
    const float extent=1.24;
#endif
    if(length(p.xz)>radius*extent||shadeD(p)>.002){
        gl_Position=vec4(-10.,0.,0.,1.);return;
    }
    coord=vec2(corners[id%6]);
    vec3 disp=vec3(0);
    disp[axis]=float(face%2)-.5;
    disp[(axis+1)%3]=coord.x-.5;
    disp[(axis+2)%3]=coord.y-.5;
    bar=vec3(0.);bar[axis]=disp[axis]*2.;bar.xz=turn*bar.xz;
    disp*=size;disp.xz=turn*disp.xz;
    xyz=p+disp*.995;
    seed=float(axis);
    float h=numbers(block).z;
    vec3 color=vec3(.87,.046,.024);
    if(h<.19)color=vec3(.028,.318,.811);
    else if(h<.36)color=vec3(.99,.754,.032);
    else if(h<.50)color=vec3(.02,.695,.485);
    else if(h<.61)color=vec3(1.,.92,.76);
    else if(h<.76)color=vec3(1.,.325,.03);
    tint=vec4(color,1.);
    vec3 v=xyz-origin();v.xz=rot(-yaw)*v.xz;
    float z=-v.z;
    gl_Position=vec4(v.xy*2./vec2(slope*aspect,slope)+(2.*vec2(center,horizon)-1.)*z,z-.5,z);
}
