/* OCULUS VI: monolithic cybernetic architecture, anatomical orbital socket and optics. */
(function(root){
 'use strict';
 const R=227, DEPTH=650, MAX_SLOPE=.36;
 // The mouse is mapped to a virtual plane in front of the centre.
 // x and y are the projected displacement of the pole, in SVG units.
 function aim(dx,dy){
  const scale=Math.min(1,MAX_SLOPE*DEPTH/(Math.hypot(dx,dy)||1));
  const X=dx*scale,Y=dy*scale,L=Math.hypot(X,Y,DEPTH);
  return [R*X/L,R*Y/L];
 }
 function direction(x,y){
  let a=x/R,b=-y/R;
  const n=Math.hypot(a,b);
  if(n>.95){a*=.95/n;b*=.95/n;}
  return [a,b,Math.sqrt(Math.max(0,1-a*a-b*b))];
 }
 const vertex='attribute vec2 p; void main(){gl_Position=vec4(p,0.,1.);}';
 const fragment=String.raw`
 precision highp float;
 uniform vec2 resolution;
 uniform vec3 gaze;
 uniform float pupil;
 uniform float cyber;
 uniform float blink;
 uniform float voice;
 const float R=227.;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);}
 const vec3 LIGHT=vec3(-.386,.544,.746);
 float morph(float u){return smoothstep(u-.17,u+.17,cyber*1.34-.17);}
 vec3 metal(vec3 base,vec3 n,float rough){
  vec3 H=normalize(LIGHT+vec3(0.,0.,1.));
  return base*(.28+.72*max(dot(n,LIGHT),0.))+vec3(.75,.62,.44)*pow(max(dot(n,H),0.),mix(110.,14.,rough))*.4;
 }
 void face(vec2 p,vec3 A,vec3 B,vec3 C,inout float depth,inout vec3 col){
  vec3 N=cross(B-A,C-A);
  if(abs(N.z)<.00001)return;
  float z=A.z-dot(N.xy,p-A.xy)/N.z;
  if(z<=depth)return;
  vec3 P=vec3(p,z),v=B-A,w=C-A,d=P-A;
  float vv=dot(v,v),ww=dot(w,w),vw=dot(v,w),den=vv*ww-vw*vw;
  float u=(ww*dot(v,d)-vw*dot(w,d))/den;
  float t=(vv*dot(w,d)-vw*dot(v,d))/den;
  float edge=min(min(u,t),1.-u-t);
  if(edge<0.)return;
  vec3 n=normalize(N*sign(N.z));
  vec3 h=normalize(B-A),up=normalize(cross(n,h));
  vec2 st=vec2(dot(P,h),dot(P,up));
  // Monolithic coated alloy, sparse precision-machined inlays. No masonry.
  float grit=noise(st*170.)*.65+noise(st*48.)*.35;
  float brush=noise(vec2(st.x*9.,st.y*245.));
  vec3 substrate=mix(vec3(.032,.039,.048),vec3(.18,.20,.225),.24+.28*grit+.18*brush);
  float inset=1.-smoothstep(.007,.021,abs(edge-.074));
  float fineLine=1.-smoothstep(.002,.006,abs(edge-.10));
  float armor=smoothstep(.03,.055,edge)*(1.-smoothstep(.073,.092,edge));
  substrate=mix(substrate,vec3(.075,.085,.097),armor*.85);
  substrate*=1.-.75*inset;
  vec3 bevel=normalize(mix(n,normalize(vec3(p.x*.22,p.y*.16,1.)),1.-smoothstep(0.,.028,edge)));
  col=metal(substrate,bevel,.38);
  col+=vec3(.03,.31,.52)*fineLine*(.65+.35*cyber);
  if(edge<.013)col=mix(col,vec3(.48,.52,.56)*(.32+.68*max(dot(n,LIGHT),0.)),.75);
  depth=z;
 }
 void main(){
  vec2 uv=gl_FragCoord.xy/resolution;
  vec2 p=(uv*vec2(720.,510.)-vec2(360.,269.))/R;
  float depth=-100.;
  vec3 back=mix(vec3(.015,.020,.027),vec3(.045,.065,.09),max(0.,1.-length(p)*.65));
  back*=.92+.08*noise(p*170.);
  vec3 scene=back;
  vec3 A=vec3(-.045,.94,-.66),B=vec3(-1.36,-.84,-.74),C=vec3(.22,-.91,-.10),D=vec3(1.39,-.73,-.84),E=vec3(.05,-.56,-1.64);
  face(p,A,B,E,depth,scene);face(p,A,E,D,depth,scene);
  face(p,A,B,C,depth,scene);face(p,A,C,D,depth,scene);
  face(p,B,C,D,depth,scene);face(p,B,D,E,depth,scene);
  // Eye socket and shell are concentric curved surfaces, trimmed by lid boundaries.
  float ux=abs(p.x)/.985;
  float envelope=pow(max(0.,1.-ux*ux),.70);
  float outerTop=.61*envelope,outerBottom=-.49*envelope;
  if(ux>=1.||p.y>outerTop||p.y<outerBottom){gl_FragColor=vec4(scene,1.);return;}
  float rr=dot(p,p);
  float top=mix((.385+.055*p.x)*envelope,-.065*envelope,blink);
  float bottom=mix((-.28+.032*p.x)*envelope,-.065*envelope,blink);
  float shellZ=sqrt(max(0.,1.075*1.075-rr));
  vec3 shellNormal=normalize(vec3(p,shellZ));
  bool isLid=p.y>=top||p.y<=bottom;
  if(isLid){
   float seam=min(abs(p.y-top),abs(p.y-bottom));
   // Sculpted organic folds become interlocking dark alloy plates.
   float side=p.y>=top?1.:-1.;
   float fold=(p.y-(side>0.?top:bottom))*side;
   float crease=exp(-pow(abs((fold-.085)*34.),2.));
   float rimLine=exp(-pow(abs((seam-.012)*100.),2.));
   float pores=noise(p*245.)*.6+noise(p*84.)*.4;
   float fineWrinkle=sin(p.x*34.+fold*85.+noise(p*28.)*5.);
   vec3 flesh=mix(vec3(.17,.067,.052),vec3(.55,.35,.27),.40+.24*pores);
   flesh*=1.-.53*crease+.06*fineWrinkle;
   flesh=mix(flesh,vec3(.42,.14,.12),rimLine*.65);
   vec3 lidNormal=normalize(shellNormal+vec3(0.,side*(.10-.24*crease),.04*pores));
   vec3 organic=flesh*(.36+.64*max(dot(lidNormal,LIGHT),0.));
   float segment=abs(fract((p.x+.035*side)*5.5)-.5);
   float cuts=1.-smoothstep(.018,.049,segment);
   vec3 alloy=mix(vec3(.052,.060,.073),vec3(.28,.31,.34),.27+.38*pores);
   alloy*=1.-.74*cuts;
   alloy=mix(alloy,vec3(.015,.021,.03),crease*.70);
   vec3 machine=metal(alloy,lidNormal,.31)+vec3(.04,.40,.65)*rimLine*(.38+.62*voice);
   float piv=length(vec2(abs(p.x)-.865,p.y+.005));
   if(piv<.055){machine=metal(mix(vec3(.035,.045,.055),vec3(.47,.52,.56),smoothstep(.018,.028,piv)),shellNormal,.23);}
   float phase=morph((p.x+1.)*.5);
   vec3 outc=mix(organic,machine,phase);
   gl_FragColor=vec4(outc,1.);return;
  }
  if(rr>=1.){gl_FragColor=vec4(scene,1.);return;}
  // Exact orthographic ray/sphere intersection, in world coordinates.
  vec3 n=vec3(p,sqrt(1.-rr));
  // Orthonormal basis: minimal rotation taking the original optical axis to gaze.
  float k=1./(1.+gaze.z);
  vec3 ex=vec3(1.-gaze.x*gaze.x*k,-gaze.x*gaze.y*k,-gaze.x);
  vec3 ey=vec3(-gaze.x*gaze.y*k,1.-gaze.y*gaze.y*k,-gaze.y);
  vec3 q=vec3(dot(n,ex),dot(n,ey),dot(n,gaze));
  float rad=length(q.xy),ang=atan(q.y,q.x);
  float tissue=noise(q.xy*35.)*.55+noise(q.xy*112.)*.25+noise(q.xy*260.)*.2;
  vec3 ivory=mix(vec3(.57,.48,.43),vec3(.94,.91,.86),.63+.29*tissue);
  float veins=1.-smoothstep(.017,.055,abs(sin(ang*13.+noise(q.xy*12.)*5.+rad*9.)));
  float branches=1.-smoothstep(.025,.075,abs(sin(ang*29.+noise(q.xy*19.)*7.-rad*15.)));
  float vascular=(veins*.22+branches*.07)*smoothstep(.40,.85,rad);
  vec3 col=mix(ivory,vec3(.40,.10,.09),vascular);
  // A travelling boundary replaces biological tissue by curved alloy panels.
  float phase=morph((q.x+1.)*.5);
  vec2 panelUV=vec2(ang*3.82,rad*9.);
  vec2 grid=fract(panelUV);
  float joint=1.-smoothstep(.025,.065,min(min(grid.x,1.-grid.x),min(grid.y,1.-grid.y)));
  vec3 alloy=mix(vec3(.11,.15,.17),vec3(.46,.51,.53),.24+.54*tissue);
  alloy*=1.-.67*joint;
  float etched=(1.-smoothstep(.015,.055,abs(grid.x-.5)))*step(.18,grid.y)*step(grid.y,.82);
  alloy+=vec3(.03,.24,.31)*etched*.65;
  col=mix(col,alloy,phase);
  float irisRadius=.374;
  if(q.z>0.){
   float t=clamp(rad/irisRadius,0.,1.);
   float fibers=sin(ang*178.+t*9.+noise(vec2(ang*29.,t*19.))*6.);
   float wide=sin(ang*62.+t*18.+noise(vec2(ang*14.,t*13.))*4.);
   float pigment=clamp(.48+.22*fibers+.16*wide+.18*(noise(vec2(ang*90.,t*42.))-.5),0.,1.);
   vec3 iris=mix(vec3(.13,.065,.037),vec3(.72,.49,.25),pigment);
   iris=mix(iris,vec3(.11,.065,.05),smoothstep(.83,1.,t)*.85);
   float collar=exp(-pow(abs((t-.53-.027*sin(ang*13.)-.019*sin(ang*27.))*48.),2.));
   iris*=1.-.39*collar;
   float ring=exp(-pow(abs((t-.77-.02*sin(ang*17.))*51.),2.));
   iris*=1.-.27*ring;
   float pupilMask=1.-smoothstep(pupil-.004,pupil+.004,rad);
   iris=mix(iris,vec3(.018,.012,.009),pupilMask);
   float circuits=0.;
   circuits+=exp(-pow(abs((t-.91)*175.),2.))*step(.15,sin(ang*16.));
   circuits+=exp(-pow(abs((t-.68)*150.),2.))*step(.15,sin(ang*9.));
   circuits+=exp(-pow(abs((t-.48)*135.),2.))*step(.0,sin(ang*6.));
   float blades=sin(ang*12.+t*4.);
   vec3 mechanical=mix(vec3(.055,.078,.092),vec3(.33,.40,.44),.47+.31*blades);
   mechanical*=1.-.60*(1.-smoothstep(.03,.10,abs(blades)));
   mechanical=mix(mechanical,vec3(.018,.026,.032),pupilMask);
   mechanical+=vec3(.10,.62,.80)*circuits*(1.-pupilMask)*.68;
   iris=mix(iris,mechanical,phase);
   col=mix(col,iris,1.-smoothstep(irisRadius-.005,irisRadius+.005,rad));
  }
  vec3 light=normalize(LIGHT);
  float diffuse=.37+.63*max(dot(n,light),0.);
  float rim=pow(1.-n.z,2.);
  col=col*diffuse*(1.-.34*rim);
  // Fixed environmental reflection on the curved corneal surface.
  vec3 halfv=normalize(light+vec3(0.,0.,1.));
  float spec=pow(max(dot(n,halfv),0.),340.);
  float sheen=pow(max(dot(n,halfv),0.),22.);
  col+=vec3(.92,.97,1.)*(spec*.42+sheen*.065);
  // A separate protruding optical assembly intersects the same camera rays.
  // Its plane is fixed to the rotating globe, not the screen.
  float capZ=(1.018-dot(p,gaze.xy))/gaze.z;
  vec3 cap=vec3(p,capZ);
  vec2 lens=vec2(dot(cap,ex),dot(cap,ey));
  float lr=length(lens),la=atan(lens.y,lens.x);
  float capPhase=morph((lens.x+1.)*.5);
  if(lr<.382&&capZ>n.z&&capPhase>.001){
   float ringOuter=smoothstep(.295,.32,lr);
   float ridge=1.-smoothstep(.002,.011,abs(lr-.354));
   float facets=.54+.29*sin(la*16.+lr*19.);
   vec3 lensCol=mix(vec3(.012,.027,.039),vec3(.24,.30,.34),ringOuter*.9+(.1+.1*facets)*(1.-ringOuter));
   lensCol+=vec3(.31,.44,.49)*ridge*.44;
   float segments=(1.-smoothstep(.002,.006,abs(lr-.331)))*step(.17,sin(la*16.));
   lensCol+=vec3(.05,.63,.94)*segments*(1.+voice*.85);
   float lensGlow=exp(-pow(abs((lr-.19)*36.),2.));
   lensCol+=vec3(.045,.31,.52)*lensGlow;
   lensCol=mix(lensCol,vec3(.009,.014,.021),1.-smoothstep(pupil-.004,pupil+.004,lr));
   vec3 lensN=normalize(gaze+ex*lens.x*.95+ey*lens.y*.95);
   lensCol=metal(lensCol,lensN,.15)+vec3(.09,.17,.22)*pow(max(dot(lensN,halfv),0.),75.);
   col=mix(col,lensCol,capPhase);
  }
  gl_FragColor=vec4(clamp(col,0.,1.),1.);
 }
`;
 function mount(panel){
  const canvas=panel.querySelector('[data-oculus-canvas]');
  if(!canvas)return null;
  let gl,program,buffer,uniforms;
  function compile(type,src){
   const shader=gl.createShader(type);gl.shaderSource(shader,src);gl.compileShader(shader);
   if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS)){const msg=gl.getShaderInfoLog(shader);gl.deleteShader(shader);throw Error(msg);}
   return shader;
  }
  function init(){
   gl=canvas.getContext('webgl',{alpha:true,antialias:false,premultipliedAlpha:false,preserveDrawingBuffer:false});
   if(!gl)throw Error('WebGL unavailable');
   const high=gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER,gl.HIGH_FLOAT);
   const v=compile(gl.VERTEX_SHADER,vertex),f=compile(gl.FRAGMENT_SHADER,high&&high.precision?fragment:fragment.replace('highp','mediump'));
   program=gl.createProgram();gl.attachShader(program,v);gl.attachShader(program,f);gl.linkProgram(program);
   gl.deleteShader(v);gl.deleteShader(f);
   if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
   buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
   gl.useProgram(program);
   const loc=gl.getAttribLocation(program,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
   uniforms=Object.fromEntries(['resolution','gaze','pupil','cyber','blink','voice'].map(k=>[k,gl.getUniformLocation(program,k)]));
   gl.viewport(0,0,canvas.width,canvas.height);gl.uniform2f(uniforms.resolution,canvas.width,canvas.height);
  }
  let ready=false;
  function draw(x,y,r,m,b=0,v=0){
   if(!ready||gl.isContextLost())return;
   const d=direction(x,y);
   gl.uniform3f(uniforms.gaze,...d);gl.uniform1f(uniforms.pupil,r/R);gl.uniform1f(uniforms.cyber,m);gl.uniform1f(uniforms.blink,b);gl.uniform1f(uniforms.voice,v);
   gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
  }
  try{init();ready=true;draw(0,0,31,0);panel.classList.add('oculus-webgl-ready');}
  catch{return null;}
  canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();ready=false;panel.classList.remove('oculus-webgl-ready');});
  canvas.addEventListener('webglcontextrestored',()=>{try{init();ready=true;draw(0,0,31,0);panel.classList.add('oculus-webgl-ready');}catch{ready=false;}});
  return {draw};
 }
 const api={aim,direction,mount,R,DEPTH,MAX_SLOPE};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;
 else root.Oculus3D=api;
})(typeof globalThis!=='undefined'?globalThis:this);
