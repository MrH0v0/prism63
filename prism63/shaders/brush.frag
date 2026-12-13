#version 430
in vec2 st;
flat in vec3 pigment;
flat in float brush;
out vec4 frag;
void main(){
    float v=st.y+.137*sin(.84*st.x+brush*19.);
    float line=.46*sin(v*31.+brush*146.)+.38*cos(v*74.+brush*222.)+.22*sin(v*124.);
    float alpha=smoothstep(1.,.68,length(vec2(st.x,v))+.12*line);
    frag=vec4(pigment*(.96+.18*line)+vec3(.148,.112,.088)*smoothstep(.54,.74,v),alpha*.93);
}
