// RRB Technician Grade-III Result 2026 (CEN 02/2026) – zone-wise, new post
window.T3R = (function () {
  const R = QSB.red, B = x => `<strong>${x}</strong>`;
  const P = 'https://quicksarkari.org/wp-content/uploads/2026/12/';
  const RRB = 'https://rrb.indianrailways.gov.in/';
  const ZONES = ['Ahmedabad', 'Ajmer', 'Bengaluru', 'Bhopal', 'Bhubaneswar', 'Bilaspur', 'Chandigarh', 'Chennai', 'Gorakhpur', 'Guwahati', 'Jammu-Srinagar', 'Kolkata', 'Malda', 'Mumbai', 'Muzaffarpur', 'Patna', 'Prayagraj', 'Ranchi', 'Secunderabad', 'Siliguri', 'Thiruvananthapuram'];
  // zone: [count, dvPdf, cutoffPdf(one page), date]
  const DEC = { 'Ajmer': [208, P + 'RRB_Technician_Gr_III_CEN_02_2026_DV_List_Ajmer_QuickSarkari.pdf', P + 'RRB_Technician_Gr_III_CEN_02_2026_Cutoff_Ajmer_QuickSarkari.pdf', '30.12.2026'] };
  const T = (cls, inner) => `<!-- wp:table {"hasFixedLayout":false,"className":"${cls}"} -->\n<figure class="wp-block-table ${cls}"><table>${inner}</table></figure>\n<!-- /wp:table -->\n\n`;
  const H3 = t => `<!-- wp:heading {"level":3,"className":"qs-h"} -->\n<h3 class="wp-block-heading qs-h">${t}</h3>\n<!-- /wp:heading -->\n\n`;
  const A = (u, t) => `<a href="${u}" target="_blank" rel="noopener"><strong>${t}</strong></a>`;
  // Ajmer cut-off (Cat No, Rly, UR, SC, ST, OBC, EWS, ESM, PwBD)
  const AJ = [['6', 'NWR', '84.84001', '-', '-', '-', '80.59521', '50.31759', '-'], ['7', 'NWR', '86.45694', '-', '-', '85.10003', '80.15873', '68.22715', 'R-HI 46.0852'], ['9', 'NWR', '87.79539', '86.08263', '79.58279', '86.15333', '81.15425', '53.46104', '-'], ['10', 'NWR', '87.43105', '84.31034', '-', '97.27891', '-', '-', '-'], ['12', 'WCR', '81.07054', '72.0093', '-', '80.8474', '77.21089', '59.9647', 'R-VI 43.03388'], ['14', 'NWR', '-', '98.63946', '-', '-', '-', '-', '-'], ['14', 'WCR', '98.63946', '87.29772', '-', '-', '97.27891', '69.05163', '-'], ['15', 'WCR', '98.63946', '-', '-', '-', '-', '-', '-'], ['16', 'NWR', '84.0136', '-', '72.81124', '82.85578', '-', '43.43367', '-'], ['18', 'NWR', '85.21829', '84.53623', '77.55397', '-', '81.05611', '43.09518', 'R-LD 57.75644'], ['19', 'NWR', '77.74756', '70.7483', '70.04054', '-', '72.78911', '37.02148', 'R-LD 64.19493'], ['20', 'NWR', '88.0367', '73.39316', '-', '-', '-', '-', 'R-LD 51.4265'], ['22', 'NWR', '48.71098', '34.8429', '-', '32.13312', '-', '-', '-'], ['23', 'NWR', '53.40136', '-', '-', '-', '-', '-', '-'], ['25', 'NWR', '80.61753', '64.74022', '63.81682', '78.14777', '-', '-', '-']];
  function zoneBlock() {
    const dec = ZONES.filter(z => DEC[z]), rest = ZONES.filter(z => !DEC[z]);
    let c = H3('RRB Technician Grade-III Cut Off Marks 2026 (RRB Ajmer)');
    c += T('qs-tbl', '<thead><tr><th>Cat No.</th><th>Railway</th><th>UR</th><th>SC</th><th>ST</th><th>OBC</th><th>EWS</th><th>ESM</th><th>PwBD</th></tr></thead><tbody>' + AJ.map(r => '<tr>' + r.map(x => `<td>${x}</td>`).join('') + '</tr>').join('') + '</tbody>');
    c += T('qs-txt', '<tbody><tr><td class="has-text-align-left" data-align="left">Cut-off marks are out of 100 (normalised CBT marks) for candidates shortlisted for DV. Cat No. is the post category number of CEN 02/2026. A "-" means no cut-off was given for that category, as ExSM / PwBD candidates were allotted there under horizontal reservation. Cut-off of other RRBs will be added when they are declared.</td></tr></tbody>');
    c += H3('RRB Technician Grade-III Result 2026: Zone-wise DV List');
    c += T('qs-tbl', '<thead><tr><th>RRB Zone</th><th>Gr-III DV List</th><th>Gr-III Cut Off</th></tr></thead><tbody>' + dec.map(z => `<tr><td>RRB ${z} (${DEC[z][3]})</td><td>${A(DEC[z][1], 'DV List (' + DEC[z][0] + ')')}</td><td>${A(DEC[z][2], 'Cut Off PDF')}</td></tr>`).concat(rest.map(z => `<tr><td>RRB ${z}</td><td>Available Soon</td><td>Available Soon</td></tr>`)).join('') + '</tbody>');
    return c;
  }
  function spec() {
    const dec = ZONES.filter(z => DEC[z]);
    return {
      lu: `RRB Ajmer has released the ${R('Technician Grade-III result')} (CEN 02/2026), shortlisting ${R('208 candidates')} for Document Verification and Medical Examination, along with category-wise cut-off marks. The score card is available from ${R('30.12.2026 (6 PM) to 13.01.2027')}. Results of the other RRBs will be added here as they are released.`,
      luDate: '30.12.2026', k: 'RRB Technician Grade 3 Result 2026', short: 'RRB Technician Gr-III',
      intro: `The Railway Recruitment Boards (RRBs) have started declaring the result of the Computer Based Test (CBT) for Technician Grade-III posts under CEN No. 02/2026 (7,002 Grade-III posts). On 30.12.2026, RRB Ajmer published the roll numbers of 208 candidates provisionally shortlisted for Document Verification (DV) and Medical Examination on the basis of the CBT held from 06.10.2026 to 09.10.2026, together with category-wise cut-off marks out of 100 for North Western Railway (NWR) and West Central Railway (WCR) posts. The roll numbers are in ascending order, not in order of merit. Candidates can view their CBT score card by logging in with their registration number and date of birth from 6 PM of 30.12.2026 to 13.01.2027. A separate DV schedule will be issued with e-call letters, and shortlisted candidates must upload scanned documents on the OIRMS RRB DV portal (oirms-ir.gov.in/rrbdv) before their DV, and come prepared to stay 3 to 4 days for DV and the medical examination at nominated Railway hospitals. Results of the other RRBs will be added to this page zone-wise as they are released.`,
      ov: [['Gr-III Posts', '7,002'], ['Result Date', '30.12.2026'], ['Next Stage', 'DV & Medical']],
      banner: ['Railway Recruitment Boards (RRBs)', 'RRB Technician Grade 3 Result 2026', 'CEN 02/2026 – DV & Medical Shortlist', 'Zone-wise Result PDF & Cut Off'],
      overview: [['Organization', 'Railway Recruitment Boards (RRBs), Ministry of Railways'], ['Post Name', 'Technician Grade-III'], ['Advt. No.', 'CEN 02/2026'], ['Total Vacancy', '7,002 (Grade-III)'], ['Pay Scale', 'Level-2 (Rs. 19,900)'], ['CBT Date', '06.10.2026 to 09.10.2026'], ['Result Status', 'RRB Ajmer declared (208 for DV); other RRBs awaited'], ['Next Stage', 'Document Verification and Medical Examination'], ['Official Website', 'rrb.indianrailways.gov.in']],
      dates: [['Notification Date', '30.06.2026'], ['Apply Start Date', '30.06.2026'], ['Last Date to Apply', '29.07.2026'], ['CBT Exam', '06.10.2026 to 09.10.2026'], ['Answer Key and Objections', '15.10.2026 to 22.10.2026'], [B('Gr-III Result (RRB Ajmer)'), R('30.12.2026')], ['Score Card Available', '30.12.2026 (6 PM) to 13.01.2027'], ['Document Verification', 'Notify Soon']],
      fees: [['General / OBC / EWS', 'Rs. 500/- (Rs. 400 refunded on appearing in CBT)'], ['SC / ST / Ex-Servicemen / PwBD / Female / Transgender / Minorities / EBC', 'Rs. 250/- (refunded on appearing in CBT)']],
      age: '18 – 30 years as on 01.07.2026 for Technician Grade-III; relaxation for SC / ST 5 years, OBC (NCL) 3 years and others as per the CEN',
      tables: [{ head: ['Post Name', 'UR', 'EWS', 'OBC', 'SC', 'ST', 'Total'], rows: [['Technician Grade-III', '2904', '695', '1659', '1106', '638', '7002']] }],
      vacNote: 'Qualification for Technician Grade-III: Matriculation / SSLC plus ITI in the relevant trade (or course completed Act Apprenticeship), as per the post category in CEN 02/2026.',
      selTitle: 'RRB Technician Grade-III Selection Process',
      sel: [['Stage 1', 'Computer Based Test (CBT) – Completed'], ['Stage 2', 'Document Verification (DV)'], ['Stage 3', 'Medical Examination at nominated Railway hospitals'], ['Final', 'Empanelment as per merit and medical fitness']],
      stepsTitle: 'How to Check RRB Technician Grade 3 Result 2026',
      steps: ['Open the DV List PDF of your RRB from the zone-wise table just above Important Links.', 'Press Ctrl+F (or Find in page on mobile) and search your 15-digit roll number; the list is in ascending order, not merit.', 'Check the cut-off of your post category (Cat No.) and railway in the cut-off table or PDF.', 'To see your marks, open the score card link on your RRB website and log in with registration number and date of birth (till 13.01.2027).', 'If shortlisted, watch for the DV schedule and upload documents on oirms-ir.gov.in/rrbdv when the link opens.'],
      links: [['RRB Ajmer Technician Gr-III Result (DV List) PDF', 'Result PDF', DEC.Ajmer[1]], ['RRB Ajmer Technician Gr-III Cut Off PDF', 'Cut Off PDF', DEC.Ajmer[2]], ['RRB Technician Gr-I Signal Result 2026 (CEN 02/2026)', 'Gr-I Result', 'https://quicksarkari.com/rrb-technician-result-2026-cen-02-2026/'], ['RRB DV Document Upload Portal', 'OIRMS DV', 'https://oirms-ir.gov.in/rrbdv'], ['RRB Official Website (All RRBs)', 'RRB', RRB]],
      hiH: 'RRB टेक्नीशियन ग्रेड 3 रिजल्ट 2026: हिंदी में जानकारी',
      hi: 'रेलवे भर्ती बोर्ड ने CEN 02/2026 के तहत टेक्नीशियन ग्रेड-III (7,002 पद) की CBT परीक्षा (06 से 09 अक्टूबर 2026) का रिजल्ट जोन-वार जारी करना शुरू कर दिया है। 30.12.2026 को RRB अजमेर ने 208 उम्मीदवारों को दस्तावेज़ सत्यापन (DV) और मेडिकल परीक्षा के लिए शॉर्टलिस्ट किया है और श्रेणी-वार कट-ऑफ भी जारी की है। उम्मीदवार 30.12.2026 (शाम 6 बजे) से 13.01.2027 तक रजिस्ट्रेशन नंबर और जन्मतिथि से अपना स्कोर कार्ड देख सकते हैं। DV का शेड्यूल अलग से जारी होगा; DV से पहले oirms-ir.gov.in/rrbdv पर दस्तावेज़ अपलोड करने होंगे। बाकी RRB के रिजल्ट जारी होते ही इसी पेज पर जोड़े जाएंगे।',
      other: [['Documents for DV', 'Originals + two sets of self-attested A4 photocopies (educational, community, ExSM, PwBD certificates etc.)'], ['DV & Medical Duration', 'Come prepared for 3 to 4 days'], ['Certificate Language', 'English or Hindi, in the prescribed format']],
      related: [['https://quicksarkari.com/rrb-technician-result-2026-cen-02-2026/', 'RRB Technician Grade-I Signal Result 2026']],
      faqs: [['Is the RRB Technician Grade 3 result 2026 out?', 'Yes. RRB Ajmer has declared it on 30.12.2026; other RRBs are releasing their results zone-wise.'], ['How many candidates qualified in RRB Ajmer Technician Gr-III?', '208 candidates have been shortlisted for DV and Medical.'], ['Till when can I check my RRB Technician Gr-III score card?', 'From 6 PM of 30.12.2026 to 13.01.2027.'], ['What is the next stage after the Technician Gr-III result?', 'Document Verification and Medical Examination; the DV schedule will be issued separately.'], ['Where do I upload documents for RRB DV?', 'On the OIRMS RRB DV portal (oirms-ir.gov.in/rrbdv) when the link opens.']],
      source: 'RRB Ajmer notice for Technician Grade-III (CEN 02/2026) list of candidates shortlisted for DV & Medical with cut-off marks, dated 30.12.2026.', checked: '30.12.2026'
    };
  }
  function build() {
    const h = QSB.build(spec());
    const j = h.indexOf('Important Links</h3>');
    const i = h.lastIndexOf('<!-- wp:heading', j);
    return h.slice(0, i) + zoneBlock() + h.slice(i);
  }
  return { spec, build, DEC, ZONES };
})();
