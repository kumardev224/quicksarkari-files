import re,json
z=json.load(open('/tmp/alpz.json'))
css=re.search(r'<style>([\s\S]*?)</style>',open('drafts/bpssc-si-proh-search.html').read()).group(1).replace('qsrv','qsalp')
D='{'+','.join('"%s":["%s","%s"]'%(k,v[0],v[1]) for k,v in z.items())+'}'
js='''(function(){var D=%s;var S={},PF={};for(var z in D){var a=D[z][1].split(","),p=0,m={};for(var i=0;i<a.length;i++){p+=parseInt(a[i],16);m[p]=1}S[z]=m;PF[D[z][0]]=z}
var q=document.getElementById("qsalpq"),o=document.getElementById("qsalpo");document.getElementById("qsalpz").textContent=Object.keys(D).join(", ");
function go(){var v=(q.value||"").replace(/\\D/g,"");if(v.length!==14){o.innerHTML='<div class="na">Please enter your full 14-digit roll number.</div>';return}var z=PF[v.slice(0,5)];
if(!z){o.innerHTML='<div class="na">Roll No. <b>'+v+'</b>: the result of your RRB is not declared yet (or the roll number is wrong). Please check again later.</div>';return}
if(S[z][parseInt(v.slice(5),10)]){o.innerHTML='<div class="ok">✅ Roll No. <b>'+v+'</b> is <b>SHORTLISTED for CBT-2</b> (RRB '+z+').<br>CBT-2 is tentatively on 02 and 03 February 2027. Check your score card from the Important Links below.</div>'}else{o.innerHTML='<div class="no">❌ Roll No. <b>'+v+'</b> is <b>not in the CBT-2 shortlist</b> of RRB '+z+'.</div>'}}
document.getElementById("qsalpb").addEventListener("click",go);q.addEventListener("keydown",function(e){if(e.key==="Enter")go()})})();'''%D
assert '&&' not in js
h='<!-- wp:html -->\n<div id="qsalp" class="qsalp"><style>'+css+'</style><label for="qsalpq">Enter your RRB ALP CBT-1 Roll Number (14 digits)</label><div class="r"><input id="qsalpq" inputmode="numeric" maxlength="20" placeholder="Enter 14-digit Roll Number" autocomplete="off"><button type="button" id="qsalpb">Check Result</button></div><div class="o" id="qsalpo"></div><small>Declared RRBs: <span id="qsalpz"></span></small></div>\n<script>'+js+'</script>\n<!-- /wp:html -->\n\n'
open('drafts/rrb-alp-cbt1-search.html','w').write(h);print(len(h))
