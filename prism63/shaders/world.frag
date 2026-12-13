#version 430
#include common.glsl
#include fire.glsl
vec3 sky(vec3 ro,vec3 rd){
    vec2 q=rd.xy/max(.01,length(rd.xz));
    vec3 sunDir=normalize(-ro+vec3(0,altitude,0));
    float sun=length(sunDir-rd);
    float h=max(0.,rd.y);
    vec3 col=mix(vec3(.121,.195,.261),vec3(.012,.052,.098),smoothstep(-.085,.21,h));
    col=mix(col,vec3(.0015,.004,.021),smoothstep(.09,.58,h));
    col+=vec3(.082,.036,.021)*exp(-h*23.);
    float twilight=1.-.77*level;
    col*=twilight;
    // Cool star field
    vec2 sp=rd.xy*740.;
    float star=hash(floor(sp));
    col+=smoothstep(.996,1.,star)*bell(length(fract(sp)-.5)*3.6)*smoothstep(.028,.32,h)*.48*twilight;
    float bright=exp(-sun*8.);
    col+=hot*(vec3(1.31,.204,.035)*exp(-sun*8.6)+vec3(.322,.057,.007)*exp(-h*10.2-sun*1.4)+vec3(1.1,.27,.08)*bright);
    vec3 base=col;
    // High broken clouds. Each layer intersects its own horizontal plane.
    for(int i=0;i<2;i++){
        float z=((i==0?17.7:8.3)-eye)/max(.007,rd.y+.022);
        if(z>250.)continue;
        vec3 pos=ro+rd*z;
        float dist=length(pos-vec3(0,altitude,0));
        float front=length(pos.xz)-shock*.89;
        vec2 st=pos.xz*vec2(.075,.102)*(1.+float(i)*1.66);
        st+=vec2(1.,.13)*sec*.008;
        st+=.72*f2(st*1.38+24.);
        float f=.74*f2(st)+.26*f2(st*.56+st.y*.017);
        f=.83*f+.17*f2(st*2.2-4.5*pos.xz*inversesqrt(39.+dot(pos.xz,pos.xz)));
        float cut=i==1?.54:.42;
        float den=smoothstep(cut-.092,cut+.15,f);
        den*=smoothstep(-1.2,3.5,front+5.*(f-.45));
        float mark=f2(st+.069*normalize(pos.xz));
        float diffuse=clamp((f-mark)*4.3+.6,.0,1.);
        vec3 cloud=mix(vec3(.114,.157,.181),vec3(.002,.009,.024),sat(.11+den+.11*diffuse))*twilight;
        float edge=1.-smoothstep(cut-.04,cut+.132,f);
        cloud+=vec3(1.365,.218,.026)*hot*(1.53*edge+.61*diffuse+.062)*
            (.025+.82*exp(-dist*.091)+1.52*bright);
        cloud+=flash*vec3(2.4,1.7,.93);
        col=mix(col,cloud,den*smoothstep(250.,71.,z)*.91);
    }
    float haze=f2(rd.xy*7.-sec*.0014);
    col=mix(col,base,.065+.24*sq(haze));
    return col;
}
float ridge(float x){
    float v=0., a=.42;
    for(int i=0;i<8;i++){
        v+=a*abs(2.*n2(vec2(x,82.))-1.);
        x=x*2.067+2.3;a*=.54;
    }
    return v;
}
// City lights below the ridge line, with several depth planes along the coast.
vec3 coast(vec2 q, float x, out float end, out float mask){
    float bank=cam-(10.4+3.2*n2(vec2(x*.27,8.7))+2.8*n2(vec2(x*.66,12.4)));
    float base=-eye/bank;
    float power=1.-smoothstep(-1.7,2.3,shock-length(vec2(cam-bank,q.x*bank))+.77*n2(vec2(9.,x)));
    end=q.y<-.001?-eye/q.y:500.;
    mask=0.;
    vec3 col=vec3(0.);
    float side=smoothstep(2.,25.,abs(x));
    float orange=(.16+.76*exp(-.12*abs(x)))*hot;
    for(int i=0;i<4;i++){
        float a=float(i)/3.;
        float d=cam+11.-a*21.;
        float k=x*.223+17.1*float(i);
        float height=(.57+4.27*side)*(.22+.95*ridge(k)+.28*n2(vec2(k*1.471,7.13)))*(1.32-.72*a);
        float top=(height-eye)/d;
        if(q.y<=top&&q.y>base){
            float n=f2(vec2(k*4.,q.y*38.+32.));
            float rim=sat(1.-(top-q.y)*100.);
            col=mix(vec3(.023,.039,.063),vec3(.002,.006,.012),sqrt(a))*(.45+n*.86);
            col+=vec3(.44,.103,.041)*orange*(.17+rim*.41+n*.38)*(1.12-a);
            col+=vec3(1.,.656,.28)*flash*(1.-.93*a);
            mask=1.;
            end=d;
        }
    }
    if(q.y<base-.001){mask=2.;end=bank;return col;}
    if(q.y>base+.13||q.y<base-.001)return col;
    float land=(q.y-base)*bank;
    float coastHeight=(.04+.12*n2(vec2(x*1.17,237.)));
    float fill=0.;
    for(int j=0;j<4;j++){
        float a=float(j)/3.;
        float width=.085+.077*a;
        float k=x/width+9.378*float(j);
        float r=hash(floor(k)+3.7);
        float h=(.068+.86*pow(hash(floor(k)+15.),5.))*mix(.14,1.,r);
        h+=coastHeight+.04*(1.-a);
        if(fract(k)<.18)h*=.82;
        if(land<h){
            float v=hash(vec2(floor(k),floor(land*56.)));
            col=vec3(.006,.011,.019)*(1.-.58*a)+vec3(.035,.016,.008)*hot*(1.-a);
            vec2 win=vec2(k*6.,land*72.);
            float b=hash(floor(win));
            float l=step(.84+.12*v,b)*step(.39,fract(win.x))*step(.37,fract(win.y));
            col+=mix(vec3(.31,.7,1.24),vec3(1.77,.73,.27),r)*l*(.16+v)*.56*power;
            mask=1.;end=bank+(1.-a)*2.;
        }
    }
    float light=pow(n2(vec2(x*33.,7.)),6.);
    if(land<coastHeight+.04){
        col+=mix(vec3(.26,.67,1.),vec3(2.87,1.27,.31),n2(vec2(x*7.3,1.)))*light*bell((land-.053)*62.)*2.*power;
        mask=1.;end=bank;
    }
    return col;
}
// A thin sheet of vapor condenses over the rising cloud.
vec4 vapor(vec3 ro,vec3 rd, float boundary, bool nearSide, int j){
    float delay=float(j)*3.4+2.6;
    float u=time0-delay;
    float h=5.46+float(j)*3.9+max(0.,u)*.11;
    if(u<0.||rd.y<.006||u>9.||(eye>4.&&j==0))return vec4(0.);
    float r=radius*(.66+.44*(1.-exp(-u*.74)))+max(0.,u-.4)*1.02;
    float fade=smoothstep(0.,.94,u)*smoothstep(10.5,2.9,u);
    float along=-dot(ro.xz,rd.xz)/dot(rd.xz,rd.xz);
    vec4 acc=vec4(0.);
    for(int k=-7;k<=7;k++){
        float z=(h+.024*float(k))/rd.y-eye/rd.y;
        if(z>boundary||z<0.||nearSide!=(z<along))continue;
        vec3 p=ro+z*rd;
        float rad=length(p.xz);
        float noise=fb(p*.41);
        float d=(rad-r+.72*(noise-.5));
        float v=bell(d/(.28+.133*u))*bell(float(k)*.199)*.3333;
        v*=fade*pow(max(0.,fb(p*1.73)*1.69),2.)*.215;
        acc.a+=v;
        acc.rgb+=v*mix(vec3(.67,.41,.276),vec3(2.04,1.07,.55),bell((d+.3)/.6));
    }
    acc.rgb/=max(.001,acc.a);acc.a=sat(acc.a);
    return acc;
}
layout(location=1) out vec4 gbuf;
void main(){
 gbuf=vec4(0.);
    vec3 ro=origin(),rd=ray(uv);
    vec2 q=view(uv);
    float x=q.x*cam-yaw*17.5;
    float end,mask;
    vec3 land=coast(q,x,end,mask);
    if(mask==2.){frag=vec4(0);return;}
    vec3 col=mask==1.?land:sky(ro,rd);
    float zlim=min(end,q.y<-.001?-eye/q.y:500.)*length(vec3(q,-1.));
    if(t>0.){
        vec4 s=column(ro,rd,zlim);
        if(mask==1.&&end<cam-1.)s=vec4(0.,0.,0.,1.);
        for(int j=0;j<2;j++){
            vec4 v=vapor(ro,rd,zlim,false,j);
            col=mix(col,v.rgb,v.a);
        }
        col=col*s.a+s.rgb;
        float opacity=1.-s.a;
        float thermal=log2(1.+s.r*1.3+s.g*.53)*.188;
        float distanceMoment=alongRay/max(.001,opacity);
        gbuf.xyz=vec3(opacity,thermal,opacity*sat(.36+.45*(cam/(-dot(rd.xz,ro.xz/cam))-distanceMoment)/max(.1,radius)));
        for(int j=0;j<2;j++){
            vec4 v=vapor(ro,rd,zlim,true,j);
            col=mix(col,v.rgb,v.a);
        }
        vec4 f=dust(ro,rd,zlim);
        gbuf.w=1.-f.a;col=col*f.a+f.rgb;
        float veil=bell((q.y+.029)*16.)*exp(-abs(q.x)*3.8);
        col+=vec3(.422,.057,.006)*veil*hot;
        float fdist=length(q-vec2(0,(altitude-eye)/cam));
        col+=vec3(1.,.239,.023)*hot*.033*exp(-fdist*4.);
        col+=flash*vec3(10.,7.,4.)*exp(-length(q+vec2(0,eye/cam))*4.);
    }
    frag=vec4(col,1);
}
