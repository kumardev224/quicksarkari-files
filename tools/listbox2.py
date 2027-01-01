"""Search box that loads its data file (same-domain .txt, JSON list of 'a|b|c' strings) only on first search.
build(out,key,label,ph,url,fields,maps,ncol,note): fields=[[label,colindex]...], maps={col:{code:text}}, ncol=number of leading columns searched"""
import json
from listbox import CSS
JS='''(function(){var R=null,F=__F__,M=__M__,q=document.getElementById("__K__q"),o=document.getElementById("__K__o"),b=document.getElementById("__K__b");
function n(s){return String(s||"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function show(){var v=n(q.value);if(v.length<3){o.innerHTML='<div class="no">Please type at least 3 letters or digits.</div>';return}
var h=R.filter(function(r){var s="";for(var i=0;i<__N__;i++)s+=" "+n(r[i]);return s.indexOf(" "+v)>-1});
if(!h.length){o.innerHTML='<div class="no">Not found in the list. Check the number or spelling, or open the PDF.</div>';return}
o.innerHTML=h.slice(0,15).map(function(r){return '<div class="ok">'+F.map(function(f){var x=r[f[1]];if(!x)return "";if(M[f[1]])x=M[f[1]][x]||x;return "<b>"+f[0]+":</b> "+x}).filter(String).join("<br>")+"</div>"}).join("")+(h.length>15?"<small>"+h.length+" names found. Type the full name or number.</small>":"")}
function go(){if(R){show();return}o.innerHTML="<small>Loading the list...</small>";b.disabled=true;fetch("__U__").then(function(x){if(!x.ok)throw 1;return x.json()}).then(function(d){R=d.map(function(x){return x.split("|")});b.disabled=false;show()}).catch(function(){b.disabled=false;o.innerHTML='<div class="no">The list could not load. Please try again.</div>'})}
b.addEventListener("click",go);q.addEventListener("keydown",function(e){if(e.key==="Enter")go()})})();'''
def build(out,key,label,ph,url,fields,maps,ncol,note=''):
    js=JS.replace('__F__',json.dumps(fields)).replace('__M__',json.dumps(maps)).replace('__K__',key).replace('__N__',str(ncol)).replace('__U__',url)
    assert '&&' not in js
    h=f'<!-- wp:html -->\n<div class="qsrt"><style>{CSS}</style><label for="{key}q">{label}</label><div class="r"><input id="{key}q" placeholder="{ph}" autocomplete="off"><button type="button" id="{key}b">Search</button></div><div class="o" id="{key}o"></div><small>{note}</small></div>\n<script>{js}</script>\n<!-- /wp:html -->\n\n'
    open(out,'w').write(h);print(out,len(h))
