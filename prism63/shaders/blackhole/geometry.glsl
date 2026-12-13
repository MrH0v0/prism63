// The back side is seen as a lensed arch, the near side crosses the shadow.
float rollT=.23*t;
float openCap=0.;
float scaleF=.31*radius;
float tall=1.2*radius;
vec3 warp(vec3 p){return var3(p+vec3(0.,.033*t,0.));}
float shadeD(vec3 pos){
    vec3 p=pos/radius;
    p.xy=rot(-roll)*p.xy;
    float z=abs(p.z);
    float r=length(p.xy);
    float w=.36+.34*exp(-p.x*p.x);
    float ar=exp(-.47*p.x*p.x);
    float d=abs(abs(p.y+.063*p.x)-.99*ar-.251)-w+.56*z;
    d=min(d,abs(p.y+.24)-.26+.33*z);
    return max(d,max((r-3.2),.991-r));
}
vec3 gridPoint(vec2 c,bool stem){
    float a=c.x*2.*pi+.115*t;
    float k=c.y;
    float r=1.17+2.29*k+.089*sin(3.*a+13.4*k-1.73*t);
    float x=r*cos(a);
    float arc=exp(-.73*x*x);
    float y=sin(a)*(r*incl+arc*(.814+.12*k)+.16)+.14*arc;
    float z=r*.46*sin(a)+.024*cos(a*9.-k*3.);
    if(stem) {
        y=.32*r*incl*sin(a)-.21;
        z+=.26;
    }
    vec3 p=vec3(x,y,z);
    p+=.053*warp(1.77*p+.071*t);
    p.xy=rot(roll)*p.xy;
    return p*radius;
}
