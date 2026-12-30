(function(){var M=['जनवरी','फरवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर'],D=['रविवार','सोमवार','मंगलवार','बुधवार','गुरुवार','शुक्रवार','शनिवार'];
var n=new Date(Date.now()+198e5),t=document.getElementById('today');if(t)t.textContent=D[n.getUTCDay()]+', '+n.getUTCDate()+' '+M[n.getUTCMonth()]+' '+n.getUTCFullYear();
document.addEventListener('click',function(e){var b=e.target.closest('[data-copy]');if(!b||!navigator.clipboard)return;navigator.clipboard.writeText(b.dataset.copy).then(function(){b.textContent='लिंक कॉपी हो गया'})});
function item(p){var l=document.createElement('li'),a=document.createElement('a'),h=document.createElement('h3');a.href=p.u;h.textContent=p.t;a.appendChild(h);l.appendChild(a);return l}
var L=document.getElementById('latest');if(L)fetch('/latest.json').then(function(r){return r.json()}).then(function(j){j=j.filter(function(p){return p.u!==location.pathname}).slice(0,8);if(j.length){L.textContent='';j.forEach(function(p){L.appendChild(item(p))})}else L.parentNode.hidden=true}).catch(function(){});
var S=document.getElementById('sr');if(S){var q=(new URLSearchParams(location.search).get('q')||'').trim();document.querySelector('.srch input').value=q;if(q){S.textContent='खोज रहे हैं…';fetch('/search.json').then(function(r){return r.json()}).then(function(j){var w=q.toLowerCase().split(/\s+/),r=j.filter(function(p){var s=(p.t+' '+p.s+' '+p.k).toLowerCase();return w.every(function(x){return s.indexOf(x)>-1})}).slice(0,50);S.textContent=r.length?'“'+q+'” के लिए '+r.length+' खबरें मिलीं':'“'+q+'” के लिए कोई खबर नहीं मिली। कोई दूसरा शब्द लिखकर देखें।';if(r.length){var x=document.createElement('section');x.className='ag';var o=document.createElement('ol');r.forEach(function(p){o.appendChild(item(p))});x.appendChild(o);S.parentNode.insertBefore(x,S.nextSibling)}}).catch(function(){S.textContent='खोज अभी नहीं चल पाई। थोड़ी देर बाद फिर कोशिश करें।'})}}})();
/* Next stories open below the story as the reader scrolls: 3 at most. Starts only after a real scroll, so search engines see one story per page */
(function(){var N=document.getElementById('nx'),A=document.querySelector('.art>article');if(!N||!A||!window.IntersectionObserver||!window.DOMParser)return;
var MAX=3,end=N.querySelector('.nb'),can=document.querySelector('link[rel=canonical]'),S=[{el:A,u:location.pathname,q:location.search+location.hash,t:document.title,n:1}],cur=S[0],Q=null,busy=false,done=false,tick=false,seen=[];
try{seen=JSON.parse(sessionStorage.getItem('pa_seen'))||[]}catch(e){}
function mark(u){if(seen.indexOf(u)<0)seen.push(u);try{sessionStorage.setItem('pa_seen',JSON.stringify(seen.slice(-60)))}catch(e){}}
function list(){return fetch('/next.json').then(function(r){return r.json()}).then(function(j){
var skip=seen.concat([].map.call(A.querySelectorAll('.c a'),function(a){return a.getAttribute('href')}));
j=j.filter(function(p){return p.u!==S[0].u&&skip.indexOf(p.u)<0});
var d=N.dataset.d,c=N.dataset.c,k=j.filter(function(p){return d&&p.d===d})[0]||j.filter(function(p){return p.c===c})[0];
return k?[k].concat(j.filter(function(p){return p!==k})):j})}
function next(){var p=Q.shift();if(!p)return Promise.resolve(false);return fetch(p.u).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){
var d=new DOMParser().parseFromString(h,'text/html'),a=d.querySelector('.art>article'),h1=a.querySelector('h1'),h2=document.createElement('h2');
h2.className='nt';h2.innerHTML='<a href="'+p.u+'"></a>';h2.firstChild.textContent=h1.textContent;h1.replaceWith(h2);
a.querySelectorAll('.bc,.sec,.jn:not(.jb)').forEach(function(x){x.remove()});
a.querySelectorAll('img').forEach(function(x){x.removeAttribute('fetchpriority');x.loading='lazy'});
a.className='nxa';var l=document.createElement('p');l.className='nl';l.innerHTML='<span>अगली खबर</span>';a.insertBefore(l,a.firstChild);
a=document.importNode(a,true);N.insertBefore(a,end);S.push({el:a,u:p.u,q:'',t:d.title,n:0});return true}).catch(function(){return next()})}
function load(){if(busy||done)return;busy=true;(Q?Promise.resolve(Q):list()).then(function(q){Q=q;return next()}).then(function(ok){busy=false;if(!ok||S.length>MAX){done=true;io.disconnect()}else{io.unobserve(end);io.observe(end)}}).catch(function(){busy=false;done=true;io.disconnect()})}
var io=new IntersectionObserver(function(e){if(e[e.length-1].isIntersecting)load()},{rootMargin:'0px 0px 900px 0px'});
function show(s){cur=s;document.title=s.t;var full=location.origin+s.u;if(can)can.href=full;
try{history.scrollRestoration=s===S[0]?'auto':'manual';History.prototype.replaceState.call(history,history.state,'',s.u+s.q)}catch(e){}
if(window.gtag){gtag('set',{page_location:full,page_title:s.t});if(!s.n)gtag('event','page_view',{page_location:full,page_title:s.t,page_referrer:location.origin+S[S.indexOf(s)-1].u})}
s.n=1;mark(s.u)}
function where(){tick=false;var y=innerHeight*.4,s=S[0];S.forEach(function(x){if(x.el.getBoundingClientRect().top<=y)s=x});if(s!==cur)show(s)}
var on=false;mark(S[0].u);
addEventListener('scroll',function(){if(!on&&scrollY>200){on=true;io.observe(end)}if(!tick){tick=true;requestAnimationFrame(where)}},{passive:true})})();
/* QS Push - push notifications (keep this line) */
(function(){var s=document.createElement("script");s.src="https://dkmalik.in/api.php?a=sdk&k=09fc5cafd92a3acfd1ce";s.defer=true;document.head.appendChild(s)})();
