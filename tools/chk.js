const fs=require('fs');global.D='D/';global._Q=x=>'Q/'+x;global._slug=i=>"s"+i+"/";global._all=[{id:11608,s:'x'}];global._ws=async()=>'';
const F=Object.getPrototypeOf(async function(){}).constructor;
global.go=async(id,o)=>{const e=[];if(o.title&&(o.title.length<85||o.title.length>100))e.push('T'+o.title.length);if(o.seo){if(o.seo[0].length>60)e.push('st'+o.seo[0].length);if(o.seo[1].length<120||o.seo[1].length>160)e.push('sd'+o.seo[1].length);if(!o.title.toLowerCase().includes(o.k.toLowerCase()))e.push('kw')}
for(const k of['lu','title','intro','dates','tables','sel','steps','links','hi','faqs','source'])if(!o[k])e.push('no '+k);console.log(id,e.join(' ')||'ok')};
new F(fs.readFileSync(process.argv[2],'utf8'))().catch(e=>console.log('ERR',e.message));
