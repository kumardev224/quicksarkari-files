// QuickSarkari pending-event scanner. Run in the quicksarkari.com wp-admin tab (needs window._n nonce).
// Returns rows: id | date | title | pending link rows | future dated events | official website
(async()=>{const H={headers:{'X-WP-Nonce':_n}};const after=new Date(Date.now()-45*864e5).toISOString().slice(0,19);let all=[];
for(let pg=1;pg<=12;pg++){const r=await fetch(`/wp-json/wp/v2/posts?after=${after}&per_page=100&page=${pg}&context=edit&_fields=id,title,content,date,categories`,H);if(!r.ok)break;const a=await r.json();all=all.concat(a);if(a.length<100)break}
const today=new Date();today.setHours(0,0,0,0);
const M={january:0,february:1,march:2,april:3,may:4,june:5,july:6,august:7,september:8,october:9,november:10,december:11};
const pd=s=>{let m=s.match(/(\d{2})[.\/-](\d{2})[.\/-](\d{4})/);if(m)return new Date(+m[3],+m[2]-1,+m[1]);m=s.match(/(\d{1,2})(?:st|nd|rd|th)? (January|February|March|April|May|June|July|August|September|October|November|December),? (\d{4})/i);return m?new Date(+m[3],M[m[2].toLowerCase()],+m[1]):null};
const rows=[];for(const p of all){const c=p.content.raw;if(!c.includes('qs-sj'))continue;
const lt=(c.match(/qs-links[\s\S]*?<\/table>/)||[''])[0];const links=[...lt.matchAll(/<tr><td>(.*?)<\/td><td>(.*?)<\/td><\/tr>/g)].map(m=>[m[1].replace(/<[^>]+>/g,'').trim(),m[2]]);
const pend=links.filter(([a,b])=>/soon/i.test(b+a)).map(([a])=>a);
const site=(links.find(([a])=>/official website/i.test(a))||['',''])[1].match(/href="([^"]+)"/);
let fut=[];for(const t of (c.match(/qs-(two|kv)[\s\S]*?<\/table>/g)||[])){for(const seg of t.replace(/<br>/g,'\n').replace(/<\/tr>/g,'\n').replace(/<[^>]+>/g,' ').split('\n')){const d=pd(seg);if(d&&d>=today&&d<=new Date(+today+2*864e5)&&/start|begin|open|admit|hall|result|answer|city|interview|walk|exam|test|release|correction/i.test(seg)&&!/publication|notification date|last date/i.test(seg))fut.push(seg.replace(/\s+/g,' ').trim().slice(0,70))}}
fut=[...new Set(fut)].slice(0,3);
if(pend.length||fut.length)rows.push([p.id,p.date.slice(0,10),p.title.raw.replace(/&amp;/g,'&').slice(0,70),pend.join(', ').slice(0,90),fut.join(' ; '),site?site[1]:''].join(' | '))}
return rows.length+' items\n'+rows.join('\n')})()
