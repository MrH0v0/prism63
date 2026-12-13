#version 430
#include common.glsl
uniform sampler2D plate,field;
uniform int kind;
uniform float clock;
void main(){
    float off=log2(res.y/960.);
    vec3 c=textureLod(plate,uv,0.).rgb;
    vec3 glow=textureLod(plate,uv,3.+off).rgb*.43+textureLod(plate,uv,5.+off).rgb*.33+textureLod(plate,uv,7.+off).rgb*.24;
    float bloom=0.;
    if(kind==2||kind==3||kind==7||kind==8||kind==15||kind==21||kind==23||kind==26)bloom=.646;
    if(kind==29||kind==32||kind==33||kind==41||kind==46||kind==47||kind==48||kind==62||kind==63)bloom=.39;
    if(kind==4)c+=max(vec3(0),glow-.36)*.32;
    if(kind==0)bloom=.44;
    c+=bloom*glow;
    float noise=hash(gl_FragCoord.xy+floor(clock*24.)*vec2(.57,.21));
    if(kind!=0)c+=.027*(noise-.5);
    c*=1.-.41*dot(uv-.5,uv-.5);
    if(clock>=14.5){
        vec4 region=textureLod(field,uv,6.04+off);
        float gate=smoothstep(14.5,18.,clock);
        float key=.115+.27*region.x+.115*region.y+.048*region.a;
        vec3 x=textureLod(plate,uv,6.32+off).rgb;
        float mean=dot(x,vec3(.24,.65,.11))*(1.+bloom);
        vec3 shifted=(c+.048)*clamp(key/(mean+.048),.13,3.45);
        c=mix(c,shifted,gate*(.886+.11*smoothstep(20.,22.42,clock)));
    }
    frag=vec4(c,1.);
}
