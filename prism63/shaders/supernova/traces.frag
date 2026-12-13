#version 430
in vec3 intensity;
in vec2 strip;
out vec4 frag;
void main(){
    frag=vec4(intensity*strip.x*exp(-strip.y*strip.y*3.),0.);
}
