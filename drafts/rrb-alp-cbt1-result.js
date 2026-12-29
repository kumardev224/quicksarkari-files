// RRB ALP CEN 01/2026 CBT-1 result (zone-wise), 29.12.2026
window.ALPR = (function () {
  const R = QSB.red, B = x => `<strong>${x}</strong>`;
  const P = 'https://quicksarkari.org/wp-content/uploads/2026/12/';
  const SC = 'https://rrb.digialm.com/EForms/configuredHtml/33244/102956/cOPXnjiLXCY5nEw5Vt/login.html';
  const ZONES = ['Ahmedabad', 'Ajmer', 'Bengaluru', 'Bhopal', 'Bhubaneswar', 'Bilaspur', 'Chandigarh', 'Chennai', 'Gorakhpur', 'Guwahati', 'Jammu-Srinagar', 'Kolkata', 'Malda', 'Mumbai', 'Muzaffarpur', 'Patna', 'Prayagraj', 'Ranchi', 'Secunderabad', 'Siliguri', 'Thiruvananthapuram'];
  // declared zones: name -> [shortlisted, pdf, cutoffs {UR,SC,ST,OBC,EWS,EXSM}]
  const DEC = { 'Ajmer': [10650, P + 'RRB_Ajmer_ALP_CBT1_Result_Cutoff_2026_CEN_01-2026_QuickSarkari.pdf', ['73.1758', '56.57223', '53.0419', '60.44444', '40.06429', '30.22979']], 'Bilaspur': [8917, P + 'RRB_Bilaspur_ALP_CBT1_Result_2026_CEN_01-2026_QuickSarkari.pdf', ['58.21862', '43.06208', '46.20344', '30.00425', '40.02927', '40.44444'], P + 'RRB_Bilaspur_ALP_CBT1_Cutoff_2026_CEN_01-2026_QuickSarkari.pdf'] };
  const VAC = [["RRB Ahmedabad", 210, 51, 139, 78, 39, 517], ["RRB Ajmer", 318, 52, 174, 115, 59, 718], ["RRB Prayagraj", 346, 59, 107, 60, 38, 610], ["RRB Bengaluru", 80, 20, 54, 31, 15, 200], ["RRB Bhopal", 223, 19, 131, 87, 23, 483], ["RRB Bhubaneswar", 545, 129, 308, 179, 90, 1251], ["RRB Bilaspur", 298, 72, 192, 107, 53, 722], ["RRB Chandigarh", 56, 20, 49, 39, 23, 187], ["RRB Chennai", 93, 14, 41, 24, 14, 186], ["RRB Gorakhpur", 28, 12, 17, 11, 37, 105], ["RRB Guwahati", 272, 68, 164, 109, 63, 676], ["RRB Jammu-Srinagar", 158, 44, 110, 58, 30, 400], ["RRB Kolkata", 681, 118, 229, 232, 171, 1431], ["RRB Malda", 289, 71, 193, 107, 53, 713], ["RRB Mumbai", 411, 171, 433, 241, 118, 1374], ["RRB Muzaffarpur", 91, 34, 69, 82, 66, 342], ["RRB Patna", 62, 15, 41, 23, 12, 153], ["RRB Ranchi", 721, 180, 472, 328, 155, 1856], ["RRB Secunderabad", 879, 155, 556, 300, 149, 2039], ["RRB Siliguri", 243, 60, 161, 90, 46, 600], ["RRB Thiruvananthapuram", 28, 1, 22, 8, 5, 64]];
  const T = (cls, inner) => `<!-- wp:table {"hasFixedLayout":false,"className":"${cls}"} -->\n<figure class="wp-block-table ${cls}"><table>${inner}</table></figure>\n<!-- /wp:table -->\n\n`;
  function zoneTable() {
    const dec = ZONES.filter(z => DEC[z]), rest = ZONES.filter(z => !DEC[z]);
    const rows = dec.map(z => `<tr><td>RRB ${z} (${DEC[z][0]})</td><td><a href="${DEC[z][1]}" target="_blank" rel="noopener"><strong>Result PDF</strong></a></td>${DEC[z][2] ? `<td><a href="${DEC[z][3] || DEC[z][1]}" target="_blank" rel="noopener"><strong>Cut Off PDF</strong></a></td>` : '<td>Cut Off Awaited</td>'}</tr>`).concat(rest.map(z => `<tr><td>RRB ${z}</td><td>Result Awaited</td><td>Result Awaited</td></tr>`));
    return T('qs-tbl', '<thead><tr><th>RRB Zone</th><th>Result PDF</th><th>Cut Off PDF</th></tr></thead><tbody>' + rows.join('') + '</tbody>');
  }
  function cutoff() {
    const dec = ZONES.filter(z => DEC[z]);
    let c = `<!-- wp:heading {"level":3,"className":"qs-h"} -->\n<h3 class="wp-block-heading qs-h">RRB ALP CBT-1 Cut Off Marks 2026 (RRB Wise)</h3>\n<!-- /wp:heading -->\n\n`;
    c += T('qs-tbl', '<thead><tr><th>RRB Zone</th><th>Shortlisted for CBT-2</th><th>UR Cut Off</th><th>SC Cut Off</th><th>ST Cut Off</th><th>OBC Cut Off</th><th>EWS Cut Off</th><th>ExSM Cut Off</th></tr></thead><tbody>' + dec.map(z => '<tr>' + ['RRB ' + z, B(DEC[z][0].toLocaleString('en-IN'))].concat(DEC[z][2] || ['Awaited', 'Awaited', 'Awaited', 'Awaited', 'Awaited', 'Awaited']).map(x => `<td>${x}</td>`).join('') + '</tr>').join('') + '</tbody>');
    c += T('qs-txt', '<tbody><tr><td class="has-text-align-left" data-align="left">These are the normalised cut-off marks (out of 100) of the candidates shortlisted for CBT-2 in each RRB. The candidature of all shortlisted candidates is provisional; being called for CBT-2 does not give any right to appointment. Cut-off of other RRBs will be added when they are declared.</td></tr></tbody>');
    return c;
  }
  // user 29.12: cut-off section goes just above the Important Links section (heading + search box + zone table + links)
  function build(widget) {
    const h = QSB.build(spec(widget));
    const j = h.indexOf('Important Links</h3>');
    const i = h.lastIndexOf('<!-- wp:heading', j);
    return h.slice(0, i) + cutoff() + h.slice(i);
  }
  function spec(widget) {
    const dec = ZONES.filter(z => DEC[z]);
    const tot = dec.reduce((a, z) => a + DEC[z][0], 0);
    return {
      lu: `RRB Bilaspur has also declared the ${R('RRB ALP CBT-1 result')} (CEN 01/2026) on 29.12.2026, shortlisting ${R('8,917 candidates')} for CBT-2 (UR cut-off 58.21862). RRB Ajmer (10,650) declared its result earlier today. Results of other RRBs will be added here as they are released. The score card link is open from 30.12.2026 for 15 days, and CBT-2 is tentatively on ${R('02 and 03 February 2027')}.`,
      luDate: '29.12.2026', k: 'RRB ALP Result 2026', short: 'RRB ALP CBT-1 Result 2026',
      intro: `The Railway Recruitment Boards (RRBs) have started releasing the RRB ALP CBT-1 Result 2026 for CEN No. 01/2026 (14,627 posts of Assistant Loco Pilot). On 29.12.2026, RRB Ajmer (10,650 candidates, with normalised cut-off marks) and RRB Bilaspur (8,917 candidates, UR cut-off 58.21862) declared their results, shortlisting candidates for the 2nd Stage CBT (CBT-2). The CBT-1 was held from 03.11.2026 to 05.11.2026. The roll numbers (14 digits) in the result PDF are in ascending order, not in order of merit. Candidates can check their individual result and score card by logging in with their Registration Number and Date of Birth from 30.12.2026 for 15 days. The CBT-2 is tentatively scheduled for 02 and 03 February 2027, and the exam city intimation will be available about 10 days before the exam. Results of the remaining RRBs will be added to this page as they are declared.`,
      ov: [['Total Posts', '14627'], ['CBT-2 Date', R('02-03.02.2027')], ['Score Card', 'From 30.12.2026']],
      banner: ['Railway Recruitment Boards (RRBs)', 'RRB ALP CBT-1 Result 2026', 'CEN No. 01/2026 – Assistant Loco Pilot', 'Zone Wise Result & Cut Off'],
      overview: [['Recruitment Organisation', 'Railway Recruitment Boards (RRBs)'], ['Post Name', 'Assistant Loco Pilot (ALP)'], ['Advt. No.', 'CEN No. 01/2026'], ['Total Vacancy', '14627'], ['Pay Scale', 'Level-2 (Initial Pay: Rs. 19,900/-)'], ['Result Type', 'CBT-1 Result & CBT-2 Shortlist (RRB wise)'], ['Shortlisted So Far', `${tot.toLocaleString('en-IN')} (${dec.map(z => 'RRB ' + z).join(', ')})`], ['Official Website', 'rrb.indianrailways.gov.in']],
      dates: [['Notification Date', '14.05.2026'], ['Apply Start Date', '15.05.2026'], ['Last Date to Apply', '14.06.2026'], ['CBT-1 Exam', '03.11.2026 to 05.11.2026'], ['Answer Key & Objection', '12.11.2026 to 19.11.2026'], ['CBT-1 Result', R('29.12.2026 onwards (RRB wise)')], ['Score Card Link', '30.12.2026 (for 15 days)'], ['CBT-2 Exam City Slip', 'About 10 days before CBT-2'], ['CBT-2 Exam Date', R('02.02.2027 & 03.02.2027 (Tentative)')]],
      fees: [['General / OBC / EWS', 'Rs. 500/- (Rs. 400 refunded on appearing in CBT-1)'], ['SC / ST / ExSM / Female / Transgender / Minorities / EBC', 'Rs. 250/- (fully refunded on appearing in CBT-1)']],
      age: '18 to 30 years as on 01.07.2026 (born between 02.07.1996 and 01.07.2008 for UR / EWS). Relaxation: SC / ST 5 years, OBC (NCL) 3 years, ex-servicemen and railway staff as per notification',
      tables: [{ head: ['Post Name', 'Vacancy', 'Qualification'], rows: [['Assistant Loco Pilot (ALP)', '14627', 'Matriculation + ITI (Fitter, Electrician, Instrument Mechanic, Millwright, Mechanic Radio & TV, Electronics Mechanic, Mechanic Motor Vehicle, Wireman, Tractor Mechanic, Armature & Coil Winder, Mechanic Diesel, Heat Engine, Turner, Machinist, RAC Mechanic) or Act Apprenticeship in these trades, OR Matriculation + 3 years Diploma (Mechanical / Electrical / Electronics / Automobile); Degree in these branches also accepted']] },
      { head: ['RRB', 'UR', 'EWS', 'OBC', 'SC', 'ST', 'Total'], rows: VAC.map(r => r.map((x, i) => i === 6 ? B(x) : String(x))).concat([[B('Total'), B('6032'), B('1365'), B('3662'), B('2309'), B('1259'), B('14627')]]) }],
      vacNote: 'RRB wise vacancy as per the revised vacancy notice of CEN 01/2026 (total increased to 14627).',
      selTitle: 'RRB ALP 2026 Selection Process',
      sel: [['CBT-1', 'Completed (03.11.2026 to 05.11.2026); qualifying, used to shortlist for CBT-2'], ['CBT-2', '02 and 03 February 2027 (Tentative); Part A and Part B'], ['CBAT', 'Computer Based Aptitude Test for candidates shortlisted after CBT-2'], ['DV & Medical', 'Document Verification and Medical Examination (A-1 medical standard)']],
      stepsTitle: 'How to Check RRB ALP Result 2026',
      steps: ['Enter your 14-digit roll number in the result search box below and click Check Result.', 'Or open the Result PDF of your RRB from the zone wise table and press Ctrl + F to find your roll number.', 'Check the category wise normalised cut-off marks of your RRB.', 'Open the Score Card link (from 30.12.2026) and log in with your Registration Number and Date of Birth to see your marks.', 'If shortlisted, prepare for CBT-2 and watch for the exam city slip about 10 days before the exam.'],
      widget: widget + zoneTable(),
      links: [['RRB ALP CBT-1 Score Card (from 30.12.2026)', 'Score Card', SC], ['RRB ALP Answer Key 2026', 'Answer Key', 'https://quicksarkari.com/rrb-alp-answer-key-2026/'], ['RRB ALP Recruitment 2026 (CEN 01/2026)', 'Notification', 'https://quicksarkari.com/railway-rrb-alp-recruitment-cen-01-2026/'], ['RRB ALP Syllabus & Exam Pattern', 'Syllabus', 'https://quicksarkari.com/rrb-alp-syllabus-exam-pattern-selection-process/'], ['Official Website', 'RRB Ajmer', 'https://www.rrbajmer.gov.in/']],
      hiH: 'RRB ALP रिजल्ट 2026: हिंदी में जानकारी',
      hi: 'रेलवे भर्ती बोर्ड ने CEN 01/2026 के तहत असिस्टेंट लोको पायलट (ALP) के 14,627 पदों की CBT-1 परीक्षा (03 से 05 नवंबर 2026) का रिजल्ट जारी करना शुरू कर दिया है। 29.12.2026 को RRB अजमेर (10,650 उम्मीदवार, UR कट-ऑफ 73.1758) और RRB बिलासपुर (8,917 उम्मीदवार, UR कट-ऑफ 58.21862) ने रिजल्ट जारी किया है, जिनमें इतने उम्मीदवारों को CBT-2 के लिए शॉर्टलिस्ट किया गया है। उम्मीदवार 30.12.2026 से 15 दिन तक रजिस्ट्रेशन नंबर और जन्मतिथि से अपना स्कोर कार्ड देख सकते हैं। CBT-2 परीक्षा 02 और 03 फरवरी 2027 को संभावित है। बाकी RRB के रिजल्ट जारी होते ही इसी पेज पर जोड़े जाएंगे।',
      other: [['Roll Number', '14 digits; list in ascending order, not merit'], ['Score Card', 'Login with Registration Number and Date of Birth, from 30.12.2026 for 15 days'], ['CBT-2 Intimation', 'Through website, SMS and email about 10 days before the exam'], ['Candidature', 'Provisional; RRB may cancel it at any stage for wrong data or malpractice']],
      related: [['https://quicksarkari.com/rrb-alp-answer-key-2026/', 'RRB ALP Answer Key 2026'], ['https://quicksarkari.com/railway-rrb-alp-recruitment-cen-01-2026/', 'RRB ALP Recruitment 2026'], ['https://quicksarkari.com/rrb-alp-syllabus-exam-pattern-selection-process/', 'RRB ALP Syllabus & Exam Pattern']],
      faqs: [['Is the RRB ALP CBT-1 Result 2026 out?', 'Yes. RRB Ajmer and RRB Bilaspur declared it on 29.12.2026; other RRBs are releasing their results zone wise.'], ['How many candidates qualified in RRB Bilaspur ALP CBT-1?', '8,917 candidates have been shortlisted for CBT-2.'], ['How many candidates qualified in RRB Ajmer ALP CBT-1?', '10,650 candidates have been shortlisted for CBT-2.'], ['What is the RRB Ajmer ALP cut-off for UR?', '73.1758 (normalised marks).'], ['When is the RRB ALP CBT-2 exam?', 'Tentatively on 02 and 03 February 2027.'], ['How can I check my RRB ALP score card?', 'Log in with your Registration Number and Date of Birth on the score card link from 30.12.2026 for 15 days.']],
      source: 'RRB Ajmer and RRB Bilaspur CBT-1 result notices for ALP CEN 01/2026 dated 29.12.2026.', checked: '29.12.2026'
    };
  }
  return { spec, build, DEC, ZONES, zoneTable };
})();
