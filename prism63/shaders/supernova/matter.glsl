// Co-moving coordinates shared by the volume and the instanced Prism geometry.
float orbit(){return .019*t+.135*smoothstep(21.57,25.85,t);}
float tilt(){return .265+.057*sin(.27*t)+.089*smoothstep(21.45,25.83,t);}
vec3 distort(vec3 q){
    return vec3(fb(q),fb(q+vec3(4.7,6.2,-1.83)),fb(q+vec3(2.3,-.92,4.54)))-.5;
}
vec3 viewShell(vec3 p){
    p.yz=rot(-.248+.013*t)*p.yz;
    p.xz=rot(-.41+orbit())*p.xz;
    p*=vec3(1.17,.845,1.);
    p.xy=rot(tilt())*p.xy;return p;
}
vec3 shellPoint(vec3 p){
    p.xy=rot(-tilt())*p.xy;
    p/=vec3(1.17,.845,1.);
    p.xz=rot(.41-orbit())*p.xz;
    p.yz=rot(.248-.013*t)*p.yz;return p;
}
float lobes(vec3 n){
    float rough=smoothstep(.05,3.,t);
    vec3 j=n*2.47+vec3(1.22,-.026*t,3.19);
    float l=.86+.204*pow(abs(n.x),4.)+.083*(n.x*n.y*4.+n.z);
    return mix(.95,l+.58*(fb(j)-.5)+.245*(fb(j*2.28+1.1)-.5),rough);
}
