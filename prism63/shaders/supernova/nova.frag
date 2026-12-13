#version 430
#include common.glsl
#include supernova/matter.glsl
layout(location=1) out vec4 gbuf;
uniform sampler2D sky;
uniform float blast,pinch;
vec2 q=(uv-vec2(center,horizon))*vec2(2,1);
float size=R/(cam*slope);
float r=length(q);
vec2 unit=q/max(r,.00001);
float a=atan(q.y,q.x);
float x=r/size;
float lum(vec3 c){return dot(c,vec3(.27,.61,.12));}
float striae(vec2 dir,float seed){
    float n=.5*f2(dir*9.+seed)+.32*f2(dir*45.-seed)+.18*f2(dir*115.+seed);
    return pow(max(.03,n*1.73),3.);
}
vec3 hotColor(float temp){
    vec3 ember=vec3(1.,.053,.004);
    vec3 gold=vec3(1.,.338,.027);
    vec3 white=vec3(1.,.893,.536);
    return mix(mix(ember,gold,smoothstep(.13,.68,temp)),white,smoothstep(.59,1.3,temp));
}
vec3 flarePSF(vec2 v,float core){
    float d=length(v);
    float h=core/(core+d);
    vec2 w=rot(.732)*v;
    float s=.84*exp(-abs(v.y)/(.00072+.005*abs(v.x))-abs(v.x)/.214)
            +.55*exp(-abs(v.x)/.00084-abs(v.y)/.085)
            +.37*(exp(-abs(w.y)/.00078-abs(w.x)/.094)+exp(-abs(w.x)/.00084-abs(w.y)/.094));
    return vec3(.6,.81,1.45)*(pow(h,2.6)*6.9+s*.35)+vec3(1.1,1.,.91)*12.*bell(d/core*2.1);
}
vec3 progenitor(vec3 skyColor){
    float t0=sec;
    vec2 v=q/size;
    vec2 outD=unit;
    float flicker=striae(outD,-.071*t0);
    float u=.23*sec+.12*pinch;
    vec3 n=normalize(vec3(v,sqrt(max(.00001,1.-x*x))));
    n.xz=rot(-u)*n.xz;
    n.xy=rot(.32)*n.xy;
    vec3 flow=distort(n*3.9+t0*.12);
    vec3 y=n*5.3+.92*flow;
    y.xy+=.093*vec2(sin(t0*.94+n.y*6.),cos(t0*1.21+n.x*5.));
    y+=.21*distort(y*2.+.08*t0);
    float l=fb(y);
    float e=fb(y*3.7+.053*sec),g=fb(y*11.3+.1*sec);
    float fine=fb(y*38.+t0*.124);
    float cells=curl(y*9.6+.068*t0);
    float vein=(1.-smoothstep(.02,.14,abs(e+.18*g-.582)));
    float fire=.61*l+.38*e+.34*g+.25*fine+.18*cells-.287;
    float ridged=pow(1.-abs(e*2.-1.),8.)*vein;
    float heat=max(.03,.21+1.8*(fire-.44)+.17*ridged);
    float edge=fb(vec3(outD*17.,t0*.8))-.5;
    float disc=1.-smoothstep(.997,1.002,x-edge*.037);
    float rim=exp(-abs(x-1.+.018*edge)*26.);
    float hd=heat*(.86+.34*sqrt(max(0.,1.-x*x)));
    vec3 plasma=hotColor(heat)*(.1+1.72*pow(hd,2.93)+4.7*pow(hd,8.));
    plasma*=.65+.66*smoothstep(.015,.83,fine);
    vec3 color=mix(skyColor,plasma,disc);
    // Twisted coronal curtains and glowing prominences above the limb.
    float z=x-1.;
    vec3 outer=vec3(outD*(6.+1.1*z),2.6*z-.44*sec);
    outer+=distort(outer*1.8)*.78;
    float flareN=fb(outer)+.38*(fb(outer*4.8)-.5);
    float whorl=fb(vec3(outD*24.,4.8*z-.92*sec)+outer*2.2);
    float corona=exp(-max(z,0.)*(11.-5.*flareN))*flicker*(1.-disc);
    float torch=max(0.,(flareN+.28*whorl)-.56);
    color+=vec3(1.,.176,.009)*(rim*(.38+1.2*pow(whorl,2.))+.083*exp(-abs(z)*3.));
    color+=vec3(1.,.115,.008)*(1.36*corona*(.087+15.*torch*torch)+.026*flicker*bell(z*1.87));
    color+=vec3(1.,.41,.056)*smoothstep(.74,.82,flareN+whorl*.12)*corona;
    float shrinking=smoothstep(.20,1.,pinch);
    color=mix(color,color.bgr*vec3(.83,1.3,2.)+disc*vec3(.5,1.,1.5),shrinking);
    color+=flarePSF(q,.008+pinch*.009)*(.018+2.*pinch*pinch);
    // Still and clip overrides can select materials before the native explosion.
    float mask=sat(disc+corona+.24*rim);
    gbuf=vec4(mask,mask*sat(heat),mask*sat(.42+fire),mask*vein);
    return color;
}
vec3 ejecta(vec3 skyColor){
    vec3 col=vec3(0);
    float trans=1.,rear=0.,dust=0.;
    float mature=smoothstep(.1,7.,t);
    float relic=smoothstep(5.,23.5,t);
    float broken=smoothstep(.34,3.3,t);
    float drift=.034*t;
    float ray=striae(unit,.327+.015*t);
    vec2 p2=rot(-tilt())*q;
    float r0=length(p2/vec2(1.17,.845))/size;
    // Emissive and absorbing layers, marched front to back in an expanding frame.
    if(r0<1.69){
        float high=sqrt(2.86-r0*r0);
        float ds=quality;
        float z=high-ds*hash(floor(gl_FragCoord.xy));
        vec3 dp=shellPoint(vec3(0,0,-ds));
        vec3 p=shellPoint(vec3(q/size,z));
        for(int i=0;i<512;i++,p+=dp,z-=ds){
            if(z < -high || trans<.013)break;
            float d=length(p);
            vec3 n=p/max(.0001,d);
            float shape=lobes(n);
            float delta=d-shape;
            float density=0.;
            if(delta>.47||delta<-.835)continue;
            vec3 wp=1.76*p+1.38*n;
            vec3 bias=vec3(2.91+drift*.12,.59-drift*.11,2.7);
            vec3 b=wp+distort(wp*1.33+bias)*.97+bias;
            b+=.22*distort(b*2.7);
            float big=fb(b);
            float m=fb(b*2.8+.83);
            vec4 fine=noise4(b*7.54);
            float micro=fb(21.*b+drift);
            float texN=(big-.5)*.67+(m-.5)*.39+(fine.g-.5)*.32+(micro-.5)*.17;
            float ridge=1.-smoothstep(.012,.135,abs(.5-m-.51*(fine.g-.5)-.14*(micro-.5)));
            float filament=1.-smoothstep(.002,.027,abs(.527-fine.g-.3*(micro-.5)));
            float edge=delta-(.15+.33*broken)*texN;
            float plate=bell(edge*8.7);
            float curve=bell((edge+.035)*26.);
            float ring=bell((edge-.012)*73.);
            float clump=pow(clamp(.54+2.86*texN,.0,1.65),2.27);
            float web=(.104+1.01*ridge+.81*filament)*clump;
            float knots=pow(sat(fine.b+.39*(micro-.41)),3.3);
            float lace=(.19*plate+.54*curve+1.33*ring)*web;
            float inner=bell((edge+.316)*5.64)*(.131*clump+.38*web);
            float tip=bell((delta-.119)*5.2)*pow(sat(.39+2.8*texN),5.)*ridge;
            float heat=sat(.83-d*.41+1.3*texN+.18*micro+.36*knots);
            vec3 amber=hotColor(heat);
            vec3 hydrogen=mix(vec3(.71,.014,.008),vec3(1.24,.34,.034),sat(.4+texN*2.9));
            vec3 oxygen=mix(vec3(.006,.122,.87),vec3(.09,1.06,1.36),smoothstep(-.16,.21,texN));
            float cool=smoothstep(-.32,.24,n.y*.33+n.z*.23+.24*sin(4.*n.x)+(.4-big)*1.3);
            vec3 rim=mix(hydrogen,oxygen,cool);
            vec3 shell=mix(amber,rim,relic*.91);
            vec3 body=mix(amber,mix(oxygen,vec3(.46,.046,.39),.63*cool),.91*mature);
            vec3 emit=shell*(lace+(.26+.5*relic)*tip+plate*.91*knots*clump);
            emit+=body*inner*(.45+.48*relic);
            emit+=mix(amber,vec3(.28,.86,1.),relic)*pow(knots,3.)*plate*clump*5.;
            emit+=vec3(.034,.108,.39)*bell((edge+.25)*2.7)*.078*clump;
            float fog=(.54*plate*clump+.32*inner+lace*.42);
            float obsc=bell((edge-.085)*6.6)*pow(sat(.4+3.87*(big-.45)-.34*m+.87*(micro-.5)),2.)*broken;
            float opacity=(fog*5.4+obsc*9.)*ds;
            float light=trans*ds*(12.1-3.93*relic);
            col+=light*emit;
            rear+=light*lace*sat(.53+.49*z);
            dust+=trans*obsc*ds*4.;
            trans*=exp(-opacity);
        }
    }
    float hollow=smoothstep(.0,.6,r0);
    col*=mix(1.,(.21+.83*hollow),mature);
    float front=1.+.33*exp(-.41*t)+.158*smoothstep(.24,3.,t);
    float starburst=exp(-t*.67);
    // Forward shock and the oblique equatorial band of circumstellar material.
    float noise=f2(unit*11.+.18*t);
    float w=r0-front-(.009+.043*mature)*(noise-.5);
    float foam=bell(w*157.)+.18*bell(w*37.);
    col+=vec3(.19,.51,1.)*foam*(.052+.86*starburst)*ray;
    float Rw=.286*(1.-exp(-t*2.51))+.38*t;
    float wd=r-Rw;
    col+=vec3(.27,.657,1.34)*(1.24*bell(wd/.0032)+.26*bell(wd/.022))*exp(-.98*t);
    float extR=1.42+.24*exp(-t*.49);
    float tor=length(p2/vec2(1.,.245+.07*relic))/size;
    float u=tor-extR;
    float kn=fb(vec3(p2/size*vec2(5.,21.),t*.045));
    float seam=bell((u+(kn-.5)*.062)*85.)+.235*bell(u*21.);
    float det=pow(sat(kn-.25+fb(vec3(49.*p2/size,t*.09))*.3),2.1);
    vec3 ringLight=mix(vec3(1.,.36,.096),vec3(.46,.72,1.1),relic);
    col+=ringLight*seam*det*(2.64+1.92*relic)*(.18+.82*sat(trans+.64*step(0.,-p2.y)));
    float blasts=(.14+ray*.25)*exp(-x*1.15);
    vec3 scatter=mix(vec3(1.,.354,.077),vec3(.161,.383,1.),mature);
    col+=scatter*blasts*(.25+6.37*starburst+.049*relic)*(.18+.82*trans);
    float spike=bell(p2.y/(.004+.045*abs(p2.x)))*exp(-abs(p2.x)/(.25+size));
    col+=vec3(.156,.487,1.)*spike*(.036+.29*starburst);
    float pulse=bell((t-21.51)/.297);
    float opening=smoothstep(21.26,21.81,t);
    float spin=.5+.5*cos(t*5.1);
    // The final flare travels through the knots of the rim, then fades.
    float since=t-21.51;
    float frontR=.025+max(since,0.)*.944;
    float echo=frontR-r0-.13*(noise-.5);
    float trail=bell(echo*3.64)*opening;
    float ribbon=bell((echo+.034)*17.)*opening;
    col*=1.+trail*.61;
    col+=vec3(.05,.52,1.62)*(ribbon*.43+trail*.21)*(rear*.41+.31*sat(1.-trans));
    col+=vec3(.08,.23,.63)*bell((echo-.03)*48.)*.048*opening*(.1+max(0.,ray));
    col*=1.-.18*smoothstep(23.,25.8,t);

    vec2 shaft=rot(.16*sin(t*.72))*p2;
    float y=abs(shaft.y);
    float jet=bell(shaft.x/(.0025+.034*y))*exp(-y*9.2);
    float beam=bell(shaft.x/(.004+.102*y))*exp(-y*5.3);
    col+=vec3(.06,.48,1.42)*(jet*1.49+beam*.52)*opening*(.24+.61*spin+pulse);
    col+=vec3(.085,.343,1.07)*pulse*.42*bell(length(p2)*4.37);
    col+=flarePSF(q,.0051+.033*starburst+.005*pulse)*(1.033+.074*sin(t*11.)+4.1*starburst+4.1*opening+4.81*pulse);
    col+=vec3(.043,.155,.52)*bell(r/(size*.27+.011))*(.55+.2*sin(t*4.));
    // Early shock breakout falls off continuously, leaving a blue-white stellar remnant.
    float glare=exp(-t*5.8);
    col+=glare*vec3(.85,.95,1.27)*(23.*exp(-r*5.)+2.61*exp(-r*2.41)*ray);
    col+=vec3(.48,.68,1.6)*exp(-abs(q.y)*122.)*exp(-abs(q.x)*1.77)*(5.2*exp(-2.*t)+.095);
    float v=lum(col);
    float density=sat(1.-trans);
    float alpha=sat(.78*density+.74*sqrt(v));
    gbuf=vec4(alpha,sat(.64*log(1.+v*3.42)+.13*alpha),sat(.27*density+.83*rear+.28*sqrt(v)),sat(.63*dust+.52*seam*det));
    return col+skyColor*trans;
}
void main(){
    vec2 s=(uv-.5)*(.92+.032*cos(.227*sec)+.044*smoothstep(22.61,25.81,t))+.5+vec2(.016*sin(sec*.118),.003*sin(.73*sec));
    vec3 bg=textureLod(sky,s,0.).rgb;
    bg*=mix(.31,.746,smoothstep(320.,1140.,res.y))*(1.-.714*pinch*(1.-blast));
    gbuf=vec4(0.);
    vec3 col;
    if(blast<.5)col=progenitor(bg);
    else col=ejecta(bg);
    frag=vec4(max(vec3(.0),col),1.);
}
