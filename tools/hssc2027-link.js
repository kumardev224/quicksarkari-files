// Interlink all HSSC 2027 (01.01.2027) advertisement posts. Usage in seed tab: await HSLINK(G, slugsToSave?)
window.HSP=[['HS01',42865,'drafts/hssc-advt-01-2027.js','hssc-cet-group-c-recruitment-2027','01/2027','2331','Canal Patwari, Auction Recorder, Sub Inspector, Supervisor','HSSC CET Group C Recruitment 2027 (Advt 01/2027)'],
['HS02',42868,'drafts/hssc-advt-02-2027.js','haryana-roadways-recruitment-2027','02/2027','2013','Conductor, Mechanic, Assistant Mechanic (Haryana Roadways)','Haryana Roadways Recruitment 2027 (Advt 02/2027)'],
['HS03',42871,'drafts/hssc-tgt-advt-03-2027.js','hssc-tgt-recruitment-2027','03/2027','1470','TGT ROH and Mewat Cadre','HSSC TGT Recruitment 2027 (Advt 03/2027)'],
['HS04',42874,'drafts/hssc-advt-04-2027.js','hssc-advt-04-2027-recruitment','04/2027','1257','Driver, Tyreman, HAFED Field Inspector, FSL Assistant','HSSC Advt 04/2027 Recruitment'],
['HS05',42877,'drafts/hssc-advt-05-2027.js','hssc-advt-05-2027-recruitment','05/2027','1230','Auditor, Accounts, Statistics, Junior Coach','HSSC Advt 05/2027 Recruitment'],
['HS06',42880,'drafts/hssc-advt-06-2027.js','hssc-advt-06-2027-recruitment','06/2027','1205','Assistant Lineman, JE Electrical / Civil, Electrician','HSSC Advt 06/2027 Recruitment'],
['HS07',42883,'drafts/hssc-advt-07-2027.js','hssc-advt-07-2027-recruitment','07/2027','877','Pharmacist, Lab Technician, OT Assistant, Dispenser','HSSC Advt 07/2027 Recruitment'],
['HS08',42886,'drafts/hssc-advt-08-2027.js','hssc-craft-instructor-recruitment-2027','08/2027','600','Craft Instructor (ITI), Employability Skill Instructor','HSSC Craft Instructor Recruitment 2027 (Advt 08/2027)'],
['HS09',42889,'drafts/haryana-police-si-advt-09-2027.js','haryana-police-si-recruitment-2027','09/2027','374','Sub-Inspector (Male), Haryana Police','Haryana Police SI Recruitment 2027 (Advt 09/2027)']];
window.HSLINKSPEC=function(sp,slug){const P=window.HSP,U=s=>'https://quicksarkari.com/'+s+'/',hs=P.map(p=>U(p[3])),N=P.length,tot=P.reduce((a,p)=>a+ +p[5],0);
sp.links=sp.links.map(l=>l[1]=='Official Website'?[l[0],l[1],'https://hssc.gov.in/advertisement']:l);
const tbl={title:`HSSC Recruitment 2027: All ${N} Advertisements (01.01.2027)`,head:['Advertisement','Posts','Main Posts'],rows:P.map(p=>[p[3]==slug?`<strong>Advt. ${p[4]} (this post)</strong>`:`<a href="${U(p[3])}">HSSC Advt. ${p[4]}</a>`,p[5],p[6]]).concat([['<strong>Total</strong>',`<strong>${tot}</strong>`,'Apply online from 11.01.2027 (last date 23.01.2027; Police SI 25.01.2027)']])};
sp.tables=sp.tables.filter(t=>!/All \d+ Advertisements/.test(t.title)).concat([tbl]);
const F='https://quicksarkari.com/hssc-recruitment-finder/';sp.related=[[F,'HSSC Recruitment Finder: Search Vacancy and Qualification of All HSSC Posts']].concat(sp.related.filter(r=>!hs.includes(r[0])&&r[0]!=F).slice(0,2)).concat(P.filter(p=>p[3]!=slug).map(p=>[U(p[3]),p[7]+' – '+p[5]+' Posts']));return sp};
