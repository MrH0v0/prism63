#version 430
in vec3 pos, normal;
in vec4 mat;
in vec2 st;
in float bone;
uniform mat4 bones[32];
uniform vec3 location;
uniform float aspect,angle,gate,shift;
out vec3 P,N;
out vec4 M;
out vec2 coord;
out float depth;
void main(){
    mat4 m=bones[int(bone)];
    vec3 local=pos;
    if(bone<.5&&pos.y>.843&&abs(pos.x+.042)<.38&&pos.z<-.85&&pos.z>-.95){
        local.xz=mat2(.952334,-.305059,.305059,.952334)*(local.xz-vec2(-.042,-.891))+vec2(-.042,-.891);
    }
    vec3 v=(m*vec4(local,1.)).xyz;
    P=v;N=mat3(m)*normal;M=mat;coord=st;
    vec3 q=v-location;
    float x=dot(q,vec3(cos(angle),0,sin(angle)));
    depth=dot(q,vec3(sin(angle),0,-cos(angle)));
    gl_Position=vec4(2.*x/(gate*aspect),2.*q.y/gate+depth*(2.*shift-1.),.999*depth-.029,depth);
}
