uniform float roll,incl,orbitR,starA,starSize;
float B=R/(cam*slope);
float take=smoothstep(0.,4.25,sec);
float shear=smoothstep(1.,15.,sec);
float windup=smoothstep(13.,24.,sec);
float sink=smoothstep(23.52,25.,sec);
float blastWave=bell((sec-25.)*4.8);
float alive=1.-smoothstep(24.68,25.04,sec);
float afm=smoothstep(25.,29.,sec);
vec2 pole(float a){return vec2(cos(a),sin(a));}
vec2 sun=orbitR*pole(starA);
float cloud(vec3 x){return fb(x)*.521+.269*fb(2.03*x+71.)+.142*fb(4.12*x-2.3)+.068*fb(8.3*x);}
vec3 var3(vec3 x){return noise4(x).rgb-.5;}
// A Lagrangian sheet of unbound and captured debris, with a common projected orbit.
vec2 tail(float f,vec3 rnd,float back){
    float v=f*f;
    float arm=(.31+.04*shear)*f+.89*v+3.4*v*f+6.*v*v;
    float shortarm=(.24+.74*shear)*(.28*f+.74*v+.91*v*f);
    float lt=smoothstep(4.,21.,sec);
    float baseR=mix(orbitR,B*(1.008+.06*rnd.z),1.-pow(1.-f,2.74));
    float trailR=orbitR+(.195+starSize*1.85+.103*lt)*f*(1.-.7*lt);
    float a=starA+mix(arm,-shortarm,back)*(1.+.055*(rnd.x-.5));
    float r=mix(baseR,trailR,back);
    float tailspin=8.*f+17.*f*f-2.53*sec+1.28*sin(4.*rnd.y+f*13.-sec);
    float arc=6.283*rnd.x+tailspin;
    float blur=(.015+.09*shear+.17*back)*min(1.,f*8.);
    float amp=mix(starSize*.694,B*blur,(1.-exp(-f*3.7)));
    amp*=.36+.81*rnd.y;
    r+=amp*(cos(arc)*.68+.97*(rnd.y-.5)+.23*cos(arc*3.07-.16*sec));
    a+=amp/max(.085,r)*(.65*sin(arc)+.38*sin(5.*arc))+.031*f*sin(2.*arc);
    vec2 p=r*pole(a);
    p.y*=1.-(.075+.142*shear)*smoothstep(.0,.37,f)*(1.-.43*back);
    p+=amp*var3(vec3(p*13.,sec*.3+rnd.z*.29)).xy*.62;
    return p;
}
