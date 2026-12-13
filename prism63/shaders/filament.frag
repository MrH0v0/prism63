#version 430
in vec3 xyz;
in vec4 tint;
in vec2 coord;
flat in float seed;
uniform int kind;
out vec4 frag;
void main(){
    float h=coord.x;
    float k=(1.-abs(coord.y))*tint.a;
    if(kind==32)k*=(pow(h,2.44)*1.85+pow(h,84.)*3.9)*(.75+.25*cos(217.*h+611.*seed));
    else k*=1.32*sin(h*3.14159);
#ifdef SPACE_SCENE
    frag=vec4(tint.rgb*k,0.);
#else
    frag=vec4(tint.rgb*k*smoothstep(0.,.08,xyz.y),0.);
#endif
}
