import json,re,an4,tq,s13,parse
def cl(s):
    s=s or ''
    s=re.sub(r'Join Telegram Channel\s*"?QuickSarkari\.Com"?','',s)
    s=re.sub(r'Page\s*\|\s*\d+','',s); s=re.sub(r'\s+Group\s*[-–]?\s*\d+\s*$','',s)
    s=s.replace('O p e ration','Operation').replace('’',"'")
    s=re.sub(r'\b2 (Class|Division)',r'2nd \1',s); s=re.sub(r'\bnd\s+(ii\))',r'\1',s)
    return re.sub(r'\s+',' ',s).strip(' ;&')
ORG='https://quicksarkari.org/wp-content/uploads/2027/01/'
QS='https://quicksarkari.com/'
A27=[('a01','01/2027','HSSC CET Group C (Advt 01/2027)',2331,'hssc-cet-group-c-recruitment-2027','HSSC_CET_Group_C_Advt_01_2027_2331_Posts_QuickSarkari.pdf'),
('a02','02/2027','Haryana Roadways (Advt 02/2027)',2013,'haryana-roadways-recruitment-2027','HSSC_Haryana_Roadways_Advt_02_2027_2013_Posts_QuickSarkari.pdf'),
('a03','03/2027','HSSC TGT ROH & Mewat (Advt 03/2027)',1470,'hssc-tgt-recruitment-2027','HSSC_TGT_ROH_Mewat_Advt_03_2027_1470_Posts_QuickSarkari.pdf'),
('a04','04/2027','HSSC Group C (Advt 04/2027)',1257,'hssc-advt-04-2027-recruitment','HSSC_CET_Group_C_Advt_04_2027_1257_Posts_QuickSarkari.pdf'),
('a05','05/2027','HSSC Group C (Advt 05/2027)',1230,'hssc-advt-05-2027-recruitment','HSSC_CET_Group_C_Advt_05_2027_1230_Posts_QuickSarkari.pdf'),
('a06','06/2027','HSSC Group C (Advt 06/2027)',1205,'hssc-advt-06-2027-recruitment','HSSC_CET_Group_C_Advt_06_2027_1205_Posts_QuickSarkari.pdf'),
('a07','07/2027','HSSC Group C (Advt 07/2027)',877,'hssc-advt-07-2027-recruitment','HSSC_CET_Group_C_Advt_07_2027_877_Posts_QuickSarkari.pdf'),
('a08','08/2027','HSSC Craft Instructor (Advt 08/2027)',600,'hssc-craft-instructor-recruitment-2027','HSSC_Craft_Instructor_Advt_08_2027_600_Posts_QuickSarkari.pdf'),
('a09','09/2027','Haryana Police SI (Advt 09/2027)',374,'haryana-police-si-recruitment-2027','Haryana_Police_SI_HSSC_Advt_09_2027_374_Posts_QuickSarkari.pdf')]
TXT={'a01':'/tmp/a01.txt','a02':'/tmp/a02.txt','a03':'/tmp/a03.txt','a04':'/tmp/a04.txt','a05':'/tmp/a05.txt','a06':'/tmp/a06.txt','a07':'/tmp/a07.txt','a08':'/tmp/a08.txt','b02':'/tmp/h26/56e8955e.txt','b04':'/tmp/h26/cca63c42.txt'}
advts=[]
for k,no,title,tot,slug,pdf in A27:
    advts.append(dict(k=k,no=no,title=title,total=tot,year=2027,pub='01.01.2027',start='2027-01-11',end='2027-01-25' if k=='a09' else '2027-01-23',
      apply='https://adv%s2027.hryssc.com/'%no[:2],post=QS+slug+'/',pdf=ORG+pdf,stage=None,age='21-27 years' if k=='a09' else '18-42 years',
      fee='General: Rs 150 (Male/Female), Haryana female Rs 75; DSC/OSC/BCA/BCB/EWS of Haryana: Male Rs 35, Female Rs 18; PwD/ESM/Ex-Agniveer of Haryana: no fee' if k=='a03' else 'No fee'))
advts+= [
 dict(k='b04',no='04/2026',title='HSSC Group C (Advt 04/2026)',total=4441,year=2026,pub='06.02.2026',start='2026-02-09',end='2026-02-23',post=QS+'hssc-advt-4-2026-group-c-recruitment/',
   stage='Advertisement: written exams going on group-wise from 16.01.2027 as per the HSSC schedule of 01.12.2026.',age='18-42 years',fee='No fee',
   note='Total includes 214 Junior Engineer (Civil) posts of Cat. 17(A)–17(E) added by the corrigendum of 16.03.2026.'),
 dict(k='b02',no='02/2026',title='HSSC Group C (Advt 02/2026)',total=1383,year=2026,pub='09.01.2026',start='2026-02-02',end='2026-02-15',post=QS+'hssc-advt-2-2026-group-c/',
   stage='Advertisement: group-wise written exams from 14.02.2027 to 28.02.2027 as per the HSSC schedule of 01.12.2026.',age='18-42 years',fee='No fee',
   note='Gas Room Operator (Cat. 36) raised from 2 to 32 posts by the corrigendum of 03.02.2026.'),
 dict(k='pc',no='01/2026',title='Haryana Police Constable (Advt 01/2026)',total=5500,year=2026,pub='01.01.2026',start='2026-01-11',end='2026-01-25',post=QS+'haryana-police-constable-pmt-pst-admit-card-2026/',
   stage='Physical tests: PMT of remaining male candidates 02–07.01.2027 and PST 01–07.01.2027 (Male GD and GRP). Female candidates schedule to come.',age='18-25 years',fee='No fee'),
 dict(k='s13',no='13/2024',title='HSSC Sports Quota Group C (Advt 13/2024)',total=369,year=2024,pub='16.08.2024',start='2024-08-24',end='2024-09-06',post=QS+'hssc-advt-13-2024-sports-quota-group-c-recruitment/',
   stage='Physical tests going on as per HSSC notices; Deputy Ranger PST held 23–29.11.2026.',age='As per post',fee='No fee'),
 dict(k='s12',no='12/2024',title='HSSC TGT Physical Education Sports Quota (Advt 12/2024)',total=76,year=2024,pub='16.08.2024',start='2024-08-24',end='2024-09-06',post=QS+'hssc-tgt-physical-education-advt-12-2024/',
   stage='Written exam (OMR) on 30.01.2027 (Saturday) as per the HSSC tentative schedule of 01.12.2026. Admit card to come.',age='18-42 years',
   fee='General: Rs 150 (Male), Haryana female Rs 75; SC/BC/EWS of Haryana: Male Rs 35, Female Rs 18; PwD/ESM of Haryana: no fee'),
]
EXAM={('b04',8):'16.01.2027',('b04',2):'17.01.2027',('b04',7):'23.01.2027',('b04',1):'24.01.2027',('b04',3):'13.02.2027',
      ('b02',4):'14.02.2027',('b02',10):'20.02.2027',('b02',2):'21.02.2027',('b02',5):'28.02.2027'}
CATS=['GEN','DSC','OSC','BCA','BCB','EWS']
def i(x):
    n=an4.num(x) if x is not None else 0
    return n or 0
posts=[]
def add(k,cat,group,dept,post,pay,total,v,esm,agv,pwd,qual,age,note=None):
    posts.append(dict(a=k,c=cat,g=group,d=cl(dept),p=cl(post),pay=cl(pay),t=total,v=v,e=esm,x=agv,w=pwd,q=cl(qual),age=age,note=note))
for k in ['a01','a02','a03','a04','a05','a06','a07','a08','b02','b04']:
    vac,q=an4.analyze('tbl/%s.json'%k); T=tq.tquals(TXT[k])
    tp={}
    if k=='a07':
        open('/tmp/_t.txt','w').write(open(TXT[k]).read().replace(' .0 ',' 0  '))
        for x in parse.parse('/tmp/_t.txt'):
            m=[re.search(r'F[PL]{2}\s*-?\s*\d+\s*[A-Z]?',c) for c in x['cols']]; m=[z for z in m if z]
            tp[str(x['cat'])]=m[0].group(0) if m else ''
    for r in vac:
        c=r['cat']; qual=q.get(c) or T.get(c) or ''
        if k=='a05' and int(c)>=40: qual='Graduation or its equivalent from a recognized University and Diploma in Coaching from National Institute of Sports in the relevant game; OR Diploma from National Institute of Sports with certificate of participation in Asian Games, Commonwealth Games, Asian Championships (Senior), Olympic Games or World Championships (Senior) in the relevant game.'
        if k=='b04' and c=='2': qual=q.get('1') or T.get('1')
        if k=='b04' and c=='4': qual=q.get('5') or T.get('5')
        if k=='b04' and c=='24': qual=q.get('23') or T.get('23')
        v={x:i(r.get(x)) for x in CATS}
        esm={x:i(r.get('ESM'+x)) for x in CATS[:5]}
        agv={x:i(r.get('EXAGV'+x)) for x in CATS}
        pwd={x:(r.get(x) or '').strip() for x in ['VH','HH','OH','MD']}
        tot=i(r['total'])
        if k=='b02' and c=='36':
            tot=32; v=dict(GEN=17,DSC=4,OSC=0,BCA=4,BCB=0,EWS=4); esm=dict(GEN=3,DSC=0,OSC=0,BCA=0,BCB=0); pwd=dict(VH='2',HH='1',OH='1',MD='1')
        s=sum(v.values())+sum(esm.values())+sum(agv.values())
        if s!=tot: print('SUMWARN',k,c,s,tot)
        pay=r.get('pay') or tp.get(c,'')
        add(k,c,r.get('group'),r.get('dept') or ('School Education' if k=='a03' else ''),r['post'],pay,tot,v,esm,agv,pwd,qual,None,
            'Increased from 2 to 32 posts (corrigendum 03.02.2026)' if (k=='b02' and c=='36') else None)
r10=dict(GEN=0,DSC=1,OSC=0,BCA=0,BCB=0,EWS=1)
vac5,q5=an4.analyze('tbl/a05.json');T5=tq.tquals(TXT['a05'])
add('a05','10',None,'Haryana Power Generation Corporation Ltd. Panchkula','Upper Divisional Clerk (Head Office Cadre)','FPL-5A',2,r10,{x:0 for x in CATS[:5]},{x:0 for x in CATS},dict(VH='2 (LV)',HH='0',OH='-',MD='-'),q5.get('10') or T5.get('10'),None)
# corrigendum 04/2026
JE=[('17(A)','Haryana Shehri Vikas Pradhikaran',[40,10,10,15,9,11],[8,1,1,2,3],110,['0','0','0','0'],'(i) Diploma in Civil Engineering or equivalent; (ii) Hindi up to Matric Standard.'),
('17(B)','Haryana State Agricultural Marketing Board',[29,7,7,11,7,8],[5,1,1,2,2],80,['1','1','1','0'],'(i) Degree or three years Diploma in Civil Engineering from a recognized University / Technical Education Board; (ii) Working knowledge on computer; and (iii) Hindi/Sanskrit upto Matric.'),
('17(C)','Haryana State Cooperative Labour & Construction Federation Ltd. (L/C Federation)',[6,1,0,1,1,0],[1,0,0,0,0],10,['0','0','0','0'],'(i) Diploma in Civil Engg. from Board of Technical Education or equivalent. (ii) Hindi/Sanskrit upto Matriculation as one of the subject.'),
('17(D)','Haryana Board of School Education',[1,0,0,0,0,0],[0,0,0,0,0],1,['0','0','0','0'],'(i) Passed 3 years National Certificate (Theoretical) course in the Civil Engineering conducted by the State Board of Technical Education Haryana or its equivalent. (ii) Knowledge of Hindi or Sanskrit up to Matric standard.'),
('17(E)','HVPNL',[5,1,1,2,0,2],[1,0,0,0,1],13,['0','1 (HH/PD)','0','0'],'(a) Full time 3 years Diploma in Civil Engineering from any Institute recognized by AICTE or by a State board of Technical Education with a minimum 60% marks (55% for SC candidates of Haryana domicile); OR Full time Bachelor degree in Civil Engineering from a recognised University with a minimum 60% marks (55% for SC of Haryana domicile); OR Full time Master Degree in Civil Engineering with a minimum 60% marks (55% for SC), in case of candidate having Bachelor Degree in Civil Engineering with marks less than 60% (55% for SC). (b) Must have passed Hindi/Sanskrit upto Matric standard or in higher education.')]
for c,d,v,e,t,w,q in JE:
    assert sum(v)+sum(e)==t
    add('b04',c,7,d,'Junior Engineer (Civil)','FPL-6',t,dict(zip(CATS,v)),dict(zip(CATS[:5],e)),{},dict(zip(['VH','HH','OH','MD'],w)),q,None,'Added by corrigendum dated 16.03.2026')
# Police SI
si_q='(i) Graduation from any recognized University or its equivalent. (ii) Hindi/Sanskrit up to Matric standard or higher education. (iii) No extra weightage will be given for any higher education. Physical: Male height 170 cm (168 cm for eligible reserved categories), chest 83 cm unexpanded (81 cm reserved) with 4 cm expansion; 2.5 km race in 12 minutes.'
add('a09','1',None,'Police Department, Haryana','Sub-Inspector (Male)','Level-6 (Rs 35,400)',353,dict(GEN=133,DSC=30,OSC=30,BCA=52,BCB=37,EWS=34),dict(GEN=11,DSC=3,OSC=3,BCA=2,BCB=1),dict(GEN=9,DSC=2,OSC=2,BCA=2,BCB=1,EWS=1),{},si_q,'21-27 years (as on 01.01.2027)')
add('a09','2',None,'Police Department, Haryana','Sub-Inspector (Male) (GRP Cadre)','Level-6 (Rs 35,400)',21,dict(GEN=9,DSC=2,OSC=1,BCA=2,BCB=2,EWS=1),dict(GEN=2,DSC=0,OSC=1,BCA=1,BCB=0),{},{},si_q,'21-27 years (as on 01.01.2027)')
pc_q='(i) 10+2 from a recognized education Board/Institution. (ii) Hindi/Sanskrit up to Matric standard or higher education. (iii) No extra weightage will be given for any higher education.'
for c,p,t,v,e in [('1','Male Constable (General Duty)',4500,[1620,405,405,630,360,450],[315,45,45,90,135]),('2','Female Constable (General Duty)',600,[216,54,54,84,48,60],[42,6,6,12,18]),('3','Male Constable (Government Railway Police)',400,[144,36,36,56,32,40],[28,4,4,8,12])]:
    assert sum(v)+sum(e)==t
    add('pc',c,None,'Police Department, Haryana',p,'Level-3 (Rs 21,700)',t,dict(zip(CATS,v)),dict(zip(CATS[:5],e)),{},{},pc_q,'18-25 years (as on 01.01.2026)')
for x in s13.parse('/tmp/h26/0c320101.txt'):
    c=x['c']; v=dict(GEN=c['GEN'],SC=c['SC'],BCA=c['BCA'],BCB=c['BCB'],EWS=c['EWS'])
    age=re.split(r'\s*\(On the first',x['age'])[0].replace('yrs.','years').replace('yrs','years').strip(' .')
    add('s13',x['cat'],None,x['dept'],x['post'],re.sub(r'^[-\s]+','',x['pay']).rstrip('.'),x['total'],v,{},{},{},x['qual'],age,'ESP/OSP sports quota')
q12='1. Graduate with Bachelor of Physical Education (B.P.Ed.) or Diploma in Physical Education (D.P.Ed) or its equivalent from a recognized university. 2. Certificate of having qualified Haryana Teacher Eligibility Test (HTET)/ School Teachers Eligibility Test (STET) in Physical Education Subject; and 3. Hindi or Sanskrit as one of the subject in Matric or Hindi as one of the subject in Higher Education. Note: Elementary Education, Haryana has given exemption from HTET/STET with the condition that the selected candidate must pass HTET/STET within 3 years of selection (on probation till then). Valid Sports Gradation Certificate (Type A, B or C) required.'
for c,p,v in [('1','TGT (Physical Education) Rest of Haryana (Male)',[22,9,8,5,5]),('2','TGT (Physical Education) Rest of Haryana (Female)',[9,5,4,3,3]),('3','TGT (Physical Education) Mewat Cadre (Male)',[1,1,0,0,0]),('4','TGT (Physical Education) Mewat Cadre (Female)',[1,0,0,0,0])]:
    add('s12',c,None,'Elementary Education, Haryana',p,'FPL-7, C-1 (Rs 44,900)',sum(v),dict(zip(['GEN','SC','BCA','BCB','EWS'],v)),{},{},{},q12,'18-42 years','ESP/OSP sports quota')
# levels
def levels(q):
    t=q.lower(); t=re.sub(r'(hindi|sanskrit)[^.;]{0,80}?(matric\w*|higher education)','',t)
    L=[]
    if re.search(r'master|m\.\s?a\b|m\.\s?sc|m\.\s?com|post.?graduat|\bmba\b|m\.\s?lib|\bmca\b|m\.\s?tech|\bm\.e\b',t): L.append('Post Graduate')
    if re.search(r'graduat|bachelor|degree|\bb\.\s?a\b|b\.\s?sc|b\.\s?com|b\.\s?tech|\bb\.e\b|ll\.?\s?b|\bbca\b|b\.\s?ed|pharm|\bbba\b|b\.\s?lib',t): L.append('Graduate')
    if 'diploma' in t: L.append('Diploma')
    if re.search(r'\biti\b|industrial training|national trade certificate|\bntc\b|apprenticeship',t): L.append('ITI')
    if re.search(r'10\s*\+\s*2|intermediate|senior secondary|12th|\+2\b',t): L.append('12th')
    if re.search(r'matric|10th|high school',t): L.append('10th')
    return L or ['See qualification']
import hgrp
GM={k:hgrp.groups(TXT[k]) for k in TXT}
for p in posts:
    gm=GM.get(p['a'],{}); c0=re.match(r'\d+',p['c']).group()
    if gm and c0 in gm: p['g']=gm[c0]
    p['lv']=levels(p['q'])
    if (p['a'],p['g']) in EXAM: p['ex']=EXAM[(p['a'],p['g'])]
    if p['a']=='b04' and p['g']==6: p['ex']='Male PMT held 14–17.12.2026; female PMT awaited'
    if p['a']=='b02' and p['c']=='1': p['ex']='PST held 23–30.11.2026; exam date awaited'
    if p['a'] in ('b02','b04') and 'ex' not in p: p['ex']='Exam date awaited (April–Dec 2027 schedule due in Feb 2027)'
    if not p['age']: p['age']=next(a['age'] for a in advts if a['k']==p['a'])
for a in advts:
    s=sum(p['t'] for p in posts if p['a']==a['k']); n=len([p for p in posts if p['a']==a['k']])
    print(a['k'],a['no'],'posts',n,'sum',s,'expected',a['total'],'OK' if s==a['total'] else 'MISMATCH')
    a['cats']=n
print('total',len(posts),sum(p['t'] for p in posts))
print('noqual',[(p['a'],p['c']) for p in posts if len(p['q'])<10])
print('nopay',[(p['a'],p['c']) for p in posts if not p['pay']])
posts.sort(key=lambda p:([a['k'] for a in advts].index(p['a']),int(re.match(r'\d+',p['c']).group()),p['c']))
json.dump(dict(advts=advts,posts=posts),open('data.json','w'),ensure_ascii=False)
NORM=[(r'^Sports','Sports & Youth Affairs'),(r'Power Generation','HPGCL (Power Generation Corp.)'),(r'^DMER|Medical Education','DMER (Medical Education & Research)'),
(r'^HSIIDC|Industrial and Infrastructure','HSIIDC'),(r'^HSAMB|Agricultur(e|al) Marketing','HSAMB (Agricultural Marketing Board)'),(r'^Irrigation','Irrigation & Water Resources'),
(r'^Food & Supplies','Food & Supplies'),(r'^Excise','Excise & Taxation'),(r'^HSVP|Shehri Vikas','HSVP (Shehri Vikas Pradhikaran)'),(r'^UHBVN|Uttar Haryana Bijli','UHBVN'),
(r'Dakshin Haryana Bijli|^DHBVN','DHBVN'),(r'Police Housing','Police Housing Corporation'),(r'^DG Police|Director General of Police|^Police Department','Haryana Police'),(r'^Forest','Forest'),
(r'^Prison','Prisons'),(r'^Welfare of SC','Welfare of SC & BC'),(r'^Women & Child','Women & Child Development'),(r'^Skill Development','Skill Development & Industrial Training'),
(r'^Registrar Coop','Registrar Cooperative Societies'),(r'^Haryana State Warehousing','Haryana State Warehousing Corporation'),(r'^Dakshin','DHBVN')]
d=json.load(open('data.json'))
for p in d['posts']:
    p['dn']=p['d']
    for pat,n in NORM:
        if re.search(pat,p['d'],re.I): p['dn']=n;break
    p['dn']=re.sub(r',?\s*Deptt\.?$','',p['dn']).strip()
json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
import collections;print(len(set(p['dn'] for p in d['posts'])))
