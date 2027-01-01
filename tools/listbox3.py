"""Inline search box with code maps (smaller page). build(out,key,label,ph,rows,fields,maps,ncol,note,prefix): rows lists; fields=[[label,col]]; maps={col:{code:text}}; prefix is added to col 0."""
import json
from listbox import CSS
JS='''(function(){var P="__P__",R=__D__.split("~").map(function(x){var r=x.split("|");r[0]=P+r[0];return r}),F=__F__,M=__M__,q=document.getElementById("__K__q"),o=document.getElementById("__K__o"),b=document.getElementById("__K__b");
function n(s){return String(s||"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function go(){var v=n(q.value);if(v.length<3){o.innerHTML='<div class="no">Please type at least 3 letters or digits.</div>';return}
var h=R.filter(function(r){var s="";for(var i=0;i<__N__;i++)s+=" "+n(r[i]);return s.indexOf(" "+v)>-1});
if(!h.length){o.innerHTML='<div class="no">__E__</div>';return}
o.innerHTML=h.slice(0,15).map(function(r){return '<div class="ok">'+F.map(function(f){var x=r[f[1]];if(!x)return "";if(M[f[1]])x=M[f[1]][x]||x;return "<b>"+f[0]+":</b> "+x}).filter(String).join("<br>")+"</div>"}).join("")+(h.length>15?"<small>"+h.length+" names found. Type the full name or number.</small>":"")}
b.addEventListener("click",go);q.addEventListener("keydown",function(e){if(e.key==="Enter")go()})})();'''
def build(out,key,label,ph,rows,fields,maps,ncol,note='',prefix='',empty='Not found in the list. Check the number or spelling, or open the PDF.'):
    d='~'.join('|'.join(str(c).replace('|',' ').replace('~',' ') for c in r).rstrip('|') for r in rows)
    js=JS
    for a,b in(('__F__',json.dumps(fields)),('__M__',json.dumps(maps)),('__K__',key),('__N__',str(ncol)),('__P__',prefix),('__E__',empty),('__D__',json.dumps(d,ensure_ascii=False))):js=js.replace(a,b)
    assert '&&' not in js and '</' not in d
    h=f'<!-- wp:html -->\n<div class="qsrt"><style>{CSS}</style><label for="{key}q">{label}</label><div class="r"><input id="{key}q" placeholder="{ph}" autocomplete="off"><button type="button" id="{key}b">Search</button></div><div class="o" id="{key}o"></div><small>{note}</small></div>\n<script>{js}</script>\n<!-- /wp:html -->\n\n'
    open(out,'w').write(h);print(out,len(rows),len(h))
