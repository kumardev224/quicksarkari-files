"""Generic name/ID search box. usage: build(out, key, label, placeholder, fields, rows, okText, note)
rows = list of lists; first 2 columns are searchable; fields = labels of columns."""
import json
CSS='.qsrt{border:2px solid #0f2b4c;border-radius:10px;padding:14px;margin:0 0 18px;background:#f7f9fc}.qsrt label{display:block;font-weight:700;color:#0f2b4c;margin-bottom:8px}.qsrt .r{display:flex;gap:8px;flex-wrap:wrap}.qsrt input{flex:1 1 200px;min-width:0;padding:10px 12px;font-size:16px;border:1px solid #9aa9bd;border-radius:8px}.qsrt button{flex:0 0 auto;padding:10px 18px;font-size:16px;font-weight:700;background:#f47a1f;color:#fff;border:0;border-radius:8px;cursor:pointer}.qsrt .o{margin-top:12px;font-size:15px;line-height:1.6}.qsrt .ok{background:#e6f6ec;border:1px solid #1f9d55;color:#145c34;padding:10px 12px;border-radius:8px;margin-bottom:8px}.qsrt .no{background:#fdecec;border:1px solid #d92d20;color:#8a1c14;padding:10px 12px;border-radius:8px}.qsrt small{display:block;margin-top:8px;color:#55657a}'
JS='''(function(){var R=__D__.map(function(x){return x.split("|")}),F=__F__,q=document.getElementById("__K__q"),o=document.getElementById("__K__o");
function n(s){return String(s||"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function go(){var v=n(q.value);if(v.length<3){o.innerHTML='<div class="no">Please type at least 3 letters.</div>';return}
var h=R.filter(function(r){return (" "+n(r[0])+" "+n(r[1])).indexOf(" "+v)>-1});
if(!h.length){o.innerHTML='<div class="no">Not found in the list. Check the spelling or open the PDF.</div>';return}
var t=h.slice(0,15).map(function(r){return '<div class="ok">'+F.map(function(f,i){return r[i]?("<b>"+f+":</b> "+r[i]):""}).filter(String).join("<br>")+"</div>"}).join("");
o.innerHTML=t+(h.length>15?'<small>'+h.length+' names found. Type the full name.</small>':"")}
document.getElementById("__K__b").addEventListener("click",go);q.addEventListener("keydown",function(e){if(e.key==="Enter")go()})})();'''
def build(out,key,label,ph,fields,rows,note=''):
    d=[ '|'.join(str(c).replace('|',' ').strip() for c in r) for r in rows]
    js=JS.replace('__D__',json.dumps(d,ensure_ascii=False,separators=(',',':'))).replace('__F__',json.dumps(fields)).replace('__K__',key)
    assert '&&' not in js
    h=f'<!-- wp:html -->\n<div class="qsrt"><style>{CSS}</style><label for="{key}q">{label}</label><div class="r"><input id="{key}q" placeholder="{ph}" autocomplete="off"><button type="button" id="{key}b">Search</button></div><div class="o" id="{key}o"></div><small>{note}</small></div>\n<script>{js}</script>\n<!-- /wp:html -->\n\n'
    open(out,'w').write(h);print(out,len(rows),len(h))
