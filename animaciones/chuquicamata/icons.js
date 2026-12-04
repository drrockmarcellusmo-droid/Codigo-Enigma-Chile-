// Íconos simples compartidos por las animaciones de Chuquicamata.
function person(x,y,s=1,col='#ffc21a'){g.fillStyle=col;g.beginPath();g.arc(x,y-34*s,8*s,0,7);g.fill();rr(x-8*s,y-24*s,16*s,24*s,5*s);g.fill();g.fillStyle='#e8e0d0';g.fillRect(x-9*s,y-44*s,18*s,4*s)}
function truck(x,y,s=1,col='#c9a227'){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle=col;g.fillRect(-60,-46,80,36);g.fillStyle='#3a4048';g.fillRect(22,-40,34,30);g.fillStyle='#9fd3ff';g.fillRect(34,-36,16,12);
  g.fillStyle='#111';for(const wx of [-40,0,40]){g.beginPath();g.arc(wx,-8,10,0,7);g.fill()}g.restore()}
function loco(x,y,s=1,col='#2e5e8a'){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle=col;rr(-50,-44,100,34,6);g.fill();g.fillStyle='#ffe08a';g.fillRect(40,-36,8,8);
  g.fillStyle='#111';for(const wx of [-30,0,30]){g.beginPath();g.arc(wx,-8,9,0,7);g.fill()}g.strokeStyle='#888';g.lineWidth=2;g.beginPath();g.moveTo(-10,-44);g.lineTo(0,-62);g.lineTo(10,-44);g.stroke();g.restore()}
function wagon(x,y,s=1,load='#7a5a38',sacks=true){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle='#4a4f55';g.fillRect(-46,-24,92,14);
  if(sacks){g.fillStyle=load;for(let i=0;i<4;i++)for(let j=0;j<2;j++){rr(-42+i*21,-40-j*14,19,14,5);g.fill()}}
  g.fillStyle='#111';for(const wx of [-28,28]){g.beginPath();g.arc(wx,-8,8,0,7);g.fill()}g.restore()}
function car(x,y,s=1,col='#7fa6c8'){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle=col;rr(-24,-16,48,12,4);g.fill();rr(-14,-26,26,12,4);g.fill();g.fillStyle='#111';g.beginPath();g.arc(-13,-3,5,0,7);g.arc(13,-3,5,0,7);g.fill();g.restore()}
function sack(x,y,s=1,col='#8a6a44'){g.fillStyle=col;rr(x-8*s,y-10*s,16*s,20*s,6*s);g.fill();g.fillStyle='rgba(0,0,0,.25)';g.fillRect(x-8*s,y-6*s,16*s,2*s)}
function blast(x,y,u,R=220){if(u<=0||u>=1.6)return;const rad=R*Math.min(1,u/.35);const gr=g.createRadialGradient(x,y,0,x,y,rad);
  gr.addColorStop(0,`rgba(255,250,210,${1-seg(u,.2,1.2)})`);gr.addColorStop(.4,`rgba(255,140,30,${.9-seg(u,.3,1.5)*.9})`);gr.addColorStop(1,'rgba(255,60,0,0)');g.fillStyle=gr;g.beginPath();g.arc(x,y,rad,0,7);g.fill();
  g.fillStyle=`rgba(120,105,85,${.6*(1-seg(u,.6,1.6))})`;for(let i=0;i<14;i++){const a=rnd(i)*6.28;g.beginPath();g.arc(x+Math.cos(a)*rad*.8*u,y+Math.sin(a)*rad*.5*u-u*60,30+u*40,0,7);g.fill()}}
function bg(c1='#141a20',c2='#1f262e'){const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,c1);gr.addColorStop(1,c2);g.fillStyle=gr;g.fillRect(0,0,W,H)}
function txt(s,x,y,size=28,col='#fff',w='800',align='left'){g.font=w+' '+size+'px Inter';g.fillStyle=col;const mw=g.measureText(s).width;g.fillText(s,align=='center'?x-mw/2:align=='right'?x-mw:x,y)}
