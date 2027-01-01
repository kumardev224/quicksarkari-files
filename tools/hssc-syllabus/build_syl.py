import json,re,sys
sys.path.insert(0,'/home/claude/hsyl')
import syl
F=json.load(open('/home/claude/hssctool/data.json'))
A={a['k']:a for a in F['advts']}
P=F['posts']
TXT={'a01':'/tmp/a01.txt','a03':'/tmp/a03.txt','a05':'/tmp/a05.txt','a06':'/tmp/a06.txt','a07':'/tmp/a07.txt','b02':'/tmp/h26/56e8955e.txt','b04':'/tmp/h26/cca63c42.txt','s12':'/tmp/a12/n.txt'}
def W(secs):
    parts=[];out=[]
    for t,x in secs:
        m=re.search(r'\(?\s*Weightage\s*[-–:]?\s*(\d+)\s*%\s*\)?',x)
        if m:
            y=re.sub(r'\(?\s*Weightage\s*[-–:]?\s*\d+\s*%\s*\)?','',x).strip(' -–:')
            parts.append([y,int(m.group(1))]); out.append(('h',y)); continue
        out.append((t,x))
    return parts,out
# ---------- patterns & selection ----------
GC_PAT=[['Questions','100 MCQs (objective, 4 options)'],['Total marks','100'],['Time','1 hour 45 minutes'],['Mode','Offline, OMR based; bilingual (English and Hindi)'],['Negative marking','No negative marking for a wrong answer. A question left un-attempted without filling the 5th bubble: minus 1 mark'],['Qualifying marks','General 50%; reserved (vertical or horizontal) 40%']]
def gc_sel(agv):
    s=[['Eligibility to apply','Valid HSSC CET Group C score: at least 50% marks (General) or 40% marks (reserved categories).'],
       ['Shortlisting','Out of the candidates who apply, up to 10 times the number of posts (by CET marks; all tied at the cut-off CET marks included) are called for the written exam and/or skill test.'],
       ['Written exam / skill test','OMR based written exam (and/or skill test where prescribed for the post) as per the pattern below. Minimum 50% marks (General) or 40% (reserved) needed.'],
       ['Merit and result','Merit on written exam / skill test marks (plus any score such as NCC where applicable); selection, recommendation and waiting lists published on the HSSC website.'],
       ['Document scrutiny','Original documents checked as per advertisement; final recommendation to the department.']]
    if agv: s.append(['Ex-Agniveer','Ex-Agniveer candidates are exempted from the written examination; their selection criteria will be published separately.'])
    return s
def police(a,edu,marks,per,times,ncc_for):
    pat=[['Knowledge Test',f'100 MCQs, {per} marks each ({marks} marks)'],['Additional weightage','NCC certificate A / B / C: 1 / 2 / 3 marks (maximum 3)'],['Mode','Offline, OMR based; bilingual (English and Hindi)'],['Negative marking',f'No negative marking for a wrong answer. Un-attempted question (5th bubble not filled): minus {per} marks'],['Qualifying marks','Knowledge Test: General 50%; reserved 40%']]
    sel=[['Eligibility to apply','Valid HSSC CET Group C score.'],
         ['Physical Measurement Test (PMT)','Qualifying only. Candidates called in batches on CET merit.'],
         ['Physical Screening Test (PST)','Qualifying race: Male 2.5 km in 12 minutes; Female 1.0 km in 6 minutes; Ex-Serviceman 1.0 km in 5 minutes.'],
         ['Knowledge Test',f'Candidates equal to {times} times the posts of each category (after PMT and PST) appear in the Knowledge Test of {marks} marks.'],
         ['Final merit',f'Knowledge Test marks + NCC marks (up to 3, for {ncc_for}); document scrutiny and final result.']]
    return pat,sel
ADV={}
for k in ['a01','a02','a04','a05','a06','a07','a08']:
    ADV[k]=dict(pat=GC_PAT,sel=gc_sel(True))
for k in ['b02','b04']:
    ADV[k]=dict(pat=GC_PAT,sel=gc_sel(False))
ADV['a03']=dict(pat=GC_PAT[:5]+[['Qualifying marks','General 50%; reserved (vertical or horizontal) 40% (HSSC Rules 2025)']],sel=[['Eligibility to apply','Essential qualification including HTET / STET in the subject (no CET needed for TGT).'],['List of eligible candidates','HSSC publishes the list of eligible and ineligible candidates before the exam; objections can be filed within the given time.'],['Written exam','OMR based written exam for all eligible candidates, as per the pattern below.'],['Merit and document scrutiny','Merit on written exam marks, scrutiny of documents and final result.'],['Ex-Agniveer','Ex-Agniveer candidates are exempted from the written examination; their selection criteria will be published separately.']])
ADV['s12']=dict(pat=[['Questions','100 MCQs, 0.95 marks each'],['Total marks','95 (socio-economic marks removed as per High Court judgment dated 31.05.2024)'],['Time','105 minutes (100 + 5 minutes to mark the 5th option)'],['Mode','Offline, OMR based; bilingual (English and Hindi)'],['Negative marking','No negative marking for a wrong answer. One of the five options must be filled; un-attempted question: minus 0.95 marks']],
  sel=[['Eligibility','B.P.Ed./D.P.Ed., HTET/STET (Physical Education) and a valid Sports Gradation Certificate (Type A, B or C).'],['Written exam','OMR based written exam of 95 marks.'],['Document scrutiny','Scrutiny of documents including the Sports Gradation Certificate; merit list.']])
pa,se=police('a09','Graduation',97,0.97,10,'Sub-Inspector');se.insert(0,se.pop(0));se.append(['Ex-Agniveer','Ex-Agniveer candidates are exempted from the written examination and PST; their selection criteria will be published separately.'])
pa.insert(0,['PMT (Male)','Height 170 cm (168 cm for eligible reserved categories); chest 83 cm unexpanded (81 cm reserved) with minimum 4 cm expansion'])
ADV['a09']=dict(pat=pa,sel=se)
pa,se=police('pc','10+2',97,0.97,10,'Constables')
pa.insert(0,['PMT','Male: height 170 cm (168 cm reserved), chest 83 cm (81 cm reserved) + 4 cm expansion. Female: height 158 cm (156 cm reserved)'])
ADV['pc']=dict(pat=pa,sel=se)
pa,se=police('s13','',94.5,0.945,4,'Constable and Sub-Inspector');pa.insert(1,['Time','105 minutes (100 + 5 minutes to mark the 5th option)'])
se[1][1]='Qualifying only, as per Appendix-B of Haryana Police Rules 2017.'
ADV['s13p']=dict(pat=pa,sel=se)
ADV['s13']=dict(pat=[['Written exam','Scheme of marks: Written Examination 97.5 (as printed). 100 MCQs with 0.95 marks each (as printed)'],['Time','105 minutes (100 + 5 minutes to mark the 5th option)'],['Mode','Offline, OMR based; bilingual (English and Hindi)'],['Negative marking','No negative marking for a wrong answer; un-attempted question: minus 0.95 marks']],
  sel=[['Eligibility','CET Group C qualified with a valid Sports Gradation Certificate (Type A, B or C).'],['Written exam / skill test','Offline written exam (or skill test) for eligible candidates on CET merit.'],['Merit','Merit on written exam marks, document scrutiny and final result.']])
# ---------- syllabus groups ----------
G=[]
def posts(a,cond): return [p for p in P if p['a']==a and cond(p)]
def addg(a,key,title,level,ps,parts,secs,note=None,pk=None):
    G.append(dict(a=a,id=key,t=title,lv=level,posts=[[p['c'],p['p'],p['t'],p['d']] for p in ps],parts=parts,secs=secs,note=note,pk=pk or a))
for a in ['a01','a05','a06','a07','b02','b04']:
    gs=syl.groups(TXT[a]); seen=set()
    for x in gs:
        ps=posts(a,lambda p:p['g']==x['g']); seen.add(x['g'])
        parts=[[t,w] for t,w in x['parts']]
        p2,secs=W(x['secs'])
        lvl=' '.join(x['pre']).replace('Post Name –','').replace('Post Name -','').strip(' –-')
        if x['extra'].startswith('-'): lvl=(x['extra'].strip(' -')+' '+lvl).strip()
        addg(a,f"{a}-g{x['g']}",f"Group {x['g']}",lvl,ps,parts,secs)
    for g in sorted({p['g'] for p in P if p['a']==a and p['g']}-seen):
        addg(a,f"{a}-g{g}",f"Group {g}",'',posts(a,lambda p,g=g:p['g']==g),[],[],'The syllabus for this group is not given in the advertisement. HSSC will publish it on its website.')
# TGT 03/2027
L=open(TXT['a03']).read().split('\n')
idx=[i for i,l in enumerate(L) if 'Syllabus for written examination for TGT' in l]
for n,i in enumerate(idx):
    sub=L[i].split('TGT',1)[1].strip()
    end=next((j for j in range(i+1,len(L)) if 'Important Note: The Weightage' in L[j]),idx[n+1] if n+1<len(idx) else len(L))
    parts,secs=W(syl.paras(L[i+1:end]))
    al={'Mathematics':r'Math(ematics)?\.?'}.get(sub,re.escape(sub))
    ps=posts('a03',lambda p:re.match(r'TGT\s+'+al+r'\s*\(',p['p'],re.I))
    addg('a03','a03-'+sub.lower().replace(' ','-'),'TGT '+sub,'',ps,parts,secs)
# TGT PE 12/2024
L=open(TXT['s12']).read().split('\n')
i=next(i for i,l in enumerate(L) if 'Syllabus for written examination for TGT Physical' in l)
end=next(j for j in range(i,len(L)) if 'Important Note: The Weightage' in L[j])
parts,secs=W(syl.paras(L[i+1:end]))
addg('s12','s12-pe','TGT Physical Education','',posts('s12',lambda p:True),parts,secs)
# police
def ftext(path):
    t=open(path).read(); m=re.search(r'\(f\)\s*Syllabus for Knowledge Test.*?:-(.*?)(?:Pattern of Examination|\(g\)|CHAPTER)',t,re.S)
    return re.sub(r'\s+',' ',m.group(1)).strip()
addg('a09','a09-si','Sub-Inspector (Knowledge Test)','Level: Graduation',posts('a09',lambda p:True),[['Knowledge Test (97 marks)',None]],[('p',ftext('/tmp/a09.txt'))])
addg('pc','pc-c','Constable (Knowledge Test)','Level: 10+2',posts('pc',lambda p:True),[['Knowledge Test (97 marks)',None]],[('p',ftext('/tmp/h26/7cb59243.txt'))])
addg('s13','s13-p','Police Constable and Sub-Inspector (Knowledge Test)','Level: 10+2 (Constable), Graduation (SI)',posts('s13',lambda p:int(p['c'])>=38),[['Knowledge Test (94.5 marks)',None]],[('p',ftext('/tmp/h26/0c320101.txt'))],pk='s13p')
addg('s13','s13-o','ALM, Deputy Ranger, Warder, Asst. Supdt. Jail and Junior Coach','',posts('s13',lambda p:int(p['c'])<38),[],[],'Syllabus and pattern of the written exam / skill test for Category No. 1 to 37 is to be issued by HSSC on its website (not given in the advertisement).')
for a in ['a02','a04','a08']:
    addg(a,a+'-all','All posts','',posts(a,lambda p:True),[],[],'HSSC has said the syllabus for the posts of this advertisement will be issued separately on its website. We will add it here when it comes.')
# ---- manual fixes ----
MUS=[('h','पाठ्यक्रम'),('p','संगीत, स्वर, श्रुति, सप्तक, आरोह-अवरोह, पकड़, राग, ताल, लय, नाद, थाट, अलंकार, वर्ण, ग्राम, मूर्च्छना, गमक, खटका, मुर्की, कण, तराना, ध्वनि, आलाप, तान, मींड, कृन्तन, जमजमा, लोकगीत, गत, लोकनृत्य, आदि।'),('p','गायन शैलियाँ- ध्रुपद, धमार, ख्याल, टप्पा, ठुमरी, दादरा, सादरा, होरी, चतुरंग, तराना आदि।'),('p','राग वर्गीकरण, रागों का समय सिद्धांत, स्वरलिपि पद्धतियाँ - भातखण्डे वरिगम्बर पलुस्कर, गायन के घराने, वाद्ययन्त्रों का विकास, भारतीय संगीत का इतिहास व अन्य सैधान्तिकविषय, राग तत्व विबोध, चतुप्रकाशिका'),('p','संगीत ग्रन्थ- संगीत रत्नाकर, संगीत पारिजात, नाट्मशास्त्र, संगीत दर्पण, बृद्देशी, अष्टाध्याची, नारदीय शिक्षा, संगीत मकरंद, गीतगोबिन्दव अन्य प्रमुख ग्रंथ।'),('p','वाद्ययन्त्र-तानपुरा, सितार, तबला, मृरंग/परवावज, वार्यालन, बाँसुरीव अन्य मुख्यवाळायन्त्र।'),('p','राग-भारत में प्रचलित समस्त राण, प्रचलित सभी ताल।'),('p','संगीतकारों-सक्लेव, विनी. भातखण्डे, कि.रि पलुस्कर, उस्तार अब्दुल करीयका जीवन परिचय व संगीत में उनका योगदान, गायन और वादन के घराने।')]
for g in G:
    if g['id']=='a03-music':
        i=next(i for i,(t,x) in enumerate(g['secs']) if re.search('[\u0900-\u097f]',x))
        g['secs']=g['secs'][:i]+MUS
        g['parts']=[[('पाठ्यक्रम (Music)' if re.search('[\u0900-\u097f]',p[0]) else p[0]),p[1]] for p in g['parts']]
    if g['id']=='a03-urdu':
        sec=[]
        for t,x in g['secs']:
            x=re.sub(r'^[#\s"\'\(\)\.\-–۔]+(?=\S)','',x).strip()
            x=re.sub(r'\(\s*\.\s*\)','',x).strip()
            x=re.sub(r'\s*#\s*$','',x)
            if not re.search('[A-Za-z0-9]{2,}',x): continue
            if x.count('"')==1: x='"'+x
            sec.append((t,x))
        g['secs']=sec
        g['note']='The Urdu-script text of the advertisement is not shown here; book and author names are given in English as printed. See the notification PDF for the Urdu text.'
    for k,(t,x) in enumerate(g['secs']):
        x=x.replace(',j.M','एरण्ड').replace('Luqgh','स्नुही').replace('’kCnA','शब्द।').replace("'kCnA",'शब्द।')
        g['secs'][k]=(t,x)
    if g['id']=='a01-g2' and not g['lv']: g['lv']='Graduate Level Posts'
# check coverage
cov={}
for g in G:
    for c in g['posts']: cov[(g['a'],c[0])]=cov.get((g['a'],c[0]),0)+1
miss=[(p['a'],p['c']) for p in P if (p['a'],p['c']) not in cov]; dup=[k for k,v in cov.items() if v>1]
print('groups',len(G),'missing',miss[:30],'dup',dup[:10])
for g in G[:0]: print(g['id'],len(g['posts']),[w for _,w in g['parts']],len(g['secs']),g['lv'][:50],g['note'] is not None)
ORD=[a['k'] for a in F['advts']]
G.sort(key=lambda g:(ORD.index(g['a']),int(re.search(r'\d+',g['t']).group()) if re.search(r'\d+',g['t']) else 0))
adv=[dict(k=a['k'],no=a['no'],title=a['title'],total=a['total'],post=a['post'],pdf=a.get('pdf'),start=a['start'],end=a['end']) for a in F['advts']]
json.dump(dict(advts=adv,adv=ADV,groups=G),open('/home/claude/hsyl/syl.json','w'),ensure_ascii=False,separators=(',',':'))
