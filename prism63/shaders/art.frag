#include art.glsl
vec3 geom(){
    vec4 obj=textureLod(meshMap,uv,0.);
    vec4 low=textureLod(meshMap,uv,3.15+ratio);
    vec3 c=black;
    if(kind==7){
        float celestial=fleck(uv*factor+vec2(0,-.011*sec),132.,.935)+.5*fleck(uv*factor,38.,.97);
        vec3 aura=mix(vec3(.028,.047,.23),vec3(.25,.037,.009),smoothstep(.01,-.08,fromHead.y));
        c=vec3(.001,.001,.007)+.44*celestial*ice+aura*bell(length(fromHead)*2.7);
        vec3 spray=obj.rgb+.55*low.rgb;
        c+=1.-exp(-spray*1.55);
        c+=aureole(fromHead)*vec3(.31,.13,.044)*(.27+.5*n2(uv*569.));
        if(uv.y<ground){
            vec2 p=vec2(uv.x+.015*(n2(uv*104.)-.5),2.*ground-uv.y+.07*n2(uv*83.));
            c+=textureLod(meshMap,p,1.).rgb*.36;
        }
        return c;
    }
    if(kind==11||kind==24){
        vec2 q=uv*vec2(27.,14.);
        vec2 id=floor(q);
        if(kind==11){
            vec2 f=fract(q);
            float d=hash(id)>.5?f.x-f.y:f.x+f.y-1.;
            float h=hash(id+sign(d)*.13);
            c=mix(vec3(.034,.017,.098),vec3(.36,.124,.258),h);
            c=mix(c,vec3(1.,.467,.118),bell((uv.y-head.y+.17)*5.)*(.23+h*.67));
            c=mix(c,vec3(.066,.116,.193)*(.45+h),step(uv.y,ground+.044+.12*abs(uv.x-.5)));
            c*=.51+.49*smoothstep(.014,.062,min(abs(d),.5-max(abs(f.x-.5),abs(f.y-.5))));
        }else{
            c=mix(vec3(.124,.186,.41),vec3(.96,.76,.682),1.-uv.y);
            c+=.071*sin(uv.y*112.+2.*sin(uv.x*14.));
        }
        c+=aureole(fromHead)*vec3(.56,.34,.23);
    }else if(kind==13){
        vec2 p=floor(uv*vec2(120.,60.))/vec2(120.,60.);
        c=mix(vec3(.05,.145,.208),vec3(.493,.786,.893),p.y);
        c=mix(c,vec3(.075,.184,.187),hill(p,0));
        c=mix(c,vec3(.054,.256,.304),step(p.y,ground));
        c+=step(p.y,ground)*groundGrid(uv,1.)*vec3(.16,.24,.23);
    }else{
        vec2 grid=screen*8.;
        c=kind==19?vec3(.066,.202,.43):vec3(.002,.011,.022);
        vec3 pen=kind==19?vec3(.58,.69,.81):vec3(.035,.268,.35);
        c+=pen*(.165*grating(grid)+.091*grating(4.*grid)+.54*groundGrid(uv,1.));
        c+=ice*.18*thin(uv.y-horizon,.00086);
#ifdef SPACE_SCENE
        float shell=abs(length(fromBase)-lengthR*1.21);
#else
        float shell=abs(length(fromBase)-shock*1.28/cam/slope);
#endif
        c+=ice*(.73*thin(shell,.0011)+.075*bell(shell/.013))*step(0.,fromBase.y);
        c+=pen*thin(uv.y-mountains(uv,0),.0012);
        c+=pen*thin(uv.y-mountains(uv,1),.0009)*.63;
        c+=orange*ellipse(fromHead,-.04,lengthR*1.23,lengthR*.19,.0011)*smoothstep(1.36,2.28,t);
        float scan=fract(sec*.64);
        c+=vec3(1.,.31,.064)*thin(uv.y-scan,.0008)*.56;
    }
    if(kind==3&&t<3.){
        float top=cityHeight(uv.x);
        if(uv.y<top&&uv.y>ground)return (.32*ice*thin(uv.y-top,.0012)+.115*ice*grating(uv*vec2(375.,146.)));
    }
    return c*(1.-obj.a)+obj.rgb;
}
float letter(int code,vec2 p){
    if(max(abs(p.x-.5),abs(p.y-.5))>.5)return 0.;
    vec2 tc=(vec2(code%16,7-code/16)+p)/vec2(16.,8.);
    return textureLod(glyphs,tc,max(.0,1.79-ratio)).r;
}
vec3 asciiArt(bool green){
#ifdef SPACE_SCENE
    vec2 tiles=green?vec2(190.,64.):vec2(196.,64.);
#else
    vec2 tiles=green?vec2(190.,64.):vec2(222.,74.);
#endif
    vec2 p=uv*tiles;
    vec2 cell=floor(p);
    float seed=hash(cell);
    vec2 mid=(cell+.5)/tiles;
    vec2 d=(mid-base)*factor;
    float angle0=atan(d.y,d.x);
    float rad=length(d);
    vec4 g=F(mid,3.);
    float flame=fireVal(g);
    float a=g.x;
    float grain=hash(cell+floor(8.*sec)*.29);
    float rate=hash(cell.x+.91);
    float trail=fract(mid.y*1.58+rate*5.-sec*(.24+rate*.77));
    float volume=.29+.71*sat(.4*sin(11.*g.z)+1.3*flame+.2);
    float flow=f2(mid*vec2(24.,12.)-vec2(0.,sec*1.47));
    float f=pow(sat(-.055+g.z*.84+1.07*(g.y-.7)+.56*(seed-.5)+1.27*(flow-.5)),1.54);
#ifdef SPACE_SCENE
    float w=sat(a*(.47+.63*f)+g.w*.37);
    float shell=abs(rad-lengthR*1.21);
#else
    float w=sat(a*(.295+.68*f)+g.w*.37);
    float shell=abs(rad-shock*1.28/(cam*slope));
#endif
    float flare=(.33+.64*seed)*bell(shell/.018)*smoothstep(0.,.024,d.y);
    float jet=pow(n2(vec2(50.*angle0,13.)),9.)*bell((rad-.37-.066*(sec-3.))/.14);
    float rain=pow(trail,9.)*smoothstep(.48,1.,rate)*.56;
    float lights=.03+.23*step(mid.y,cityHeight(mid.x))*(.28+seed)*step(ground,mid.y);
    float val=sat(w+flare*(1.-a)+jet*(1.-a)+rain*(1.-a)+lights+grain*.071);
    if(mid.y<ground)val=.38*F(vec2(mid.x,2.*ground-mid.y+.1*grain),3.).x*(.44+grain);
    int ramp[17]=int[17](46,58,45,61,43,47,91,111,120,65,48,90,88,36,77,35,64);
    int code=ramp[int(clamp(val*16.+(grain-.5)*3.,0.,16.))];
    if(trail>.73&&a<.28||green)code=(grain<.51?48:49);
    if(val<.125&&rate<.63)code=32;
    vec3 pen=mix(vec3(.02,.33,.244),vec3(.068,1.45,.66),sat(val*1.38));
    if(!green)pen=mix(vec3(.018,.25,.29),vec3(.042,1.35,.89),sat(val*1.6));
    pen=mix(pen,vec3(1.34,1.57,1.31),smoothstep(.52,.96,val));
    float value=letter(code,fract(p));
    vec3 col=vec3(.0,.011,.013)+pen*value*sat(1.79*val)+w*vec3(.015,.094,.053);
    if(!green){
        vec2 v=(uv-vec2(.046,.871))*vec2(113.,37.);
#ifdef BLACKHOLE
        int title[15]=int[15](62,32,76,65,83,84,32,79,82,66,73,84,47,54,51);
#elif defined(SPACE_SCENE)
        int title[15]=int[15](62,32,83,85,80,69,82,78,79,86,65,32,47,54,51);
#else
        int title[15]=int[15](62,32,71,80,84,45,54,46,51,32,65,83,84,82,65);
#endif
        int ix=int(floor(v.x));
        if(ix>=0&&ix<15&&v.y>=0.&&v.y<=1.)col+=ice*letter(title[ix],fract(v));
        if(ix==15&&fract(sec*3.)<.57&&v.y>0.&&v.y<1.)col+=ice;
    }
    return col;
}

// The ink pass carries pigment and solvent forward separately through the plume.
vec3 brushInk(){
    vec2 p=uv;
    float rough=f2(p*vec2(417.,181.));
    float n=f2(p*9.+rough*.047);
    float fibres=(n2(p*vec2(186.,958.))-.5);
    vec3 rice=vec3(.943,.904,.811)+.066*(rough-.52)+.052*(n-.5)+.051*fibres;
    vec3 sumi=vec3(.047,.057,.067);
    vec3 c=rice;
    for(int i=0;i<4;i++){
        float ridge=mountains(p,i)-.016+.04*(n-.5);
        float u=p.y-ridge;
        float fade=1.-smoothstep(.004,.151,abs(u));
        float mountain=smoothstep(.002,-.011,u)*(.27+float(i)*.145)*fade*(.41+n);
        c=mix(c,sumi,mountain);
    }
    if(p.y<ground){
        float rip=f2(vec2(p.x*19.+sec*.16,p.y*466.));
        c=mix(rice,sumi,smoothstep(.47,.82,rip)*.59);
    }
    vec3 absorb=textureLod(paperMap,uv+vec2(rough-.5,fibres)*.0021,0.).rgb;
    vec3 pool=textureLod(paperMap,uv,4.67+ratio).rgb;
    float opacity=sat(.906*absorb.r+.38*absorb.g+.078*pool.b-.18*(pool.r-absorb.r));
    opacity*=sat(1.02+.36*(n-.5)+.29*(rough-.51));
    vec4 a=F(p,1.64),sm=F(p,3.86);
    float white=sat((a.y-.48)*1.73+.37*(rough-.5)+.78*(a.y-sm.y));
    opacity=sat(opacity-.63*white+.75*(sm.y-a.y)+.18*(n-.5)*a.x);
    opacity+=.11*absorb.b*absorb.x;
    c=mix(c,sumi,sat(opacity));
    float blot=fleck(p*factor,28.,.46)*.84+fleck(p*factor,82.,.21);
    c=mix(c,sumi,sat(blot*2.6*pool.b+.05*pool.b));
    float spatter=pow(sat(dustbit(p,.51)),.93)*bell((length(fromHead)-lengthR)/.144);
    c=mix(c,sumi,spatter);
    c=mix(c,rice,aureole(fromHead)*.68);
    vec2 seals=(p-vec2(.844,.695))*vec2(56.,9.3333);
    if(all(lessThan(abs(seals-.5),vec2(.5)))){
        float seal=textureLod(characters,seals,1.03).r*smoothstep(.18,.47,rough);
        c=mix(c,vec3(.68,.095,.047),seal);
    }
    return c;
}
vec3 arcade(){
    vec2 tiles=vec2(400,200);
    vec2 id=floor(uv*tiles);
    vec2 p=(id+.5)/tiles;
    vec4 smoke=F(p,2.56);
    float dither=.042*(mod(id.x+id.y,2.)-.5);
    float u=floor(12.*p.y+1.74*cloudlets(p))/12.;
    vec3 c=mix(vec3(1.,.37,.26),vec3(.283,.084,.427),smoothstep(.05,.68,u));
    c=mix(c,vec3(.036,.018,.16),smoothstep(.48,1.,u));
    float star=hash(id);
    if(star>.997)c+=cream*(.58+.34*sin(t*6.+star*19382.));
    if(cloudlets(p)>.568&&p.y>.21)c+=vec3(.123,.029,.126);
    for(int i=0;i<3;i++)c=mix(c,vec3(.363,.117,.394)-vec3(.133,.036,.091)*float(i),hill(p,i));
    if(p.y<cityHeight(p.x))c=vec3(.043,.019,.128)+(star>.91?vec3(.97,.52,.29):vec3(0));
    if(p.y<ground){
        float waves=n2(vec2(p.x*36.+sec,p.y*270.));
        c=mix(vec3(.057,.047,.246),vec3(.407,.213,.531),step(.56,waves));
        if(abs(p.x-.5)<.119*waves+.054&&waves>.51)c=waves>.65?cream:orange;
    }
    if(smoke.a>.41)c=mix(c,vec3(.821,.194,.32),.58);
    vec4 g=F(p,3.72);
    float temp=.51*smoke.y+.65*smoke.z+.41*(smoke.y-g.y)+.33*(smoke.z-g.z)+dither;
    vec3 palette[9]=vec3[9](vec3(.048,.017,.125),vec3(.174,.038,.254),vec3(.452,.043,.316),
        vec3(.783,.077,.276),vec3(.987,.212,.18),vec3(1.,.417,.12),vec3(1.,.656,.145),
        vec3(1.,.89,.373),vec3(1.,.984,.798));
    if(g.x>.134)c=palette[0];
    if(smoke.x>.21)c=palette[int(clamp(floor((temp-.14)*11.),0.,8.))];
    if(aureole((p-head)*factor)>.49)c=mix(c,cream,.73);
    if(dustbit(p,.63)>.39)c=cream;
    return c;
}
vec3 cel(){
    float key=floor(sec*12.)/12.;
    float tick=hash(key*12.);
    vec2 p=uv;
    float noise=f2(p*23.+vec2(0.,-key*1.45));
    p+=vec2(noise-.5,f2(p*19.+key*.27)-.5)*.009;
    vec4 g=F(p,3.38),b=F(p,4.43),e=F(p,1.32);
    vec3 ink=vec3(.062,.012,.067);
    vec3 bg=mix(vec3(1.,.579,.176),vec3(.156,.063,.208),smoothstep(.012,.66,p.y));
    vec3 c=mix(bg,vec3(.019,.043,.13),smoothstep(.43,.98,p.y));
    float cloud=cloudlets(p);
    if(cloud>.524)c*=vec3(.68,.64,.82);
    if(cloud>.638)c*=vec3(.64,.52,.66);
    float theta=atan(fromBase.y,fromBase.x);
    float r=length(fromBase);
    float ray0=smoothstep(.34-.11*noise,.91,r)*pow(n2(vec2(theta*188.,tick*16.)),12.);
    c+=ray0*vec3(1.2,.85,.31);
    float vStretch=step(.83,n2(vec2(89.*theta,61.)))*smoothstep(.84,.48,r)*thin(sin(143.*theta),.058);
    c=mix(c,cream,.73*vStretch);
    c=mix(c,vec3(.343,.039,.128),hill(p,0));
    c=mix(c,ink,hill(p,1));
    if(p.y<cityHeight(p.x))c=ink;
    if(p.y<ground){
        c=mix(vec3(.117,.105,.273),vec3(.965,.218,.099),step(.46,n2(vec2(p.x*37.+key,p.y*480.))));
        if(abs(p.x-.5)<.182&&n2(floor(p*vec2(49.,382.)))>.42)c=cream;
    }
    c=mix(c,cream,smoothstep(.83,.04,abs(ringD)*62.)*.73*step(.04,fromBase.y));
    float mass=.46*g.x+.42*e.x+.12*b.x;
    float heat=.57*g.y+.54*g.z+1.09*(g.y-b.y)+.72*(g.z-b.z)+.17*(noise-.5);
    vec3 f=vec3(.211,.041,.116);
    if(heat>.303)f=vec3(.595,.079,.117);
    if(heat>.446)f=vec3(.973,.163,.046);
    if(heat>.59)f=vec3(1.,.453,.044);
    if(heat>.733)f=vec3(1.,.841,.155);
    if(heat>.883)f=vec3(1.,1.,.786);
    if(g.z-b.z<-.056&&heat<.55)f=ink;
    if(mass>.092)c=ink;
    if(mass>.49)c=f;
    float d=g.a+.19*e.a;
    d+=.18*(noise-.52)+.27*(f2(p*41.+vec2(0.,-key))-.5);
    if(d>.28)c=mix(c,ink,.98);
    if(d>.6)c=mix(c,vec3(.493,.123,.091),.97);
    if(d>.95)c=mix(c,vec3(1.,.463,.138),.94);
    float drag=dustbit(p,.66);
    if(drag>.21)c=orange;
    if(drag>.52)c=cream;
    c=mix(c,vec3(1.,.949,.638),aureole(fromHead)*.938);
    return c;
}
#ifdef SPACE_SCENE
vec3 plot(){
    vec3 c=vec3(.012,.026,.057)+grating(screen*16.)*vec3(.013,.051,.079);
    vec2 p=rot(-.265-.057*sin(.27*t))*fromHead/lengthR;
    for(int j=0;j<22;j++){
        float b=float(j)/21.;
        vec2 r=vec2(p.x*.72,p.y-.074*sin(t+.73*float(j)+p.x*11.));
        float d=length(r/vec2(1.,.18+.56*b));
        c+=mix(ice,orange,b)*thin((d-1.)*lengthR,.0012)*.89;
    }
    c+=.28*ice*F(uv,0.).g;
    c+=.72*aureole(fromHead)*vec3(.19,.95,.75);
    return c;
}
#else
vec3 plot(){
    vec2 paper=(uv*vec2(2048.,1024.)-vec2(1024.,196.))/112.;
    vec3 c=vec3(.013,.027,.055);
    c+=vec3(.041,.072,.111)*grating(paper);
    c+=vec3(.021,.028,.05)*grating(paper*4.);
    c+=vec3(.36,.43,.54)*max(thin(paper.x/9.,.00065),thin(paper.y/9.,.00064));
    vec4 g=F(uv,2.62);
    c+=vec3(.024,.054,.052)*g.x;
    float x=fromHead.x/lengthR;
    float h=H/(cam*slope);
    float k=.403+.59*(1.-smoothstep(.82,7.5,t));
    float portion=0.;
    for(int j=0;j<26;j++){
        float v=(float(j)+.5)/26.;
        float w=sqrt(max(0.,1.-sq(2.*v-1.)));
        float q=abs(x)/max(.001,w);
        if(q>1.)continue;
        float wave=.026*sin(18.*x-1.8*t+3.*v)+.019*sin(31.*x+3.1*t);
        float z=lengthR*(k*w+.032*wave)*sqrt(1.-q*q)+lengthR*wave*(1.-q);
        float up=thin(fromHead.y-z,.00112);
        float down=thin(fromHead.y+.78*z,.00104);
        c+=mix(vec3(.016,.61,.756),vec3(.63,.81,.04),v)*up*.86;
        c+=vec3(.88,.28,.148)*down*.96;
    }
    for(int i=0;i<18;i++){
        float v=float(i)/18.;
        float y=(uv.y-base.y)/h;
        float q=.235+.067*cos(.3+5.8*y)+.032*sin(t*2.-24.*y);
        float dx=(v*2.-1.)*q+.035*cos(13.*y+v*4.+t);
        c+=vec3(.68,.096,.31)*thin((x-dx)*lengthR,.00121)*step(0.,y)*step(y,.84);
    }
    c+=(.42+.28*step(fromHead.y,0.))*ice*aureole(fromHead);
    c+=vec3(1.,.55,.12)*thin(uv.y-base.y-.044*exp(-3.*abs(x))*sin(x*65.+t*4.),.0012);
    vec3 data=vec3(.68,.844,.966)*textureLod(equations,uv,.0).r;
    return c+data;
}
#endif
#include print.glsl
void main(){
    vec3 color=vec3(0);
    if(kind==0){
        vec2 q=(uv-vec2(.5,mix(.5,base.y,smoothstep(.32,.75,sec))))*factor;
        float z=.0052+.003*bell((sec-.18)/.05);
        float on=step(.056,sec);
        float trail=bell(q.x/.0014)*smoothstep(.0,.006,q.y)*smoothstep(.076,.0,q.y)*smoothstep(.36,.53,sec);
        color=vec3(1.)*(on*step(max(abs(q.x),abs(q.y)),z)+.36*trail);
    }else if(kind==2||kind==21)color=asciiArt(kind==21);
    else if(kind==3||kind==7||kind==11||kind==13||kind==19||kind==24)color=geom();
    else if(kind==4)color=cel();
    else if(kind==5)color=brushInk();
    else if(kind==6)color=arcade();
    else if(kind==8)color=plot();
    else if(kind==9)color=textureLod(paintMap,uv,.0).rgb;
    else color=printPass();
    frag=vec4(color,1.);
}
