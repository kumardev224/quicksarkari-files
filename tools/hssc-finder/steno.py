import json,re
CATS=['GEN','DSC','OSC','BCA','BCB','EWS']
H='Hindi Shorthand at a speed of 64 words per minute and transcription at a speed of 11 words per minute and mistakes should not exceed 8%.'
E80='English Shorthand at a speed of 80 words per minute and transcription at a speed of 15 words per minute and mistakes should not exceed 8%.'
E100='English Shorthand at a speed of 100 words per minute and transcription at a speed of 20 words per minute and mistakes should not exceed %s.'
H80='Hindi Shorthand at a speed of 80 words per minute and transcription at a speed of 15 words per minute and mistakes should not exceed %s.'
Q={1:'10+2 or equivalent or Graduate. '+H,
2:'10+2 or equivalent or Graduate. '+E80,
3:'Graduation. English Shorthand/Typing speed of 80/30 words per minute and mistakes should not exceed 8%.',
4:'Graduate. Marks 60% or above with 1 year experience with minimum typing speed in English of 35 words per minute on Computer and Shorthand speed 80 words per minute and mistakes should not exceed 8%.',
5:'10+2. '+E100%'8%',6:'Graduation. '+E100%'8%',
7:'(i) Graduate from a recognized University. (ii) Should have passed a competitive test held by the Corporation at the time of recruitment at a minimum speed of 100 WPM in shorthand and 40 WPM in type-writing. (iii) Minimum 2 years experience as Steno-typist; mistakes should not exceed 8%.',
8:'Graduate (2nd Division) with English Shorthand/Typewriting speed at 100/40 w.p.m. respectively with 5 years relevant experience; mistakes should not exceed 8%.',
9:'10+2 or Graduate. '+E100%'4%',
10:'10+2 or its equivalent or Graduate. '+E80+' AND '+H,
11:'10+2 first division or Graduate (for ESM 10+2). '+E80+' AND '+H,
12:'10+2 1st Division or Graduate 2nd Division (for Ex-Serviceman, 10+2 or 15 years service in the Army with Army certificate of Class-1). '+E80+' AND '+H,
13:'Graduation. '+E80+' AND '+H,
14:'10+2 or equivalent or Graduation. '+E100%'8%'+' AND '+H80%'8%'+' For Haryana State Pollution Control Board, mistakes should not exceed 4%.',
15:'10+2 first division or Graduate (for ESM 10+2). '+E100%'8%'+' AND '+H80%'8%',
16:'Graduation with a minimum 60% marks (General) and 55% marks (SC of Haryana domicile) from any University recognized by the Government of Haryana. '+E100%'8%'+' AND '+H80%'8%',
17:'Graduation with a minimum 60% marks (General and other categories) and 55% marks (SC of Haryana domicile); or Post Graduation with the same minimum marks if Graduation marks are lower. '+E100%'8%'+' AND '+H80%'8%',
18:'Graduation. '+E100%'8%'+' AND '+H80%'8%',
19:'10+2 or equivalent or Graduate. '+E100%'4%'+' AND '+H80%'4%',
20:'10+2 first division or Graduate (for ESM 10+2). '+E100%'4%'+' AND '+H80%'4%',
21:'Graduate. '+E100%'4%'+' AND '+H80%'4%'}
R=[(1,1,'Various Deptt./Boards/Corporations','Steno Typist (Hindi)','FPL-2',[76,20,17,28,16,20],[16,2,1,4,8],208,[1,0,2,2]),
(2,2,'Various Deptt./Boards/Corporations','Steno Typist (English)','FPL-2',[252,59,42,68,41,54],[32,8,3,14,11],584,[3,3,12,8]),
(3,2,'Haryana State Warehousing Corporation','Steno Typist (English)','FPL-2',[0,1,1,0,0,0],[0,0,0,0,0],2,[0,0,0,0]),
(4,2,'Haryana Dairy Development Cooperative Federation','Executive Assistant (Steno)','FPL-6',[4,1,0,0,0,1],[0,0,0,0,0],6,[0,0,0,0]),
(5,2,'Hospitality Organisation Haryana, Local Audit Department','Junior Scale Stenographer (English)','FPL-4',[2,0,0,0,0,0],[0,0,0,0,0],2,[0,0,0,0]),
(6,2,'Skill Development and Industrial Training, Haryana','Junior Scale Stenographer (English)','FPL-4',[1,1,0,1,0,0],[0,0,0,0,0],3,[0,1,0,0]),
(7,2,'Haryana Seeds Development Corporation','Junior Scale Stenographer (English)','FPL-4',[1,0,0,0,0,0],[0,0,0,0,0],1,[0,0,0,0]),
(8,2,'HSIIDC','Stenographer Gr. II (English)','FPL-4',[29,6,6,9,5,7],[3,1,1,2,2],71,[1,1,0,0]),
(9,2,'Excise & Taxation, Secondary Education, Irrigation and Water Resources, Prosecution Deptt.','Senior Scale Stenographer (English) / Circle Stenographer / Stenographer-cum-Librarian','FPL-6',[20,5,4,7,3,6],[5,1,0,1,2],54,[0,0,0,0]),
(10,3,'Various Deptt./Boards/Corporations','Steno Typist (Both)','FPL-2',[171,47,31,59,39,44],[30,2,1,7,5],436,[6,3,4,2]),
(11,3,'Chief Secretary to Govt. Haryana, Haryana State Federation of Coop. Sugar Mills Ltd., Revenue & Disaster Management','Steno Typist (Both)','FPL-2',[84,28,11,28,18,14],[15,2,2,4,3],209,[3,0,4,0]),
(12,3,'HAFED','Steno Typist (Both)','FPL-2',[15,4,3,5,3,4],[3,1,0,1,1],40,[0,0,2,0]),
(13,3,'Haryana State Agricultural Marketing Board','Steno Typist (Both)','FPL-2',[6,2,1,2,1,2],[1,0,0,1,1],17,[0,0,0,0]),
(14,3,'Various Deptt./Boards/Corporations','Junior Scale Stenographer (Both)','FPL-4',[29,5,1,7,3,6],[3,0,0,1,0],55,[0,0,0,0]),
(15,3,'Haryana State Federation of Coop. Sugar Mills Ltd., Revenue & Disaster Management','Junior Scale Stenographer (Both)','FPL-4',[0,2,0,2,0,0],[0,0,0,0,0],4,[0,0,0,0]),
(16,3,'HPGCL','Junior Scale Stenographer (Both)','FPL-4',[5,1,1,2,1,1],[1,0,0,0,0],12,[2,0,0,0]),
(17,3,'DHBVNL and UHBVNL','Junior Scale Stenographer (Both)','FPL-4',[65,18,16,26,14,19],[13,2,1,4,6],184,[3,2,2,0]),
(18,3,'Haryana Shehri Vikas Pradhikaran','Junior Scale Stenographer (Both)','FPL-4',[3,1,0,0,0,1],[0,0,0,0,0],5,[0,0,0,0]),
(19,3,'Various Deptt./Boards/Corporations','Senior Scale Stenographer (Both)','FPL-6',[15,4,3,4,3,6],[1,1,0,1,2],40,[0,0,1,0]),
(20,3,'Revenue & Disaster Management','Senior Scale Stenographer (Both) / Stenographer (Both)','FPL-6',[0,1,0,0,0,1],[0,0,0,0,0],2,[0,0,0,0]),
(21,3,'Chief Electoral Officer, DG Police, HSVP, HSAMB','Senior Scale Stenographer (Both)','FPL-6',[12,2,0,1,0,2],[0,0,0,0,0],17,[0,0,0,0])]
def levels(q):
    t=q.lower(); L=[]
    if re.search(r'post.?graduat',t): L.append('Post Graduate')
    if re.search(r'graduat',t): L.append('Graduate')
    if re.search(r'10\s*\+\s*2',t): L.append('12th')
    return L
posts=[]
for c,g,d,p,pay,v,e,t,w in R:
    assert sum(v)+sum(e)==t,(c,sum(v)+sum(e),t)
    posts.append(dict(a='b03',c=str(c),g=g,d=d,p=p,pay=pay,t=t,v=dict(zip(CATS,v)),e=dict(zip(CATS[:5],e)),x={x:0 for x in CATS},
      w=dict(zip(['VH','HH','OH','MD'],[str(x) for x in w])),q=Q[c],age='18-42 years',note='As per corrigendum dated 05.02.2026',lv=levels(Q[c]),dn=d if not d.startswith('Various') else 'Various Departments',ex='Skill test 01–20.03.2027'))
gs={g:sum(x[7] for x in R if x[1]==g) for g in (1,2,3)};print(gs,sum(gs.values()))
adv=dict(k='b03',no='03/2026',title='HSSC Stenographer Group C (Advt 03/2026)',total=1952,year=2026,pub='09.01.2026',start='2026-02-06',end='2026-02-20',
 post='https://quicksarkari.com/hssc-advt-3-2026-steno-recruitment/',pdf='https://quicksarkari.org/wp-content/uploads/2026/01/HSSC-Advt-03_2026-Notification-Steno-Group-C-Posts.pdf',
 stage='Stenography skill test 01.03.2027 to 20.03.2027 (all three groups) as per the HSSC tentative schedule of 01.12.2026. Admit card to come.',age='18-42 years',fee='No fee',
 note='Posts as per the corrigendum of 05.02.2026 (Group 1: 208, Group 2: 723, Group 3: 1021). Hindi or Sanskrit in Matric or higher education is needed for all posts.',cats=len(posts))
json.dump(dict(adv=adv,posts=posts),open('/tmp/s3/steno.json','w'),ensure_ascii=False)
