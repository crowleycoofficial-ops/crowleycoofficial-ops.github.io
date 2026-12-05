/* OCULUS IV: local WebGL sphere ray casting. No external dependencies. */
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
 const float R=227.;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);}
 void main(){
  vec2 uv=gl_FragCoord.xy/resolution;
  vec2 p=(uv*vec2(440.,260.)-vec2(220.,129.))/R;
  float rr=dot(p,p);
  if(rr>=1.){gl_FragColor=vec4(0.);return;}
  // Exact orthographic ray/sphere intersection, in world coordinates.
  vec3 n=vec3(p,sqrt(1.-rr));
  // Orthonormal basis: minimal rotation taking the original optical axis to gaze.
  float k=1./(1.+gaze.z);
  vec3 ex=vec3(1.-gaze.x*gaze.x*k,-gaze.x*gaze.y*k,-gaze.x);
  vec3 ey=vec3(-gaze.x*gaze.y*k,1.-gaze.y*gaze.y*k,-gaze.y);
  vec3 q=vec3(dot(n,ex),dot(n,ey),dot(n,gaze));
  float rad=length(q.xy),ang=atan(q.y,q.x);
  float tissue=noise(q.xy*35.)*.55+noise(q.xy*112.)*.25+noise(q.xy*260.)*.2;
  vec3 ivory=mix(vec3(.59,.43,.32),vec3(.90,.84,.72),.58+.35*tissue);
  float veins=1.-smoothstep(.017,.055,abs(sin(ang*13.+noise(q.xy*12.)*5.+rad*9.)));
  float branches=1.-smoothstep(.025,.075,abs(sin(ang*29.+noise(q.xy*19.)*7.-rad*15.)));
  float vascular=(veins*.26+branches*.09)*smoothstep(.36,.79,rad);
  vec3 col=mix(ivory,vec3(.40,.10,.09),vascular);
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
   iris=mix(iris,vec3(.20,.75,.91),clamp(circuits*cyber*.87,0.,1.));
   col=mix(col,iris,1.-smoothstep(irisRadius-.005,irisRadius+.005,rad));
  }
  vec3 light=normalize(vec3(-.44,.62,.9));
  float diffuse=.44+.56*max(dot(n,light),0.);
  float rim=pow(1.-n.z,2.);
  col=col*diffuse*(1.-.34*rim);
  // Fixed environmental reflection on the curved corneal surface.
  vec3 halfv=normalize(light+vec3(0.,0.,1.));
  float spec=pow(max(dot(n,halfv),0.),160.);
  float sheen=pow(max(dot(n,halfv),0.),22.);
  col+=vec3(.99,.91,.77)*(spec*.82+sheen*.11);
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
   uniforms=Object.fromEntries(['resolution','gaze','pupil','cyber'].map(k=>[k,gl.getUniformLocation(program,k)]));
   gl.viewport(0,0,canvas.width,canvas.height);gl.uniform2f(uniforms.resolution,canvas.width,canvas.height);
  }
  let ready=false;
  function draw(x,y,r,m){
   if(!ready||gl.isContextLost())return;
   const d=direction(x,y);
   gl.uniform3f(uniforms.gaze,...d);gl.uniform1f(uniforms.pupil,r/R);gl.uniform1f(uniforms.cyber,m);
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
