import json
d=json.load(open('drafts/rrb-tech-dv-data.json'))
CODE={'Ajmer':'12','Prayagraj':'13','Bengaluru':'14','Guwahati':'20','Mumbai':'24','Muzaffarpur':'25','Ranchi':'27','Thiruvananthapuram':'29','Siliguri':'31','Ahmedabad':'11','Bhopal':'15','Bhubaneswar':'16','Bilaspur':'17','Chandigarh':'18','Chennai':'19','Gorakhpur':'21','Jammu-Srinagar':'22','Kolkata':'23','Malda':'26','Secunderabad':'28','Patna':'30'}
Z={}
for z,g in d.items():
    for gr,rolls in g.items():
        v=sorted(int(r[2:]) for r in rolls);p=0;out=[]
        for x in v: out.append(format(x-p,'x'));p=x
        Z.setdefault(z,{})[gr]=','.join(out)
        code=rolls[0][:2]
        assert all(r[:2]==code for r in rolls),(z,gr)
        CODE[z]=code
rev={v:k for k,v in CODE.items() if k not in Z}
for z in Z: rev[CODE[z]]=z
D=json.dumps(Z,separators=(',',':'));C=json.dumps(rev,separators=(',',':'))
css='.qsrt{border:2px solid #0f2b4c;border-radius:10px;padding:14px;margin:0 0 18px;background:#f7f9fc}.qsrt label{display:block;font-weight:700;color:#0f2b4c;margin-bottom:8px}.qsrt .r{display:flex;gap:8px;flex-wrap:wrap}.qsrt input{flex:1 1 200px;min-width:0;padding:10px 12px;font-size:17px;border:1px solid #9aa9bd;border-radius:8px;letter-spacing:1px}.qsrt button{flex:0 0 auto;padding:10px 18px;font-size:16px;font-weight:700;background:#f47a1f;color:#fff;border:0;border-radius:8px;cursor:pointer}.qsrt .o{margin-top:12px;font-size:16px;line-height:1.6}.qsrt .ok{background:#e6f6ec;border:1px solid #1f9d55;color:#145c34;padding:10px 12px;border-radius:8px}.qsrt .no{background:#fdecec;border:1px solid #d92d20;color:#8a1c14;padding:10px 12px;border-radius:8px}.qsrt .na{background:#fff7e6;border:1px solid #f0a020;color:#7a4a00;padding:10px 12px;border-radius:8px}.qsrt small{display:block;margin-top:8px;color:#55657a}'
G={'I':'Technician Grade-I Signal','III':'Technician Grade-III'}
js='''(function(){var D=%s,C=%s,G={"I":"Technician Grade-I Signal","III":"Technician Grade-III"},S={};
for(var z in D){S[z]={};for(var g in D[z]){var a=D[z][g].split(","),p=0,m={};for(var i=0;i<a.length;i++){p+=parseInt(a[i],16);m[p]=1}S[z][g]=m}}
var q=document.getElementById("qsrtq"),o=document.getElementById("qsrto");var L=[];for(var z in D){L.push(z+" ("+Object.keys(D[z]).map(function(g){return "Gr-"+g}).join(", ")+")")}document.getElementById("qsrtz").textContent=L.join("; ");
function go(){var v=(q.value||"").split("").filter(function(c){return c>="0"&&c<="9"}).join("");if(v.length!==15){o.innerHTML='<div class="na">Please enter your full 15-digit roll number.</div>';return}
var z=C[v.slice(0,2)];if(!z||!D[z]){o.innerHTML='<div class="na">Roll No. <b>'+v+'</b>: the Technician result of your RRB'+(z?' ('+z+')':'')+' is not declared yet (or the roll number is wrong). Please check again later.</div>';return}
var n=parseInt(v.slice(2),10),hit=[];for(var g in S[z]){if(S[z][g][n])hit.push(g)}
if(hit.length){o.innerHTML='<div class="ok">✅ Roll No. <b>'+v+'</b> is <b>SHORTLISTED for Document Verification &amp; Medical</b> in RRB '+z+' ('+hit.map(function(g){return G[g]}).join(", ")+').<br>The DV schedule will be issued separately; keep checking the RRB website.</div>'}
else{var dec=Object.keys(D[z]).map(function(g){return G[g]}).join(" and ");o.innerHTML='<div class="no">❌ Roll No. <b>'+v+'</b> is <b>not in the DV list</b> of RRB '+z+' declared so far ('+dec+').'+(Object.keys(D[z]).length<2?' The list of the other grade is not declared yet.':'')+'</div>'}}
document.getElementById("qsrtb").addEventListener("click",go);q.addEventListener("keydown",function(e){if(e.key==="Enter")go()})})();'''%(D,C)
import re;print("AMP",js.count("&&"),"SL",[m.start() for m in re.finditer("/",js.replace("</div>","").replace("</b>","").replace("<br>",""))][:5])
h='<!-- wp:html -->\n<div id="qsrt" class="qsrt"><style>'+css+'</style><label for="qsrtq">Check RRB Technician 2026 DV Result by Roll Number (CEN 02/2026)</label><div class="r"><input id="qsrtq" inputmode="numeric" maxlength="20" placeholder="Enter 15-digit Roll Number" autocomplete="off"><button type="button" id="qsrtb">Check Result</button></div><div class="o" id="qsrto"></div><small>Declared RRBs: <span id="qsrtz"></span></small></div>\n<script>'+js+'</script>\n<!-- /wp:html -->\n\n'
open('drafts/rrb-tech-dv-search.html','w').write(h);print(len(h))
