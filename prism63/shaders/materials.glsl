vec3 radiograph(){
    vec3 c=vec3(.003,.029,.083)+.029*grating(screen*18.)*ice;
    float m=edgeMask(uv,.004,1.);
    float t=edgeMask(uv,.013,2.5);
    float z=sat(1.37*f.b-.16);
    float ribs=sin(121.*(uv.y+.25*sq(fromBase.x)+.089*z));
    c+=vec3(.035,.212,.407)*z+vec3(.124,.49,.75)*t;
    c+=vec3(.53,.91,1.)*(.86*m+.21*pow(abs(ribs),11.)*z);
    c+=.81*vec3(1.,.199,.072)*edgeMask(uv+.005,.006,2.);
    c+=.29*ice*max(thin(uv.x-.5,.0009),thin(uv.y-head.y,.0009));
    return c+ice*.31*aureole(fromHead);
}
vec3 slices(){
    vec3 c=vec3(.016,.037,.094)+.091*ice*groundGrid(uv,1.);
    float x=fromBase.x;
    for(int i=0;i<27;i++){
        float k=(float(i)+.14*phase)/26.;
        float y=base.y+(head.y-base.y+.594*lengthR)*k;
        float h=y-head.y;
        float r=lengthR;
        float radiusX=max((.047+.071*sq(k*2.2-.53))*smoothstep(.72,.48,k),r*sqrt(max(.006,1.-sq(h/(r*.61)))));
        radiusX*=.98+.054*sin(float(i)*1.96+clock);
        float d=length(vec2(x,(uv.y-y)*4.8))/radiusX;
        float a=atan(x,4.8*(uv.y-y));
        d+=.061*sin(6.*a-3.*clock+9.1*k)+.036*sin(11.*a+clock-13.*k);
        vec3 g=.6+.486*cos(vec3(.0,2.13,4.2)+6.4*k);
        float light=sat(.58-.38*cos(a+.72));
        c=mix(c,g*light*.52,.65*smoothstep(1.,.96,d));
        c+=g*thin((d-1.)*radiusX,.005)*(.71+light);
    }
    return c+.19*dustbit(uv,.873)*ice;
}
vec3 chart(){
    vec2 p=uv*factor*36.;
    vec4 v=mosaic(p);
    vec2 pt=v.xy/36./factor;
    float hu=F(pt,2.).x;
    float sky=night();
    float a=hash(v.xy);
    vec3 c=vec3(.006,.014,.061)+vec3(.021,.073,.157)*flick;
    c+=vec3(.072,.083,.179)*f.x;
    c+=.49*sky;
    vec2 q=p-v.xy;
    vec3 hue=mix(vec3(.34,.669,1.2),vec3(1.,.72,.257),hash(v.xy+147.));
    float star=bell(length(q)*mix(28.,6.,a));
    star+=.56*bell(q.x*36.)*bell(q.y*2.6)*step(.85,a)+.62*bell(q.y*36.)*bell(q.x*2.6)*step(.85,a);
    float links=0.;
    for(int j=0;j<4;j++){
        vec2 v2=floor(v.xy)+vec2(j%2,j/2);
        v2+=.164+.677*vec2(hash(v2),hash(v2+.411));
        vec2 d=v2-v.xy;
        if(length(d)<.01)continue;
        float s=clamp(dot(q,d)/dot(d,d),0.,1.);
        links+=thin(length(q-d*s)/36.,.00069);
    }
    c+=hue*(star*(.34+2.3*hu)+.51*links*hu);
    c+=gold*edgeMask(uv,.004,3.)+.14*aureole(fromHead);
    c+=ice*.186*(line(dist*6.)+thin(fromHead.x,.0009));
    return c;
}
vec3 scope(){
    vec3 c=vec3(.007,.036,.027)+vec3(.006,.094,.065)*grating(screen*12.);
    float u=floor(uv.y*84.);
    for(int j=-9;j<2;j++){
        float y=(u+float(j))/84.;
        vec4 g=F(vec2(uv.x,y),1.92);
        float wave=sin(fromBase.x*102.+sec*15.+y*21.)*.009+.008*sin(211.*fromBase.x+clock*5.);
        float v=y+fireVal(g)*.094+wave*g.x;
        vec3 beam=mix(vec3(.052,.293,.197),vec3(.127,1.327,.631),g.x);
        c*=1.-.45*smoothstep(.001,-.001,uv.y-v);
        c+=beam*thin(uv.y-v,.00165);
    }
    c+=.19*vec3(.57,1.,.15)*bell((uv.x-fract(.78*clock))*29.);
    return c;
}
vec3 diodes(){
    vec2 p=uv*factor*91.;
    p.x+=.5*mod(floor(p.y),2.);
    vec2 pt=floor(p)+.5;
    pt.x-=.5*mod(floor(p.y),2.);
    pt/=91.*factor;
    vec4 g=F(pt,2.);
    float d=length(fract(p)-.5);
    float k=smoothstep(.468,.372,d);
    float x=sat(.14*flick+.73*g.x+.41*g.g+.14*g.a);
    vec3 color=mix(vec3(.151,.054,.044),vec3(1.27,.071,.016),smoothstep(.13,.51,x));
    color=mix(color,vec3(1.41,1.17,.28),smoothstep(.68,1.06,x));
    float spec=bell(length(fract(p)-vec2(.39,.59))*8.);
    return vec3(.03,.012,.018)+k*(color*(1.1-.74*d)+spec*.24);
}
float glyph(int code,vec2 p){
    return textureLod(glyphs,(vec2(code%16,7-code/16)+p)/vec2(16.,8.),clamp(1.21-ratio,0.,5.)).r;
}
vec3 tape(){
    float y=floor(uv.y*447.);
    float k=.012*bell((uv.y-fract(clock*2.))*36.)+.006*(hash(y+sec)-.5);
    vec2 v=uv+vec2(k,0.);
    vec3 c=mix(vec3(.09,.095,.284),vec3(.859,.355,.225),sat(flick*.74+halo*.38));
    c=hills(c,vec3(.177,.099,.236));
    c=mix(c,vec3(1.39,.581,.04)*fireVal(F(v,1.8))+.231,F(v,2.).x);
    c.r+=.48*F(v+.006,1.).x;c.b+=.4*F(v-.007,1.).x;
    c*=.812+.181*sin(uv.y*2738.);
    c+=.156*(fracNoise-.5)+.111*hash(vec2(y,clock));
    vec2 a=abs(screen);
    c+=.81*thin(max(a.x,2.*a.y)-.87,.003)*max(step(.744,a.x),step(.374,a.y))*step(.74,a.x)*step(.35,a.y);
    vec2 q=(uv-vec2(.72,.102))*vec2(66.,19.);
    int j=int(floor(q.x));
    int h=int(clock*100.);
    int d[8]=int[8](48,48,58,48+h/1000,48+h/100%10,58,48+h/10%10,48+h%10);
    if(q.y>=0.&&q.y<1.&&j>=0&&j<8)c+=vec3(glyph(d[j],fract(q)));
    float kDot=length((uv-vec2(.115,.819))*factor);
    c=mix(c,vec3(1.,.061,.016),smoothstep(.025,.022,kDot));
    return c;
}
vec3 chalkboard(){
    vec2 v=uv+.005*(vec2(f2(screen*61.),f2(71.*screen))-.5);
    vec4 g=F(v,2.);
    float dust=hash(floor(screen*667.));
    vec3 chalk=vec3(.977,.943,.789);
    vec3 c=vec3(.024,.149,.109)+.167*flick+.079*(dust-.5);
    c+=chalk*(edgeMask(v,.009,2.)*1.29+.68*aureole(fromHead))*(.29+.93*dust);
    c+=vec3(.988,.627,.289)*smoothstep(.096,.667,fireVal(g))*(.06+.72*line((v.x+.47*v.y)*119.));
    c+=.48*chalk*thin(uv.y-mountains(v,0),.0025);
    return c;
}
vec3 glitch(){
    float k=floor(uv.y*52.);
    float d=hash(vec2(floor(uv.x*17.),k+clock));
    float x=hash(k+frameIndex)-.5;
    vec2 v=uv+vec2(.168*x*step(.58,d),.0);
    vec4 g=F(v,0.);
    vec3 c=vec3(.106,.038,.206)+.086*hash(floor(v*317.))+.463*g.x;
    c.r+=F(v+vec2(.068*x+.013,0.),1.).r*.72;
    c.gb+=F(v-vec2(.077*x,0.),1.).rg*.48;
    if(d>.86)c=c.gbr*.476+vec3(.05,.79,.73)*pow(d,13.);
    c*=.78+.21*sin(1901.*uv.y);
    return c;
}
vec3 curtains(){
    float x=uv.x+.08*sin(uv.y*3.+clock*.43)+.15*f2(vec2(uv.x*3.,uv.y*.7));
    float y=uv.y-.5-.176*sin(x*9.+.51*clock)-.07*sin(x*21.);
    float stripe=f2(vec2(x*184.-clock*1.32,uv.y*3.3));
    vec3 c=vec3(.013,.016,.091)+.61*night();
    vec3 tint=mix(vec3(.46,.109,.917),vec3(.019,1.24,.614),smoothstep(.0,.51,.29+.24*cos(12.*x)+y));
    c+=tint*pow(stripe,1.56)*(bell(y*3.)*.91+.91*f.x);
    c+=vec3(.119,1.036,.831)*edgeMask(uv,.006,1.)+.26*ice*heat;
    c+=.31*ice*aureole(fromHead);
    return hills(c,dusk);
}
vec3 terrazzo(){
    vec2 p=uv*factor*71.;
    p+=vec2(.66,.41)*sin(.35*p.yx+2.67*F(uv,4.).x);
    vec2 g=floor(p);
    float h=hash(g);
    vec2 delta=rot((h-.5)*.49)*(fract(p)-.5);
    float tile=max(abs(delta.x),abs(delta.y));
    vec4 body=F((g+.5)/71./factor,3.);
    vec3 col=mix(vec3(.141,.264,.289),vec3(.54,.808,.79),smoothstep(.16,1.,h)*flick);
    vec3 sunny=mix(vec3(.743,.164,.059),vec3(1.,.869,.491),sat(.33*h+.81*fireVal(body)));
    col=mix(col,sunny,smoothstep(.08,.36,body.x));
    col*=.89+.16*h+.21*pow(flick,2.);
    col+=.19*thin((tile-.394)/71.,.0007)*step(delta.x,delta.y);
    return mix(vec3(.925,.821,.651)*.78,col,smoothstep(.476,.412,tile));
}
vec3 opart(){
    float wave=dist*40.+.8*sin(7.*angle+dist*22.-clock)+2.7*F(uv,3.4).b+.19*sec;
    float crease=sin(wave*tau)+.68*(1.-2.*f.x);
    float s=smoothstep(-.12,.12,crease);
    return mix(vec3(.017,.009,.038),cream,s)+edgeMask(uv,.004,2.)*orange;
}
vec3 julia(){
    vec2 p=rot(.1*clock)*fromHead*2.51;
    vec2 c=vec2(-.792,.15+.032*cos(clock))+.028*vec2(f.b,heat);
    float z=1.,h=0.;
    for(int i=0;i<38;i++){
        p=vec2(p.x*p.x-p.y*p.y,2.*p.x*p.y)+c;
        z=min(z,abs(length(p)-.58));
        if(dot(p,p)>31.)break;
        h+=1.;
    }
    vec3 tint=.52+.47*cos(.16*h+vec3(.0,2.,4.)+.41*clock);
    vec3 col=vec3(.043,.006,.093)+tint*(.19+.48*ink+.79*exp(-42.*z))+.59*gold*heat;
    return col+ice*edgeMask(uv,.007,2.);
}
vec3 desert(){
    vec3 c=mix(vec3(1.,.702,.33),vec3(.678,.178,.072),uv.y);
    c=mix(c,cream,smoothstep(.118,.116,length((uv-vec2(.283,.661))*factor)));
    c=mix(c,mix(vec3(.577,.121,.049),cream,f.y),f.x);
    for(int i=0;i<23;i++){
        float k=float(i)/23.;
        float h=.057+.098*abs(fromBase.x)+(.58+sin(5.4*uv.x+7.*k))*.037-.36*k;
        h+=.342*sq(abs(fromBase.x))*(1.-k)+.137*ink*(.54+.44*sin(5.*k));
        h+=.077*f2(vec2(uv.x*2.-clock*.027,k*4.));
        vec3 layer=mix(vec3(.911,.396,.109),vec3(.137,.018,.068),k);
        c=mix(c,layer,smoothstep(.002,-.002,uv.y-h));
        c+=.51*gold*thin(uv.y-h,.0015);
    }
    return c+.093*(fracNoise-.5);
}
vec3 record(){
    float groove=dist*267.+.38*F(uv,3.).b;
    vec3 c=vec3(.019,.021,.034)+.165*line(groove);
    float shine=pow(abs(cos(angle+.38*clock)),27.);
    c+=.53*(.5+.46*cos(dist*34.+vec3(0.,2.1,4.22)))*shine;
    c+=.44*ice*edgeMask(uv,.006,1.)+.29*cream*heat;
    if(dist<.146)c=mix(vec3(.973,.254,.081),vec3(.06,.041,.071),step(.0,cos(angle*14.+81.*dist)));
    if(dist<.017)c=cream;
    c+=gold*(thin(dist-.147,.003)+thin(dist-.485,.0018));
    return c;
}
vec3 eclipse(){
    vec2 p=fromHead*vec2(1.,1.31);
    float r=length(p);
    float a=atan(p.y,p.x);
    float diff=r-.923*lengthR;
    vec3 c=vec3(.022,.014,.043)+.37*night();
    float q=f2(vec2(28.*a,r*8.-clock*1.29));
    float sparks=exp(-max(0.,diff)*(6.+32.*(1.-q)));
    c+=vec3(1.839,.513,.066)*sparks*(.25+1.13*q)*smoothstep(-.038,.02,diff);
    c=mix(c,vec3(.034,.009,.024),smoothstep(.002,-.002,diff));
    c+=vec3(1.02,.446,.143)*edgeMask(uv,.005,2.);
    c+=vec3(2.,1.53,.683)*bell(diff*131.);
    float equator=fromHead.y+.095*fromHead.x+.08*length(fromHead);
    c+=vec3(1.,.47,.068)*(.171*bell(equator*29.)+bell(equator*392.))*smoothstep(.09,.39,r);
    c+=.76*orange*ink*smoothstep(-.16,-.31,fromHead.y);
    return c;
}
vec3 material(){
    if(kind==44)return radiograph();
    if(kind==45)return slices();
    if(kind==46)return chart();
    if(kind==47)return scope();
    if(kind==48)return diodes();
    if(kind==49)return tape();
    if(kind==51)return chalkboard();
    if(kind==52)return glitch();
    if(kind==53)return curtains();
    if(kind==55)return terrazzo();
    if(kind==57)return opart();
    if(kind==58)return julia();
    if(kind==59)return desert();
    if(kind==61)return record();
    return eclipse();
}
