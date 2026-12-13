#version 430
in vec3 hotGas;
in vec2 xy;
out vec4 frag;
void main(){
    float k=exp(-xy.y*xy.y*3.42);
    frag=vec4(hotGas*k,0.);
}
