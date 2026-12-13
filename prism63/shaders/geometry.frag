#version 430
uniform int kind;
uniform float t,H,R;
in vec3 xyz;
in vec3 bar;
in vec4 tint;
in vec2 coord;
flat in float seed;
out vec4 frag;
void main(){
#ifndef SPACE_SCENE
    if(xyz.y<0.)discard;
#endif
    if(kind==7){frag=tint*(1.-smoothstep(.19,.576,length(gl_PointCoord-.5)));return;}
    if(kind==13){frag=tint;return;}
    vec3 face=normalize(cross(dFdx(xyz),dFdy(xyz)));
    vec3 aa=bar/max(fwidth(bar),vec3(1e-5));
    float edge=1.-smoothstep(.22,1.36,min(aa.y,min(aa.x,aa.z)));
    float y=(xyz.y-H)/R;
    float lit=max(0.,dot(face,normalize(vec3(-1.2,1.4,.542))));
    vec3 c;
    if(kind==11){
        vec3 glass=mix(vec3(.032,.064,.15),vec3(.12,.76,.91),lit);
        glass=mix(glass,vec3(.87,.087,.034),smoothstep(.15,-.24,y+(seed-.5)*.53));
        glass=mix(glass,vec3(1.27,.82,.169),smoothstep(.27,.88,seed-.56*y)*smoothstep(.19,-.29,y));
        c=glass*(.61+.55*seed+.39*lit);
        c=mix(c,vec3(.022,.016,.05),edge*.98);
    }else if(kind==24){
        vec3 r=reflect(vec3(0.,0.,-1.),face);
        c=.56+.43*sin(r.y*4.8+r.x*1.73+vec3(.36,3.,5.1)+t);
        c+=vec3(.75)*pow(max(0.,r.z),8.);
    }else{
        vec3 pulse=vec3(1.,.44,.08)*exp(-abs(y+.33)*7.);
        c=vec3(.005,.032,.055)+.044*lit;
        float band=exp(-pow(abs(y+.36-.62*sin(1.48*t))*16.,2.));
        vec3 wire=mix(vec3(.018,.57,1.12),vec3(.53,1.,1.),lit);
        if(kind==19)wire=vec3(.74,.85,.98);
        c+=edge*(wire*(.72+.45*seed)+pulse*.39)+band*.24*wire;
    }
    frag=vec4(c,1.);
}
