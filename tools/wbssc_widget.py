"""Compact result box (WBSSC 2026): 8 chars per row = delta of roll (4, base36) + place code (2) + marks code (2)."""
import re,json,collections
from listbox import CSS
B='0123456789abcdefghijklmnopqrstuvwxyz'
def b36(n,w):
    s=''
    for _ in range(w): s=B[n%36]+s;n//=36
    assert n==0;return s
places={};allp=[]
def parse(k):
    reg=med='';rows=[];bad=[]
    for l in open(f'/home/claude/pdf/s_{k}.txt'):
        m=re.search(r'REGION :\s*(\S+)\s+MEDIUM\s+(\S+)',l)
        if m: reg,med=m.groups();continue
        m=re.match(r'^\s*\d+\s+(\d{12})\s',l)
        if m:
            x=re.search(r'\s([A-Z][A-Z()\-]*)\s+(MALE|FEMALE|TRANS\w*|OTHER\w*)\s+(\d+)\s+(\d+)\s+(\S+)\s*$',l)
            if not x: bad.append(l.rstrip());continue
            rows.append((int(m.group(1)),(reg.title(),med.title(),x.group(1),x.group(2).title()),int(x.group(3)),int(x.group(4))))
    print(k,len(rows),'bad',len(bad),bad[:4]);return rows
out=[];cnt=[]
for k in('wbc','wbd'):
    r=sorted(parse(k));cnt.append(len(r));pi=len(cnt)-1;base=None
    for roll,p,o,t in r+[(None,None,0,0)]:
        if base is None or roll is None or roll-prev>46655:
            if base is not None: out.append([base,s,pi])
            if roll is None: break
            base=prev=roll;s=''
        if p not in places: places[p]=len(allp);allp.append(p)
        assert 0<=t-o<16,(roll,o,t)
        s+=b36(roll-prev,3)+b36(places[p],2)+b36(o*16+t-o,2);prev=roll
print(len(allp),collections.Counter(p[2] for p in allp))
P='~'.join('|'.join(p) for p in allp)
JS='''(function(){var P="__P__".split("~"),D=__D__,N=["Clerk (Group C)","Group D"],q=document.getElementById("wbs26q"),o=document.getElementById("wbs26o"),b=document.getElementById("wbs26b");
function go(){var v=q.value.replace(/[^0-9]/g,"");if(v.length!==12){o.innerHTML='<div class="no">Please type the full 12 digit roll number.</div>';return}
var h="";D.forEach(function(d){var r=d[0],s=d[1],n=+v;for(var j=0;j<s.length;j+=7){r+=parseInt(s.substr(j,3),36);if(r>n)break;if(r===n){var p=P[parseInt(s.substr(j+3,2),36)].split("|"),m=parseInt(s.substr(j+5,2),36),a=m>>4,x=m%16;h='<div class="ok"><b>Roll Number:</b> '+v+'<br><b>Post:</b> '+N[d[2]]+'<br><b>Region:</b> '+p[0]+'<br><b>Medium:</b> '+p[1]+'<br><b>Category:</b> '+p[2]+'<br><b>Gender:</b> '+p[3]+'<br><b>OMR Marks:</b> '+a+'<br><b>Total Marks:</b> '+(a+x)+'<br><b>Status:</b> In the preliminary interview list</div>';break}}});
o.innerHTML=h||'<div class="no">This roll number is not in the preliminary interview list.</div>'}
b.addEventListener("click",go);q.addEventListener("keydown",function(e){if(e.key==="Enter")go()})})();'''
js=JS.replace('__P__',P).replace('__D__',json.dumps(out,separators=(',',':')))
assert '&&' not in js
h=f'<!-- wp:html -->\n<div class="qsrt"><style>{CSS}</style><label for="wbs26q">Search WBSSC Group C and D Result by Roll Number</label><div class="r"><input id="wbs26q" placeholder="12 digit roll number" inputmode="numeric" autocomplete="off"><button type="button" id="wbs26b">Search</button></div><div class="o" id="wbs26o"></div><small>{cnt[0]} Clerk and {cnt[1]} Group D candidates are in the lists. Name and rank are given in the PDF.</small></div>\n<script>{js}</script>\n<!-- /wp:html -->\n\n'
open('widgets/wbs26.html','w').write(h);print(len(h))
