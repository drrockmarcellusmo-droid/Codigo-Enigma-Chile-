// Utilidades compartidas por las animaciones de Talagante 1899. Cada página define DUR y scene(t).
const W=1920,H=1080,c=document.getElementById('c'),g=c.getContext('2d');
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),lerp=(a,b,u)=>a+(b-a)*u;
const seg=(t,a,b)=>clamp((t-a)/(b-a),0,1),ease=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
const rnd=i=>{const x=Math.sin(i*12.9898+78.233)*43758.5453;return x-Math.floor(x)};
const fade=(t,a,b,f=.35)=>Math.min(seg(t,a,a+f),1-seg(t,b-f,b));
function rr(x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()}
function wrap(text,maxW){const words=text.split(' ');const lines=[];let l='';for(const w of words){const tt=l?l+' '+w:w;if(g.measureText(tt).width>maxW&&l){lines.push(l);l=w}else l=tt}lines.push(l);return lines}
function caption(t,a,b,text){
  const al=fade(t,a,b);if(al<=0)return;g.globalAlpha=al;g.font='600 31px Inter';
  const lines=wrap(text,1500);const h=lines.length*42+30;const y=H-36-h;
  g.fillStyle='rgba(5,10,16,.82)';rr(W/2-800,y,1600,h,14);g.fill();
  g.fillStyle='#fff';lines.forEach((l,i)=>{const w=g.measureText(l).width;g.fillText(l,W/2-w/2,y+44+i*42)});g.globalAlpha=1;
}
function header(t,a,b,text,tag){
  const al=fade(t,a,b);if(al<=0)return;g.globalAlpha=al;g.font='900 32px Inter';const w=g.measureText(text).width;
  g.fillStyle='rgba(5,10,16,.85)';rr(30,24,w+48,62,12);g.fill();g.fillStyle='#ffc21a';g.fillRect(30,24,8,62);
  g.fillStyle='#fff';g.fillText(text,56,66);
  if(tag){g.font='800 20px Inter';const tw=g.measureText(tag).width;g.fillStyle='#c0262d';rr(30,96,tw+28,34,6);g.fill();g.fillStyle='#fff';g.fillText(tag,44,120)}
  g.globalAlpha=1;
}
function note(text){g.font='600 18px Inter';g.fillStyle='rgba(255,255,255,.55)';const w=g.measureText(text).width;g.fillText(text,W-w-28,H-12)}
function brand(t,dur){const al=fade(t,0.2,dur-.2,.5)*.8;g.globalAlpha=al;g.font='800 20px Inter';g.fillStyle='#ffc21a';const s='CÓDIGO ENIGMA CHILE';g.fillText(s,W-g.measureText(s).width-30,52);g.globalAlpha=1}
function label(x,y,text,opts={}){
  g.font=(opts.weight||'700')+' '+(opts.size||24)+'px Inter';const w=g.measureText(text).width;const pad=10,h=(opts.size||24)+14;
  const bx=opts.align=='right'?x-w-2*pad:opts.align=='center'?x-w/2-pad:x;
  g.fillStyle=opts.bg||'rgba(5,10,16,.82)';rr(bx,y-h/2,w+2*pad,h,8);g.fill();g.fillStyle=opts.color||'#fff';g.fillText(text,bx+pad,y+(opts.size||24)*.36);
}
function rain(t,n=220,alpha=.35,ang=.18){g.strokeStyle=`rgba(190,210,230,${alpha})`;g.lineWidth=1.5;g.beginPath();
  for(let i=0;i<n;i++){const sp=900+rnd(i)*500;const x=((rnd(i+1)*(W+400)+t*sp*ang)%(W+400))-200;const y=((rnd(i+2)*H+t*sp)%(H+60))-30;g.moveTo(x,y);g.lineTo(x-ang*26,y-26)}g.stroke()}
function frame(t){g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);scene(t)}
window.draw=frame;
window.addEventListener('load',()=>document.fonts.load('900 40px Inter').then(()=>document.fonts.load('600 40px Inter')).then(()=>{frame(0);window.ready=true}));
