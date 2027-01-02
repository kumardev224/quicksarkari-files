// Style A v2 poster (same code as the site toolkit, page 1015), run in headless Chrome by sy.py.
// Images come in as data: URLs so the canvas stays readable.
window.SYA={FN:'Mkdevanagari,Mklatin,sans-serif',
LI:async u=>{const i=new Image();i.src=u;await i.decode();return i},
rr:(x,X,Y,w,h,r)=>{x.beginPath();x.roundRect(X,Y,w,h,r)},
wrap:(x,t,max)=>{const ws=String(t).split(' ');const L=[];let l='';for(const w of ws){const tt=l?l+' '+w:w;if(x.measureText(tt).width>max&&l){L.push(l);l=w}else l=tt}L.push(l);return L},
fitL:(x,t,max,s,wt,lines)=>{let L;do{x.font=wt+' '+s+'px '+SYA.FN;L=SYA.wrap(x,t,max);s-=2}while(L.length>lines&&s>30);return [L,s+2]}};
window.SYA.card=async function(o,photo,logo){const A=SYA,W=1280,H=720,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');const [pid,fx=.5,fy=.4,z=1,m,mir]=o.px;const img=await A.LI(photo);
x.fillStyle='#08142f';x.fillRect(0,0,W,H);const PX=430,PW=W-PX;const iw=img.naturalWidth,ih=img.naturalHeight,ar=PW/H;let w=iw,h=iw/ar;if(h>ih){h=ih;w=ih*ar}w/=z;h/=z;const sx=Math.max(0,Math.min(iw-w,fx*iw-w/2)),sy=Math.max(0,Math.min(ih-h,fy*ih-h/2));
if(mir=='m'||m=='m'){x.save();x.translate(W+PX,0);x.scale(-1,1);x.drawImage(img,sx,sy,w,h,PX,0,PW,H);x.restore()}else x.drawImage(img,sx,sy,w,h,PX,0,PW,H);
let g=x.createLinearGradient(PX,0,PX+360,0);g.addColorStop(0,'rgba(8,20,47,1)');g.addColorStop(.45,'rgba(8,20,47,.75)');g.addColorStop(1,'rgba(8,20,47,0)');x.fillStyle=g;x.fillRect(PX,0,360,H);
g=x.createLinearGradient(0,H*.72,0,H);g.addColorStop(0,'rgba(8,20,47,0)');g.addColorStop(1,'rgba(8,20,47,.6)');x.fillStyle=g;x.fillRect(0,0,W,H);
const ac=o.ac||'#ffc814';x.font='700 28px '+A.FN;const kw=x.measureText(o.k).width+44;x.fillStyle=ac;A.rr(x,56,56,kw,52,26);x.fill();x.fillStyle='#0b1b3f';x.textBaseline='middle';x.fillText(o.k,78,83);
const T=o.t||(o.t1+(o.t2?': '+o.t2:''));const SUB=o.sub||o.hl||'';const [L,s]=A.fitL(x,T,600,72,800,3);x.fillStyle='#fff';x.textBaseline='alphabetic';x.shadowColor='rgba(0,0,0,.35)';x.shadowBlur=8;let y=150+s;L.forEach((l,i)=>x.fillText(l,56,y+i*s*1.08));y+=(L.length-1)*s*1.08+58;
x.font='700 34px '+A.FN;x.fillStyle=ac;let SL=A.wrap(x,SUB,600);if(SL.length>2){let ss=34;do{ss-=2;x.font='700 '+ss+'px '+A.FN;SL=A.wrap(x,SUB,600)}while(SL.length>2&&ss>24)}SL.slice(0,2).forEach((l,i)=>x.fillText(l,56,y+i*42));x.shadowBlur=0;
let cx=56;for(const [a,b] of (o.p||[]).slice(0,3)){x.font='500 22px '+A.FN;const w1=x.measureText(a).width;x.font='800 30px '+A.FN;const w2=x.measureText(b).width;const ww=Math.max(w1,w2)+40;if(cx+ww>W-330)break;x.fillStyle='rgba(255,255,255,.14)';A.rr(x,cx,H-150,ww,88,14);x.fill();x.strokeStyle='rgba(255,255,255,.35)';x.lineWidth=1.5;x.stroke();x.fillStyle='rgba(255,255,255,.8)';x.font='500 22px '+A.FN;x.fillText(a,cx+20,H-118);x.fillStyle='#fff';x.font='800 30px '+A.FN;x.fillText(b,cx+20,H-78);cx+=ww+16}
const lg=await A.LI(logo);const lh=60,lw=lh*lg.width/lg.height;x.fillStyle='#fff';A.rr(x,W-lw-76,H-104,lw+28,lh+20,12);x.fill();x.drawImage(lg,W-lw-62,H-94,lw,lh);return c};
// look-alike hash (same as SYPH on the site): 16x16 grey sample of the photo area
window.SYPH=function(src){const W=src.naturalWidth||src.width,H=src.naturalHeight||src.height;const c=document.createElement('canvas');c.width=16;c.height=16;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(src,W*0.66,H*0.05,W*0.2,H*0.55,0,0,16,16);const d=x.getImageData(0,0,16,16).data;const g=[];for(let i=0;i<d.length;i+=4)g.push(d[i]*.3+d[i+1]*.59+d[i+2]*.11);const av=g.reduce((a,b)=>a+b)/g.length;let s='';for(let i=0;i<256;i+=4){s+=((g[i]>av)<<3|(g[i+1]>av)<<2|(g[i+2]>av)<<1|(g[i+3]>av)).toString(16)}return s};
window.render=async function(o,photo,logo){const B='./';for(const w of [500,700,800])for(const s of ['devanagari','latin']){const f=new FontFace('Mk'+s,'url('+B+'mukta-'+s+'-'+w+'-normal.woff2)',{weight:String(w)});await f.load();document.fonts.add(f)}
 const c=await SYA.card(o,photo,logo);return {png:c.toDataURL('image/png'),ph:SYPH(c)}};
