// Upgrade-queue helpers. .com tab: await _boot(); then _rdc([ids]), go(id,spec) (results in _R). .org tab: await _bootOrg(); then _stg({key:url}), _get(url,name), _clr().
const RAW='https://raw.githubusercontent.com/kumardev224/quicksarkari-files/main/';
window._nonce=async()=>{window._n=await fetch('/wp-admin/admin-ajax.php?action=rest-nonce').then(r=>r.text());return _n};
window.O='https://quicksarkari.org/wp-content/uploads/2027/01/';window.U='https://quicksarkari.com/wp-content/uploads/2026/';
window._boot=async function(){await _nonce();for(const f of ['qs.js','upg2.js'])(0,eval)(await fetch(RAW+'tools/'+f+'?'+Date.now()).then(r=>r.text()));
 window._R=[];window._all=[];const pg=async p=>{const r=await fetch('/wp-json/wp/v2/posts?per_page=100&page='+p+'&orderby=id&order=desc&_fields=id,slug,title,categories,date',{headers:{'X-WP-Nonce':_n}});let j;try{j=await r.json()}catch(e){j=0}if(!Array.isArray(j)){await new Promise(z=>setTimeout(z,2500));return pg(p)}j.forEach(x=>_all.push({id:x.id,s:x.slug,t:x.title.rendered,c:x.categories,d:x.date}));return +r.headers.get('X-WP-TotalPages')};
 const n=await pg(1),q=[];for(let p=2;p<=n;p++)q.push(p);await Promise.all([1,2,3].map(async()=>{while(q.length)await pg(q.shift())}));return [typeof QS,typeof _up,_all.length].join()};
window._btn=l=>{for(const r of l||[]){if(/^official website/i.test(r[0]))r[1]='Official Website'}};
window.go=async(id,s)=>{let r;_btn(s.links);_btn(s.linksTop);try{r=await _up(id,s)}catch(e){r=id+' ERR '+e.message}_R.push(r);return r};
window._rdc=async function(ids){let o='';for(const id of ids){const p=await fetch('/wp-json/wp/v2/posts/'+id+'?context=edit&_fields=id,title,content,categories,date,slug',{headers:{'X-WP-Nonce':_n}}).then(r=>r.json());
 const d=new DOMParser().parseFromString(p.content.raw.replace(/<!--[\s\S]*?-->/g,'').replace(/https:\/\/quicksarkari\.com\/wp-content\/uploads\//g,'~'),'text/html');
 d.querySelectorAll('a').forEach(a=>{a.textContent='['+a.getAttribute('href')+'] '+a.textContent});d.querySelectorAll('br').forEach(b=>b.replaceWith('• '));
 let t='';const w=e=>{for(const c of e.children){if(/^(TABLE)$/.test(c.tagName))for(const r of c.rows)t+=[...r.cells].map(x=>x.textContent.trim().replace(/\s+/g,' ')).join(' | ')+'\n';else if(/^(P|H\d|LI|PRE)$/.test(c.tagName))t+=(/^H/.test(c.tagName)?'## ':'')+c.textContent.trim().replace(/\s+/g,' ')+'\n';else w(c)}};w(d.body);
 const kw=p.title.raw.split(/\s+/).slice(0,2).join(' ').toLowerCase(),rel=_all.filter(a=>a.id!==id&&a.t.toLowerCase().includes(kw)).slice(0,5).map(a=>a.id+' '+a.t.slice(0,70)).join(' / ');
 o+='\n##### '+id+' c'+p.categories+' '+p.date.slice(0,10)+' /'+p.slug+'\nT: '+p.title.raw+'\n'+t.replace(/^(QUICKSARKARI|WWW\.QUICK).*\n/gim,'').replace(/^.*Join (WhatsApp|Telegram).*\n/gim,'')+'REL: '+rel+'\n'}return o};
window._bootOrg=async()=>{await _nonce();window._S=[];return _n};
window._get=async(url,name)=>{const r=await fetch('/wp-json/qs/v1/fetch',{method:'POST',headers:{'X-WP-Nonce':_n,'Content-Type':'application/json'},body:JSON.stringify({url,filename:name})});return (await r.text()).slice(0,400)};
window._stg=async m=>{const o=[];for(const k in m){const t=await _get(m[k],'stg_up_'+k+'.pdf');try{const j=JSON.parse(t);if(j.id){_S.push(j.id);o.push(k+' '+j.id+' '+j.bytes)}else o.push(k+' '+t.slice(0,150))}catch(e){o.push(k+' '+t.slice(0,150))}}return o.join('\n')};
window._del=id=>fetch('/wp-json/wp/v2/media/'+id+'?force=true',{method:'DELETE',headers:{'X-WP-Nonce':_n}}).then(r=>id+' '+r.status);
window._clr=async()=>{const r=[];for(const i of _S)r.push(await _del(i));_S=[];return r};

// .org tab: upload branded repo PDFs 2026/12/<name>_QuickSarkari.pdf → window._upO([names])
window._upO=async a=>{const o=[];for(const n of a)o.push(await _get('https://raw.githubusercontent.com/kumardev224/quicksarkari-files/main/2026/12/'+n+'_QuickSarkari.pdf',n+'_QuickSarkari.pdf'));return o.join('\n')};

// extras (31.12.2026)
window.D='https://quicksarkari.org/wp-content/uploads/2026/';window.G=RAW+'tools/';window._Q=n=>O+n+'_QuickSarkari.pdf';
window._ws=async(sha,n)=>{const r=await fetch('https://raw.githubusercontent.com/kumardev224/quicksarkari-files/'+sha+'/tools/widgets/'+n+'.html');if(!r.ok)throw n;return r.text()};
// _fim(postId, imgName[, sha]): upload img/<name>.webp from the repo to the media library, set it as featured image, keep the modified date
window._fim=async(id,n,sha)=>{const H={'X-WP-Nonce':_n},u='https://raw.githubusercontent.com/kumardev224/quicksarkari-files/'+(sha||'main')+'/img/'+n+'.webp';
 const p=await fetch('/wp-json/wp/v2/posts/'+id+'?context=edit&_fields=modified,title',{headers:H}).then(r=>r.json());
 let m=(await fetch('/wp-json/wp/v2/media?slug='+n,{headers:H}).then(r=>r.json()))[0];
 if(!m){const b=await fetch(u);if(!b.ok)return id+' IMG '+b.status;m=await fetch('/wp-json/wp/v2/media',{method:'POST',headers:{...H,'Content-Type':'image/webp','Content-Disposition':'attachment; filename="'+n+'.webp"'},body:await b.blob()}).then(r=>r.json());
  await fetch('/wp-json/wp/v2/media/'+m.id,{method:'POST',headers:{...H,'Content-Type':'application/json'},body:JSON.stringify({alt_text:p.title.raw,title:p.title.raw})})}
 if(!m.id)return id+' IMG fail '+JSON.stringify(m).slice(0,150);
 await fetch('/wp-json/wp/v2/posts/'+id,{method:'POST',headers:{...H,'Content-Type':'application/json'},body:JSON.stringify({featured_media:m.id})});
 await QS.setmod(id,p.modified.replace('T',' '));
 const a=await fetch('/wp-json/wp/v2/posts/'+id+'?_fields=modified,featured_media,categories,link&x='+Date.now(),{headers:H}).then(r=>r.json());
 return id+' '+(a.modified===p.modified)+' '+a.modified+' fi'+a.featured_media+' c'+a.categories+' '+a.link};
// _cnt(from,to): scan pages of 50 posts for old-format posts into _rem
window._cnt=async(a,b)=>{const q=[];for(let i=a;i<=b;i++)q.push(i);await Promise.all([1,2,3,4].map(async()=>{while(q.length){const g=q.shift();const r=await fetch('/wp-json/wp/v2/posts?per_page=50&page='+g+'&context=edit&_fields=id,content,categories',{headers:{'X-WP-Nonce':_n}}).then(r=>r.json()).catch(e=>0);if(!Array.isArray(r))continue;for(const p of r){_rem.n++;if(p.categories.includes(22))continue;const c=p.content.raw;if(!(/qs-h/.test(c)&&/हिंदी/.test(c)&&/FAQ/.test(c)))_rem.ids.push([p.id,p.categories])}}}))};
// run a spec file from a commit
window._run=async(sha,n)=>{_R=[];const t=await (await fetch('https://raw.githubusercontent.com/kumardev224/quicksarkari-files/'+sha+'/tools/specs/'+n+'.js')).text();const F=Object.getPrototypeOf(async function(){}).constructor;try{await (new F(t))()}catch(e){_R.push('ERR '+e)}return _R.join('\n')};
window._rd3=async ids=>(await _rdc(ids)).replace(/• Also (Read|Check).*|^Also (Read|Check).*$/gm,'');
window._lt=async(ids)=>{let o=[];for(const i of ids){const p=await fetch('/wp-json/wp/v2/posts/'+i+'?_fields=link,title,content').then(r=>r.json());const d=document.createElement('div');d.innerHTML=p.content.rendered;const t=[...d.querySelectorAll('table')].map(x=>x.innerText.replace(/\s*\n\s*/g,' ').replace(/\s+/g,' ')).join('\n');o.push('### '+i+' '+p.link+' '+p.title.rendered+'\n'+[...d.querySelectorAll('p')].slice(0,4).map(x=>x.innerText).join(' ').slice(0,600)+'\n'+t.slice(0,1500))}return o.join('\n')};
// title search in the loaded post list
window._ts=(...a)=>a.map(q=>q+': '+_all.filter(p=>p.t.toLowerCase().includes(q.toLowerCase())&&!p.c.includes(22)).slice(0,10).map(p=>p.id+' c'+p.c.join('/')+' '+p.t.slice(0,70)).join(' | ')).join('\n');
