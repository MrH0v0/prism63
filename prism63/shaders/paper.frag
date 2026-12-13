#version 430
in vec3 xyz,bar;
in vec4 tint;
in vec2 coord;
flat in float seed;
flat in vec3 variant;
uniform int kind;
uniform float clock;
out vec4 frag;
float sat(float x){return clamp(x,0.,1.);}
float cross2(vec2 a,vec2 b){return a.x*b.y-b.x*a.y;}
bool tri(vec2 p,vec2 a,vec2 b,vec2 c){
    vec3 side=vec3(cross2(p-a,b-a),cross2(p-b,c-b),cross2(p-c,a-c));
    return all(greaterThanEqual(side,vec3(0.)))||all(lessThanEqual(side,vec3(0.)));
}
void main(){
#ifndef SPACE_SCENE
    if(xyz.y<-.08)discard;
#endif
    vec2 p=coord;
    float a=atan(p.y,p.x);
    float d=length(p);
    float warm=tint.r;
    float wiggle=sin(clock*10.12+seed*52.);
    vec3 c=vec3(0.);
    gl_FragDepth=gl_FragCoord.z;
    if(kind==31){
        // A bilobed petal with pointed stem, or a complete five-petalled flower.
        float radius=.72+.224*sin(5.*a)-.098*pow(max(0.,sin(5.*a)),12.);
        if(seed>.83)radius=.714+.151*sin(a)-.24*pow(max(0.,sin(a)),14.)-.114*cos(2.*a);
        if(d>radius)discard;
        c=mix(vec3(.61,.062,.223),vec3(1.,.87,.863),sat(.98-warm+seed*.18));
        c=mix(c,vec3(1.18,.884,.937),d*.58+.14*sin(5.*a));
        c*=.79+.24*smoothstep(-.43,.39,p.y);
        if(d<.134&&seed<.83)c=vec3(1.09,.662,.232);
        if(d<.38&&abs(sin(9.*a))<.085)c*=.68;
    }else if(kind==36){
        if(d>1.)discard;
        float z=sqrt(1.-d*d);vec3 n=vec3(p,z);
        vec3 li=normalize(vec3(-.51,.78,1.1));
        vec3 r=reflect(vec3(0.,0.,-1.),n);
        c=mix(vec3(.023,.22,.287),vec3(1.,.567,.22),warm);
        if(seed>.76)c=vec3(.874,.864,.775);
        c*=.11+.8*max(dot(li,n),0.);
        c+=vec3(1.3,1.1,1.)*pow(max(0.,dot(li,r)),19.);
        c+=vec3(.12,.26,.37)*pow(1.-z,1.3)+vec3(.3,.081,.026)*max(0.,-p.y);
        gl_FragDepth-=z*.000091;
    }else if(kind==38){
        // Faceted paper crane with a moving wing fold.
        float tip=.79+.18*wiggle;
        vec2 A=vec2(-.286,-.234),B=vec2(.219,-.098),C=vec2(.09,.042);
        vec3 base=seed<.61?vec3(.979,.929,.781):vec3(.94,.161,.04);
        if(tri(p,A,B,vec2(-.36,tip)))c=base;
        else if(tri(p,A,vec2(-.36,tip),vec2(-.64,.34)))c=base*.48;
        else if(tri(p,A,B,vec2(.25,.51+.24*wiggle)))c=base*.63;
        else if(tri(p,A,C,vec2(-.964,.18)))c=base*.76;
        else if(tri(p,A,B,vec2(.02,-.37)))c=base*.66;
        else if(tri(p,B,C,vec2(.69,.449)))c=base*.91;
        else if(tri(p,vec2(.69,.449),vec2(.575,.339),vec2(.965,.163)))c=base;
        else discard;
    }else if(kind==43){
        float x=abs(p.x);
        float r1=length((vec2(x,p.y)-vec2(.455,.281))*vec2(1.89,2.31));
        float r2=length((vec2(x,p.y)-vec2(.308,-.243))*vec2(2.83,2.34));
        float rim=min(r1,r2)+.047*cos(21.*a);
        if(rim>1.)discard;
        c=mix(vec3(.121,.242,.923),vec3(.094,1.1,.92),sat(.87*warm+seed*.54));
        if(seed>.83)c=vec3(1.,.71,.086);
        c*=.45+.67*abs(sin(4.*a));
        if(rim>.76||x<.065||abs(sin(14.*a))<.112)c*=.088;
        if(rim>.84&&abs(sin(18.*a))>.9)c+=vec3(.79);
    }else if(kind==56){
        if(d>.809+.158*cos(14.*a))discard;
        c=mix(vec3(.989,.502,.021),vec3(1.,.902,.134),d);
        if(seed>.81)c=vec3(1.,.933,.791);
        c*=.84+.17*cos(14.*a);
        if(d<.39)c=vec3(.215,.076,.024)+vec3(.18,.102,.031)*sin(d*43.+cos(5.*a));
    }else if(kind==60){
        if(abs(p.y-.31*sin(p.x*4.+clock*14.+seed*9.))>.56)discard;
        c=(.62+.51*cos(vec3(.0,2.1,4.2)+seed*28.))*(.74+.43*sin(4.2*p.x+clock*6.));
    }else{
        float width=.662+.147*p.y;
        if(abs(p.x)>width||abs(p.y)>.771+.12*cos(p.x*2.61))discard;
        c=mix(vec3(.985,.103,.011),vec3(1.5,.907,.25),smoothstep(.84,.08,length(p+vec2(0,.49))));
        c*=.96+.09*cos(14.*p.x);
        if(p.y<-.72)c=vec3(1.54,1.3,.66);
        if(abs(p.x)>.9*width)c*=.58;
    }
    frag=vec4(c*tint.b*(.43+.586*tint.g),1.);
}
