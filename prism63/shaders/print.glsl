// Graphic processes. Line spacing and nib width are expressed as fractions of gate height.
float hatch(vec2 p,float a,float f,float thickness){
    float x=(rot(a)*p).x*f;
    return smoothstep(thickness+fwidth(x)*.53,thickness-fwidth(x)*.53,abs(fract(x)-.5));
}
float dotPlate(vec2 p,float a,float f,float val){
    vec2 q=rot(a)*p*f;
    float d=length(fract(q)-.5);
    return smoothstep(d-.088,d+.088,.64*sqrt(sat(val)));
}
vec3 etch(vec2 p,bool negative){
    float rough=f2(p*189.);
    vec2 wobble=.003*vec2(rough-.5,f2(p*56.+.015*floor(sec*9.))-.5);
    vec4 a=F(p+wobble,1.52),b=F(p,3.5),d=F(p,5.36);
    float y=a.y+.47*a.z;
    float edge=sat(abs(a.x-b.x)*2.65+abs(a.z-b.z)*2.4+abs(a.y-b.y)*2.);
    float charcoal=sat(.83*a.x+.42*a.w-.91*a.y-.22*a.z+.47*(d.z-a.z));
    float haze=cloudlets(p);
    float v=.17*haze+.24*hill(p,0)+.21*hill(p,1)+.28*hill(p,2);
    if(p.y<ground)v=.24+.37*slopeNoise(p.y*218.);
    v*=1.-a.x;
    if(p.y>ground&&p.y<cityHeight(p.x))v+=.3;
    float pressure=sat(v+.67*charcoal+.56*edge+.17*(rough-.5));
    float shade=0.;
    vec2 q=p*factor+wobble*1.8;
    for(int i=0;i<4;i++){
        float k=float(i);
        float angle1=.55+1.46*k+.065*(f2(p*5.)-.5);
        float nib=sat(pressure*1.34-.22*k)*.29;
        shade+=hatch(q,angle1,143.+k*22.,nib)*smoothstep(.006,.089,nib)*.33;
    }
    shade+=.61*edge+.49*charcoal+.29*v;
    shade+=.32*thin(p.y-mountains(p,1),.00098)+.46*thin(p.y-mountains(p,2),.00124);
    shade+=aureole(fromHead)*.55+thin(p.y-ground,.00077);
    shade+=.4*sat(.27-y)*a.x;
    vec3 page=vec3(.933,.92,.873)+.118*(rough-.5)+.056*(f2(p*17.)-.5);
    if(negative)return mix(vec3(.037,.054,.045),vec3(.908,.851,.619),sat(shade));
    return mix(page,vec3(.114,.123,.142),sat(shade*(.76+.46*rough)));
}
vec3 printWave(vec2 p,vec3 c){
    vec3 navy=vec3(.038,.148,.203);
    vec3 ivory=vec3(.987,.885,.698);
    for(int j=0;j<6;j++){
        float a=float(j);
        float x=p.x*aspect*(34.+1.8*a)+3.4*a-sec*(.71+.17*a);
        float high=.009+.017*abs(p.x-.5)*1.75;
        float h=ground+.046-.032*a+high*(.61*sin(x)+.31*sin(2.*x-.8)+.13*sin(3.*x-1.46));
        if(p.y<h){
            float d=(h-p.y);
            c=mix(vec3(.078,.343,.43),navy,sat(.137*a+d*12.));
            c=mix(c,ivory, .62*thin(fract(d*106.+.22*sin(x))-.5,.074));
            c=mix(c,ivory,smoothstep(.006,.001,d));
            c=mix(c,navy,thin(d,.0011));
        }
    }
    return c;
}
vec3 woodcut(vec2 p){
    vec3 deep=vec3(.022,.103,.148),tan=vec3(.976,.871,.634);
    float g=f2(p*453.);
    vec4 a=F(p,2.83),b=F(p,4.51);
    float heat=fireVal(a)+.88*(a.y-b.y)+.63*(a.z-b.z);
    vec3 c=mix(vec3(.857,.416,.263),tan,smoothstep(.17,.764,p.y));
    c=mix(c,vec3(.177,.427,.467),.57*smoothstep(.6,1.,p.y));
    float n=cloudlets(p);
    if(n>.496)c=mix(c,tan,.56);
    if(n>.563)c=mix(c,tan,.6);
    c-=.11*thin(sin(p.y*621.+n*4.8),.116);
    for(int j=0;j<3;j++){
        float y=mountains(p,j);
        if(p.y<y){
            c=mix(deep,vec3(.184,.394,.441),.74-float(j)*.25);
            c=mix(c,tan,smoothstep(.023,.0,y-p.y)*.76);
            c=mix(c,deep,thin(y-p.y,.0014));
        }
    }
    if(b.x>.21)c=deep;
    if(a.x>.28){
        c=heat>.21?vec3(.106,.297,.344):deep;
        if(heat>.367)c=vec3(.573,.131,.081);
        if(heat>.51)c=vec3(.941,.294,.098);
        if(heat>.643)c=vec3(.975,.595,.16);
        if(heat>.788)c=tan;
        c=mix(c,deep,.43*thin(fract(heat*7.+g*.17)-.5,.049));
        c=mix(c,tan,.67*thin(fract(heat*7.+g*.17)-.434,.029));
    }
    float u=aureole(fromHead);
    c=mix(c,deep,.94*u);
    c=mix(c,tan,.96*aureole(fromHead+vec2(0.,-.0042)));
    if(a.a>.49)c=mix(deep,tan,.53+.44*sin(20.*a.a));
    c=printWave(p,c);
    return c*(.926+.118*g+.062*(f2(p*17.)-.4));
}
vec3 comic(vec2 p){
    vec2 pos=p*factor;
    vec4 f=F(p,2.19);
    vec4 s=F(p,4.27);
    float edge=sat(2.1*abs(f.x-s.x)+abs(f.y-s.y)*2.85+abs(f.z-s.z)*3.54);
    float v=fireVal(f)+.39*(f.z-s.z);
    vec3 ink=vec3(.019,.014,.094),lemon=vec3(1.,.853,.062);
    float r=length(fromHead);
    float burst=step(.58,fract(24.*angle/pi+.048*sin(11.*angle)));
    vec3 blue=mix(vec3(.024,.34,.688),vec3(.084,.756,.821),burst);
    vec3 c=mix(blue,ink,.75*dotPlate(pos,.37,67.,sat((r-.38)*1.25)));
    c=mix(c,ink,hill(p,0));
    if(p.y<cityHeight(p.x))c=ink;
    if(s.x>.05||s.w>.23)c=ink;
    if(f.x>.48){
        c=ink;
        if(v>.215)c=mix(vec3(.928,.078,.078),ink,dotPlate(pos,.64,65.,.36));
        if(v>.385)c=vec3(.981,.107,.102);
        if(v>.495)c=mix(lemon,vec3(.944,.092,.026),dotPlate(pos,.54,65.,.46));
        if(v>.64)c=lemon;
        if(v>.82)c=vec3(1.);
        if(edge>.683)c=ink;
    }
    if(f.a>.48)c=mix(orange,ink,dotPlate(pos,.86,57.,.31));
    c=mix(c,vec3(1.,.994,.939),aureole(fromHead));
    c=mix(c,lemon,smoothstep(.2,.37,dustbit(p,.54)));
    return c;
}
vec3 printPass(){
    vec2 p=uv;
    vec2 q=p*factor;
    if(kind==10||kind==27)return etch(p,kind==27);
    if(kind==12)return woodcut(p);
    if(kind==14)return comic(p);
    vec4 f=F(p,1.86),g=F(p,3.92),b=F(p,5.16);
    float contour=sat(2.89*abs(f.x-g.x)+abs(f.y-g.y)*1.84+abs(f.z-g.z)*2.3);
    float heat=fireVal(f);
    float h1=fireVal(g);
    float h2=fireVal(b);
    float r=length(fromHead);
    float rim=aureole(fromHead);
    float clouds=cloudlets(p);
    float sky=.04+.29*clouds+.091*hill(p,0)-.14*hill(p,1);
    float light=sat(sky*(1.-f.x)+heat+.29*f.a+.39*rim+.24*contour);
    vec3 c=black;
    if(kind==15||kind==26){
        vec3 pink=vec3(.926,.019,.596);
        vec3 aqua=vec3(.03,.824,.984);
        c=vec3(.037,.002,.095)+vec3(.23,.008,.171)*bell((uv.y-.24)*4.);
        c*=1.-.74*hill(p,0);
        c+=pink*(.78*thin(uv.y-mountains(p,1),.0015)+.63*groundGrid(p,.9));
        float pulse=sat(1.06*contour+.94*thin(fract(g.y*5.4-sec*.37)-.5,.084));
        c+=mix(pink,aqua,sat(heat+.5*fromHead.y))*pulse*f.x;
        c+=aqua*rim+.72*pink*sat(4.*abs(f.x-g.x));
        c+=pink*f.a*.46+ice*.4*fleck(q,42.,.88);
        if(kind==26)c=vec3(.28*c.g+.65*c.b,.19*c.g+.21*heat,.65*c.r+.91*c.b);
        c*=.87+.13*step(.5,fract(p.y*252.));
    }else if(kind==16){
        float n=f2(p*512.);
        float flake=sat(.81+.49*sin(28.*h1+sec*3.)+.35*(n-.5));
        vec3 gold=mix(vec3(.449,.166,.044),vec3(1.25,1.016,.48),flake);
        c=vec3(.026,.017,.013)+(n-.51)*.047;
        c+=gold*sat(.74*contour+.65*rim+1.11*pow(heat,1.35)+.12*f.a+.61*dustbit(p,.54));
        c+=gold*thin(p.y-mountains(p,0),.0016)*.73;
        c+=gold*thin(p.y-ground,.001)*.73;
    }else if(kind==17||kind==22){
        vec2 ids=floor(q*137.);
        vec2 xy=fract(q*137.)-.5;
        vec2 tc=(ids+.5)/137./factor;
        vec4 k=F(tc,2.94);
        float value=sat(fireVal(k)+.21*k.a+.087*hill(tc,0));
        if(kind==22){
            float threshold=(mod(ids.x+ids.y,2.)*2.+mod(ids.y,2.))*.25;
            c=mix(vec3(.069,.012,.082),vec3(.969,.651,.374),step(threshold+.08,value+.147*clouds));
        }else{
            vec3 dye=mix(vec3(.153,.21,.216),vec3(.971,.203,.099),sat(value*2.));
            dye=mix(dye,cream,smoothstep(.46,.83,value));
            float cord=abs(abs(xy.x)-abs(xy.y));
            c=vec3(.081,.055,.068)+dye*(.12+.88*bell(cord*6.31))*(.67+.56*hash(ids));
            c+=.038*sin(1348.*uv.y);
        }
    }else if(kind==18){
        float v=sat(.72*light+.34*f.z+.26*(f.y-g.y));
        c=.48+.53*cos(vec3(4.22,3.08,1.32)+v*4.21);
        c*=smoothstep(.03,.5,v);
        c+=vec3(.78,.66,.57)*smoothstep(.68,.97,v);
    }else if(kind==20){
        float value=.63*h2+.37*h1+.16*g.a;
        c+=.15*ice*grating(q*9.);
        c+=mix(ice,orange,value)*thin(fract(value*16.)-.5,.07)*smoothstep(.01,.07,value);
        c+=thin(uv.y-mountains(uv,1),.001)*ice+.57*rim;
    }else if(kind==23){
        float phase=mod(atan(fromBase.y,fromBase.x)+sec*5.,2.*pi);
        c=vec3(.039,1.,.446)*(.17*grating(q*9.)+.61*contour+heat*.67+.46*exp(-phase*1.7)+.22*line(length(fromBase)*10.)+rim*.47);
    }else if(kind==25){
        c=vec3(.888,.824,.663)*(1.-.93*dotPlate(q,.65,122.,1.-light));
    }
    return c;
}
