#include art.glsl
uniform float clock,phase;
const vec3 gold=vec3(.993,.675,.288);
const vec3 dusk=vec3(.019,.026,.093);
float tau=2.*pi;
float dist=length(fromHead);
float radial=dist/lengthR;
vec4 f=F(uv,0.);
float heat=fireVal(f);
float ink=F(uv,2.21).x;
float flick=f2(uv*factor*3.3+vec2(-.016,-.051)*sec);
float halo=bell((length(fromHead*vec2(1.,1.59))/lengthR-1.)*1.76);
float sunbeam(float n){return .5+.5*cos(angle*n+.39*clock);}
float night(){
    return fleck(uv*factor+.003*clock,77.,.928)+.69*fleck(uv*factor,136.,.939);
}
vec3 hills(vec3 c,vec3 h){
    for(int j=0;j<3;j++)c=mix(c,h*(1.-.35*float(j)),hill(uv,j));
    return c;
}
vec3 props(){
    vec4 obj=textureLod(meshMap,uv,0.);
    vec4 m=textureLod(meshMap,uv,3.+ratio);
    float hazy=bell((uv.y-ground)*3.);
    vec3 c=dusk;
    if(kind==31){
        c=mix(vec3(.212,.03,.135),vec3(1.02,.681,.509),sat(.61*flick+.6*hazy));
        c+=vec3(.41,.16,.069)*halo;
        c=hills(c,vec3(.412,.146,.231));
        c+=.19*sunbeam(81.)*halo*vec3(1.,.67,.51);
    }else if(kind==36){
        c=mix(vec3(.009,.083,.127),vec3(.239,.486,.564),sat(flick*hazy*1.35));
        c+=vec3(.71,.415,.159)*halo;
        c=hills(c,vec3(.059,.136,.192));
        c+=.24*ice*groundGrid(uv,1.);
    }else if(kind==38){
        c=mix(vec3(.057,.428,.441),vec3(.941,.821,.584),sat(.61*hazy+.45*(flick-.29)));
        // Keep the cranes' painted sun off screen in Last Orbit.
#ifdef BLACKHOLE
        const vec2 sunCenter=vec2(-1.,2.);
#else
        const vec2 sunCenter=vec2(.783,.676);
#endif
        float sun=length((uv-sunCenter)*factor);
        c=mix(c,vec3(.927,.194,.083),smoothstep(.129,.127,sun));
        c+=vec3(.464,.202,.077)*thin(sun-.145,.0013);
        c=hills(c,vec3(.136,.388,.367));
    }else if(kind==39){
        c=mix(vec3(.288,.69,1.),vec3(.947,.961,.993),sat(hazy*.73+smoothstep(.575,.623,flick)*.87));
        c=hills(c,vec3(.113,.682,.433));
        c+=.28*groundGrid(uv,.1);
    }else if(kind==43){
        c=vec3(.038,.014,.118)+vec3(.23,.017,.323)*flick+.45*night()*ice;
        c+=vec3(.06,.237,.417)*halo;c=hills(c,vec3(.056,.033,.092));
    }else if(kind==56){
        c=mix(vec3(.029,.123,.107),vec3(.456,.624,.126),sat(flick*hazy));
        c+=.31*sunbeam(32.)*hazy*gold;c=hills(c,vec3(.1,.28,.129));
    }else if(kind==60){
        c=mix(vec3(.05,.03,.179),vec3(.47,.028,.267),sat(halo*.53+flick*hazy));
        c+=.28*night()+.41*gold*bell(ringD*16.);
        c=hills(c,vec3(.039,.063,.186));
    }else{
        c=vec3(.012,.021,.078)+vec3(.09,.16,.29)*flick+.53*night();
        c+=vec3(.345,.061,.006)*halo;
        c=hills(c,dusk);
    }
    float x=ground-uv.y;
    if(x>.0){
        float k=pow(n2(vec2(uv.x*116.,x*311.)+sec*.06),3.);
        c+=vec3(.89,.562,.301)*k*bell(fromBase.x*2.65);
    }
    c=mix(c,obj.rgb,obj.a);
    if(kind==62)c+=.45*m.rgb;
    return c;
}
vec3 luminous(){
    vec3 col=kind==32?vec3(.061,.035,.092):vec3(.029,.043,.128);
    vec3 c=col*(flick*1.8)+.34*night()*ice;
    vec3 threads=textureLod(meshMap,uv,0.).rgb;
    vec3 soft=textureLod(meshMap,uv,3.7+ratio).rgb;
#ifdef SPACE_SCENE
    float gain=kind==32?1.58:.612;
    c+=1.-exp(-gain*(threads+.19*soft));
#else
    float gain=kind==32?1.58:1.74;
    c+=1.-exp(-gain*(threads+.36*soft));
#endif
    c+=col*halo+.2*heat*vec3(.69,.19,.036);
    c+=.69*gold*max(dustbit(uv,.827),thin(ringD,.001));
    if(uv.y<ground)c+=vec3(.93,.33,.1)*pow(flick,3.)*bell(fromBase.x*4.);
    return hills(c,.42*col);
}
vec3 metal(){
    vec4 obj=textureLod(meshMap,uv,0.);
    vec3 c=mix(vec3(.066,.188,.327),vec3(.971,.726,.523),sat(.46*flick+.91*bell((uv.y-ground)*3.6)));
    if(kind==35){
        vec2 q=uv*factor*12.;
        q.x+=.5*mod(floor(q.y),2.);
        float wave=length(vec2(fract(q.x)-.5,fract(q.y)));
        c=mix(vec3(.021,.126,.231),vec3(.343,.671,.784),sat(flick*.42+.67*bell((uv.y-ground)*2.7)));
        c+=.209*vec3(.31,.73,1.)*line(6.*wave);
    }else if(kind==50)c=vec3(.045,.019,.111)+vec3(.213,.264,.516)*flick+.61*night();
    else if(kind==54)c=vec3(.071,.031,.043)+vec3(.69,.075,.013)*halo*flick+1.56*dustbit(uv,.694)*orange;
    c+=.29*halo*cream;
    c=hills(c,kind==35?vec3(.017,.104,.146):vec3(.068,.103,.147));
    if(uv.y<ground){
        vec2 refl=vec2(uv.x,2.*ground-uv.y+.007*n2(screen*146.));
        c+=.39*textureLod(meshMap,refl,3.+ratio).xyz+.071*flick;
    }
    c=mix(c,obj.rgb,obj.a);
    if(kind==54)c+=.36*textureLod(meshMap,uv,4.+ratio).rgb;
    return c;
}
#include elements.glsl
#include materials.glsl
void main(){
    vec3 c;
    if(kind==31||kind==36||kind==38||kind==39||kind==43||kind==56||kind==60||kind==62)c=props();
    else if(kind==32||kind==33)c=luminous();
    else if(kind==34||kind==35||kind==50||kind==54)c=metal();
    else if(kind==28||kind==29||kind==30||kind==37||kind==40||kind==41||kind==42)c=illustration();
    else c=material();
    frag=vec4(max(c,0.),1.);
}
