#version 430
#include common.glsl
in vec3 xyz,bar;
in vec2 coord;
flat in float seed;
uniform int kind;
vec3 chrome(vec3 r){
    float d=r.y+.013*sin(6.*r.x)+.054*sin(12.*r.z);
    vec3 c=mix(vec3(.41,.51,.63),vec3(.033,.059,.11),smoothstep(-.9,-.06,d));
    c=mix(c,mix(vec3(.98,1.,1.05),vec3(.08,.18,.36),smoothstep(.14,1.,d)),smoothstep(.005,.03,d));
    c+=vec3(1.,.52,.18)*bell((d+.115)*23.);
    c+=1.1*bell((r.x-.53)*14.)*smoothstep(-.05,.21,d)+.68*bell((d-.475)*37.);
    c+=vec3(1.3,1.05,.9)*pow(max(0.,dot(r,normalize(vec3(-.6,.3,.54)))),39.);
    return c;
}
void main(){
#ifndef SPACE_SCENE
    if(xyz.y<0.)discard;
#endif
    vec3 v=normalize(origin()-xyz),n=normalize(bar);
    if(dot(n,v)<0.)n=-n;
    vec3 r=reflect(-v,n);
    float fr=pow(1.-sat(dot(n,v)),2.6);
    float lit=sat(dot(n,normalize(vec3(-.48,.79,.34))));
    vec3 c=chrome(r);
    if(kind==35){
        vec2 p=coord*vec2(seed>.5?10.:30.,7.);
        p.x+=.43*sin(p.y*1.81);
        vec2 z=fract(p)-.5;
        float d=length(z);
        float a=atan(z.y,z.x);
        float petal=d-.256-.105*cos(a*6.);
        float blue=smoothstep(.015,-.01,petal)*(.52+.36*sin(d*17.));
        blue=max(blue,smoothstep(.035,0.,abs(petal-.036)));
        blue=max(blue,smoothstep(.023,.0,abs(d-.083)));
        blue=max(blue,smoothstep(.03,0.,abs(z.y+.462)));
        blue=max(blue,smoothstep(.03,0.,abs(z.y-.458)));
        c=mix(vec3(1.,.97,.869),vec3(.026,.127,.359),blue);
        c*=.47+.61*lit+.06*n.y;
        c+=.097*chrome(r)+fr*.24;
        c+=.51*pow(max(0.,dot(r,normalize(vec3(-.55,.76,.46)))),46.);
    }else if(kind==50){
        float w=fb(.35*xyz-vec3(0.,.25*t,0.))+.18*fb(xyz*.98)-.36*dot(n,v);
        vec3 col=.5+.5*cos(29.*w+vec3(0.,2.,4.));
        c=col*(.41+.66*fr)+c*(.17+.46*fr)+.37*fr;
        c+=vec3(.25,.45,1.)*bell((r.y-.39)*24.);
    }else if(kind==54){
        vec3 p=xyz*1.31-vec3(.0,.39*t,0.);
        float w=fb(p+noise4(p*.235).xyz);
        float magma=exp(-abs(w-.54)*52.);
        float l=fb(.39*p+vec3(.83));
        c=vec3(.018,.012,.021)+vec3(.39,.076,.012)*sq(w)*lit+.114*lit*lit;
        c+=vec3(1.69,.35,.025)*magma*(.32+1.13*l)+vec3(1.,.66,.13)*sq(magma);
        c+=vec3(.94,.114,.013)*pow(sat(l*1.2),6.);
    }
    frag=vec4(c,kind==50?.78+.22*fr:1.);
}
