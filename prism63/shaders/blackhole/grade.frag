#version 430
#include common.glsl
#include blackhole/universe.glsl
uniform sampler2D scene,artwork,sky,stream;
uniform int kind;
float gray(vec3 c){return dot(c,vec3(.239,.667,.094));}
vec3 curve(vec3 c){
    c=max(c,vec3(.0));
    c=mix(c,vec3(gray(c)),.54*smoothstep(2.31,11.73,gray(c)));
    return pow(clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.),vec3(.475));
}
void main(){
    vec2 p=(uv-vec2(center,horizon))*vec2(2.,1.);
    float b=length(p)/B;
    float off=log2(res.y/900.);
    vec3 high=textureLod(scene,uv,.0).rgb;
    vec3 bloom=textureLod(scene,uv,off+2.68).rgb*.267+textureLod(scene,uv,off+4.37).rgb*.194+
       textureLod(scene,uv,off+5.87).rgb*.214+textureLod(scene,uv,off+7.036).rgb*.182+
       textureLod(scene,uv,off+8.23).rgb*.143;
    vec2 v=p-sun;
    float streak=bell(v.y*530.)*exp(-abs(v.x)*2.73)*(1.-smoothstep(16.,24.,sec));
    float star=exp(-length(v)*6.);
    vec3 diffuse=vec3(.012,.123,.464)*star*alive*(.102+.204*shear);
    diffuse+=vec3(.191,.547,1.17)*streak*alive*(.093+.126*windup);
    diffuse+=vec3(1.37,.379,.134)*blastWave*.54*bell(p.y*213.)*exp(-abs(p.x)*1.66);
    float shade=smoothstep(.61,.991,b);
    float disk=smoothstep(.961,1.038,b);
    vec3 raw=high+.118*bloom*(.073+.927*shade)+diffuse*shade;
    vec3 c=curve(raw*.716);
    if(kind!=1){
        vec3 paint=textureLod(artwork,uv,.0).rgb;
        vec3 sm=textureLod(artwork,uv,off+3.9).rgb*.55+textureLod(artwork,uv,off+6.51).rgb*.45;
        float lumin=gray(textureLod(artwork,vec2(.5),12.).rgb);
        float limit=smoothstep(9.4,17.,sec);
        float gain=clamp(.257/(lumin+.049),.168,2.37);
        paint+=sm*(.091+.15*(1.-smoothstep(.07,.26,lumin)));
        paint*=mix(1.,gain,.182+.716*limit);
        float layer=sat(gray(high)*1.2);
        vec3 gas=textureLod(stream,uv,0.).rgb;
        float anchor=sat(sqrt(gray(gas))*.76+star*.182);
        float a=.089+.082*limit+.115*layer+.39*anchor;
        if(kind==25)paint=mix(paint,vec3(.11,.39,.76)*paint, .54);
        if(kind==27)paint=vec3(.98,.24,.042)*gray(paint)*1.58;
        if(kind==51)paint*=vec3(.71,1.24,1.17);
        c=mix(paint,c,a);
        float band=smoothstep(.017,.53,gray(high));
        float inside=1.-smoothstep(.983,1.026,b);

        c=mix(c,mix(vec3(.004,.003,.009),c*.73+curve(raw*.716)*.31,band),inside);
        c+=vec3(1.,.753,.433)*bell((b-1.)*B*529.)*.51;
        c+=curve(gas*.61)*.23*disk;
        c+=.023*textureLod(sky,uv,0.).rgb*disk;
    }
    vec2 base=(uv-.5)*vec2(1.72,1.);
    c*=1.-.327*dot(base,base);
    c+=.018*(hash(gl_FragCoord.xy+.32*floor(sec*24.))-.5);
    c*=smoothstep(0.,.51,sec)*(1.-smoothstep(28.03,29.457,sec));
    frag=vec4(clamp(c,0.,1.),1.);
}
