// OICL AO 2026 detailed notification (29.12.2026)
window.OICL = (function () {
  const R = QSB.red, P = 'https://quicksarkari.org/wp-content/uploads/2026/12/';
  const vac = [
    ['Generalist', 200, 30, 16, 56, 20, 78],
    ['Insurance Specialist', 100, 15, 7, 28, 10, 40],
    ['Legal Specialist', 55, 9, 4, 15, 6, 21],
    ['Medical Specialist', 30, 5, 2, 8, 3, 12],
    ['Data Analyst', 30, 5, 2, 9, 3, 11],
    ['Accounts Specialist', 10, 2, 1, 3, 1, 3],
    ['IT Specialist', 22, 4, 1, 6, 2, 9],
    ['Actuarial Specialist', 15, 2, 1, 4, 2, 6],
    ['Agriculture Specialist', 10, 1, 1, 3, 1, 4],
    ['Risk Management & Fraud Investigation Specialist', 15, 2, 1, 4, 1, 7],
    ['Forensic Science Specialist', 7, 1, 0, 2, 0, 4],
    ['Automobile Engineer', 85, 13, 6, 23, 9, 34],
    ['Marine & Aviation Engineer', 7, 0, 0, 1, 0, 6],
    ['Risk Assessment Engineer', 10, 1, 1, 3, 1, 4]];
  const q = {
    'Generalist': 'Graduate / Post Graduate in any discipline',
    'Insurance Specialist': 'Bachelor Degree in any discipline + AIII / FIII / ACII (UK, Non-Life) or MBA / PGDM in Insurance, with minimum 2 years experience in a General Insurance Company (IRDAI regulated)',
    'Legal Specialist': 'Graduate / Post Graduate in Law',
    'Medical Specialist': 'MBBS / MD / MS / BDS / MDS / BAMS with valid registration from the Medical / Dental Council or NCISM (no NPA allowed)',
    'Data Analyst': 'B.Tech / M.Tech or B.Sc / M.Sc in Data Analytics / Data Science, or B.Sc / M.Sc in Statistics',
    'Accounts Specialist': 'CA (ICAI) / CMA + Graduation / Post Graduation in any discipline',
    'IT Specialist': 'BE / B.Tech / ME / M.Tech in IT / Computer Science or MCA',
    'Actuarial Specialist': 'Graduation / Post Graduation in any discipline + passed / credit in at least 4 actuarial papers (excluding CB3) of IAI or IFoA, UK',
    'Agriculture Specialist': 'B.Sc Agriculture / B.Tech Agricultural Engineering',
    'Risk Management & Fraud Investigation Specialist': 'MBA Finance / Risk Management, or Graduate with 1-year PG Diploma in Insurance & Risk Management, or Graduate with Fraud Risk Investigation certification (ICAI / ACAMS / ISACA / ACFCS / NFSU)',
    'Forensic Science Specialist': 'B.Sc / BE in Chemical Engineering (PG Diploma in Forensic Audit is an added advantage)',
    'Automobile Engineer': 'BE / B.Tech / ME / M.Tech in Automobile / Mechatronics Engineering',
    'Marine & Aviation Engineer': 'BE / B.Tech / ME / M.Tech in Marine / Mechanical / Aeronautical Engineering',
    'Risk Assessment Engineer': 'BE / B.Tech / ME / M.Tech in Electrical / Mechanical / Chemical / Civil / Artificial Intelligence'
  };
  const B = x => `<strong>${x}</strong>`;
  const notif = P + 'OICL_AO_Recruitment_2026_Detailed_Notification_596_Posts_QuickSarkari.pdf';
  const ann = P + 'OICL_AO_Recruitment_2026_Annexure_Certificate_Formats_QuickSarkari.pdf';
  function spec(patUrl) {
    return {
      lu: `OICL has released the ${R('detailed notification')} for 596 Administrative Officer (Scale-I) posts – 200 Generalist and 396 Specialist in 13 disciplines. The ${R('online application is now live')} on the IBPS portal and the last date is ${R('12.01.2027')}. Prelims exam is tentatively on 25.01.2027.`,
      luDate: '29.12.2026', k: 'OICL AO Recruitment 2026', short: 'OICL AO 2026',
      intro: `The Oriental Insurance Company Limited (OICL), a Government of India undertaking, has released the detailed OICL AO Notification 2026 (Ref. OICL/RECRT/DR-AO 2026 dated 29.12.2026) for the recruitment of 596 Administrative Officers (Scale-I) from the open market – 200 Generalist and 396 Specialist posts in 13 disciplines such as Insurance, Legal, Medical, Data Analyst, IT, Actuarial and Automobile Engineer. Graduates with 60% marks (55% for SC / ST) aged 21 to 30 years can apply online from 29.12.2026 to 12.01.2027. Selection is through an online Preliminary exam (tentatively 25.01.2027), an online Mains exam (tentatively 07.03.2027) and an interview. The starting basic pay is Rs. 82,485 with total emoluments of about Rs. 1,17,000 per month in metro cities. Full details of vacancy, eligibility, fee, exam pattern and how to apply are given below.`,
      ov: [['Total Posts', '596'], ['Apply Online', '29.12.2026 to 12.01.2027'], ['Prelims Exam', '25.01.2027 (Tentative)']],
      banner: ['The Oriental Insurance Company Limited (OICL)', 'Ref. No. OICL/RECRT/DR-AO 2026', 'Administrative Officer (Scale-I) – Generalist & Specialist', 'Online Apply: 29.12.2026 to 12.01.2027'],
      overview: [['Organisation', 'The Oriental Insurance Company Limited (OICL), New Delhi'], ['Advertisement No.', 'OICL/RECRT/DR-AO 2026 dated 29.12.2026'], ['Post Name', 'Administrative Officer (Scale-I) – Generalist & Specialist'], ['Total Posts', B('596') + ' (Generalist 200, Specialist 396)'], ['Pay Scale', 'Rs. 82,485 – 1,56,745 (about Rs. 1,17,000 per month in metro cities)'], ['Age Limit', '21 to 30 years (as on 30.11.2026)'], ['Selection Process', 'Prelims, Mains (Objective + Descriptive) and Interview'], ['Mode of Apply', 'Online (IBPS portal)'], ['Job Location', 'All India'], ['Official Website', 'orientalinsurance.org.in']],
      dates: [['Notification Date', '29.12.2026 (Detailed Notification)'], ['Short Notice', '23.12.2026'], ['Apply Start Date', R('29.12.2026')], ['Last Date to Apply Online', R('12.01.2027')], ['Fee Payment', '29.12.2026 to 12.01.2027'], ['Last Date to Print Application', '27.01.2027'], ['Prelims (Tier-I) Exam', R('25.01.2027 (Tentative)')], ['Mains (Tier-II) Exam', '07.03.2027 (Tentative)'], ['Admit Card', 'Notify Later'], ['Interview', 'Notify Later']],
      fees: [['General / OBC / EWS', 'Rs. 1000/- (incl. GST)'], ['SC / ST / PwBD', 'Rs. 250/- (intimation charges only)'], ['Payment Mode', 'Online (Debit Card, Credit Card, Net Banking, UPI)']],
      feeNote: 'Fee is payable online from 29.12.2026 to 12.01.2027. Fee / intimation charges once paid are not refunded. Bank transaction charges are borne by the candidate. Apply for only ONE discipline – in case of multiple applications only the latest completed one is kept and fees of the others are forfeited.',
      age: `Minimum 21 years and maximum 30 years as on 30.11.2026, i.e. born not earlier than 01.12.1996 and not later than 30.11.2005 (both dates inclusive). Upper age relaxation: SC / ST 5 years, OBC (Non-Creamy Layer) 3 years, PwBD 10 years, Ex-Servicemen / ECOs / SSCOs with 5 years service 5 years, Defence personnel disabled in operations 3 years, and confirmed employees of PSU General Insurance Companies (including GIC and AIC) 8 years. Cumulative relaxation is allowed up to a maximum age of 45 years (Use <a href="https://quicksarkari.com/age-calculator/">Age Calculator</a>)`,
      tables: [
        { head: ['Post Name', 'Vacancy', 'Qualification'], rows: vac.map(v => [`AO – ${v[0]}`, String(v[1]), q[v[0]]]).concat([[B('Total'), B('596'), '']]) },
        { head: ['Stream', 'UR', 'OBC', 'SC', 'ST', 'EWS', 'Total'], rows: vac.map(v => [v[0], v[6], v[4], v[2], v[3], v[5], B(v[1])].map(String)).concat([[B('Total'), B('239'), B('165'), B('90'), B('43'), B('59'), B('596')]]) }],
      vacNote: 'All qualifications need minimum 60% marks (55% for SC / ST) in the degree, and the result must be declared on or before 30.11.2026. PwBD vacancies (out of the total): a-5, b-9, c-7, d & e-7, including backlog (PwBD b-3, c-1, d & e-1 and SC-1). There is no reservation for Ex-Servicemen in the Officers cadre. Vacancies are provisional.',
      patTitle: 'OICL AO 2026 Exam Pattern',
      pattern: [
        { head: ['Prelims Section (Generalist & Specialist)', 'Questions', 'Marks', 'Time'], rows: [['English Language', '30', '30', '20 Minutes'], ['Reasoning Ability', '35', '35', '20 Minutes'], ['Quantitative Aptitude', '35', '35', '20 Minutes'], [B('Total'), B('100'), B('100'), B('60 Minutes')]] },
        { head: ['Mains Section (Generalist)', 'Questions', 'Marks', 'Time'], rows: [['Test of Reasoning', '50', '50', '40 Minutes'], ['Test of English Language', '50', '50', '40 Minutes'], ['Test of General Awareness', '50', '50', '30 Minutes'], ['Test of Quantitative Aptitude', '50', '50', '40 Minutes'], [B('Objective Total'), B('200'), B('200'), B('150 Minutes')], ['Descriptive English (Essay 10, Precis 10, Comprehension 10)', '3', '30', '30 Minutes']] },
        { head: ['Mains Section (Specialist)', 'Questions', 'Marks', 'Time'], rows: [['Test of Reasoning', '40', '40', '30 Minutes'], ['Test of English Language', '40', '40', '30 Minutes'], ['Test of General Awareness', '40', '40', '25 Minutes'], ['Test of Quantitative Aptitude', '40', '40', '30 Minutes'], ['Technical / Professional Knowledge (relevant discipline)', '40', '40', '35 Minutes'], [B('Objective Total'), B('200'), B('200'), B('150 Minutes')], ['Descriptive English (Essay 10, Precis 10, Comprehension 10)', '3', '30', '30 Minutes']] }],
      patNote: 'All exams are online. Each section is separately timed and has its own qualifying marks. There is a penalty of 1/4 marks for every wrong answer in the objective tests. All objective tests except English are bilingual (English / Hindi). About 20 times the vacancies are shortlisted category-wise for the Mains. The descriptive test (typed on the computer, right after the objective test) is qualifying only and is evaluated only for candidates who clear the objective test. Note: one line of the notice says 50 marks for the Specialist descriptive test, but its pattern table shows 30 marks.',
      selTitle: 'OICL AO 2026 Selection Process',
      sel: [['Prelims (Tier-I)', 'Online objective test of 100 marks (qualifying); about 20 times the vacancies are shortlisted for Mains'], ['Mains (Tier-II)', 'Online objective test of 200 marks + descriptive English test of 30 marks (qualifying)'], ['Interview', 'Candidates shortlisted on Mains objective marks; minimum qualifying marks in the interview'], ['Final Merit', 'Mains objective and interview in the ratio 80:20 (200 + 50 = 250 marks); waiting list up to 50% of vacancies']],
      stepsTitle: 'How to Apply for OICL AO Recruitment 2026',
      steps: ['Open the OICL AO 2026 apply link on the IBPS portal (given below) or the OICL careers page.', 'Click "Click here for New Registration" and enter your name, mobile number and email ID to get the provisional registration number and password.', 'Choose ONE discipline (Generalist or a Specialist stream) and fill in your personal, category and qualification details.', 'Upload your photograph, signature, left thumb impression and hand-written declaration as per the given specifications.', 'Pay the application fee online by 12.01.2027 and submit the form.', 'Take a printout of the submitted application (last date to print: 27.01.2027).'],
      links: [['OICL AO 2026 Detailed Notification (29.12.2026)', 'Notification PDF', notif], ['Apply Online (Last Date 12.01.2027)', 'Apply Online', 'https://ibpsreg.ibps.in/oiclaoapr26/'], ['Annexure – Certificate Formats (SC / ST, OBC, EWS, PwBD, Scribe)', 'Formats PDF', ann], ['OICL AO Exam Pattern & Selection Process', 'Read Details', patUrl], ['Short Notice (23.12.2026)', 'Short Notice', 'https://quicksarkari.com/wp-content/uploads/2026/12/OICL-AO-Recruitment-2026-Notice-Employment-News-QuickSarkari-scaled.webp'], ['Official Website', 'OICL Careers', 'https://orientalinsurance.org.in/careers']],
      hiH: 'OICL AO भर्ती 2026: हिंदी में जानकारी',
      hi: 'ओरिएंटल इंश्योरेंस कंपनी लिमिटेड (OICL) ने प्रशासनिक अधिकारी (AO Scale-I) के 596 पदों (जनरलिस्ट 200, स्पेशलिस्ट 396) का विस्तृत नोटिफिकेशन 29.12.2026 को जारी कर दिया है। 60% अंकों (SC / ST के लिए 55%) के साथ स्नातक और संबंधित विषय की डिग्री वाले 21 से 30 वर्ष के उम्मीदवार 29 दिसंबर 2026 से 12 जनवरी 2027 तक IBPS पोर्टल पर ऑनलाइन आवेदन कर सकते हैं। आवेदन शुल्क सामान्य / OBC / EWS के लिए ₹1000 और SC / ST / PwBD के लिए ₹250 है। चयन प्रारंभिक परीक्षा (25.01.2027, संभावित), मुख्य परीक्षा (07.03.2027, संभावित) और इंटरव्यू से होगा। शुरुआती मूल वेतन ₹82,485 है और मेट्रो शहरों में कुल वेतन लगभग ₹1,17,000 प्रति माह है।',
      other: [['Basic Pay', 'Rs. 82,485 in the scale Rs. 82485-4050(14)-139185-4390(4)-156745'], ['Gross Salary', 'About Rs. 1,17,000 per month in metropolitan centres'], ['Other Benefits', 'NPS (PFRDA), Gratuity, LTS, Medical Benefits, Group Personal Accident Insurance as per rules'], ['Probation', '1 year (extendable up to 1 more year); officers (except Insurance Specialist) must pass the non-life Licentiate exam of the Insurance Institute of India'], ['Service Bond', 'Serve at least 4 years including probation, or pay liquidated damages equal to one year\'s gross salary; bond with two sureties'], ['Posting', 'Anywhere in India; minimum 3 years at the first place of posting; Specialists to stay in their specialisation for at least 5 years'], ['Exam Documents', 'Call letter, original photo ID with a photocopy, and e-Aadhaar card']],
      related: [[patUrl, 'OICL AO Exam Pattern & Selection Process 2026'], ['https://quicksarkari.com/oicl-ao/', 'OICL AO 2025 Result'], ['https://quicksarkari.com/oicl-ao-mains-result-2026/', 'OICL AO Mains Result']],
      faqs: [['How many posts are there in OICL AO Recruitment 2026?', '596 Administrative Officer (Scale-I) posts – 200 Generalist and 396 Specialist in 13 disciplines.'], ['What is the last date to apply for OICL AO 2026?', 'The online application runs from 29.12.2026 to 12.01.2027.'], ['What is the age limit for OICL AO 2026?', '21 to 30 years as on 30.11.2026, with relaxation for reserved categories as per rules.'], ['What is the OICL AO Prelims exam date 2026?', 'The Prelims is tentatively on 25.01.2027 and the Mains on 07.03.2027.'], ['What is the salary of OICL AO?', 'Basic pay of Rs. 82,485, with total emoluments of about Rs. 1,17,000 per month in metro cities.'], ['Can I apply for more than one discipline?', 'No. Apply for only one discipline; if there are multiple applications, only the latest completed one is kept.']],
      source: 'OICL Advertisement Ref. OICL/RECRT/DR-AO 2026 dated 29.12.2026 and the IBPS application portal.', checked: '29.12.2026'
    };
  }
  return { spec, notif, ann, vac, q };
})();
