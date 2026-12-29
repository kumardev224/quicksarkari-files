// MPPGCL Direct Recruitment 2026-27 Phase-I, Advt 5074 dated 29.12.2026
window.MPG = (function () {
  const R = QSB.red, B = x => `<strong>${x}</strong>`;
  const PDF = 'https://quicksarkari.org/wp-content/uploads/2026/12/MPPGCL_Recruitment_2026-27_Advt_5074_Notification_QuickSarkari.pdf';
  const BE = (b, s) => `Regular B.E. / B.Tech or AMIE in ${b}` + (s ? '' : '') + ' (65% for UR / MP OBC; 55% for MP SC / ST / EWS / PwD)';
  const DIP = b => `Regular Diploma / B.E. / B.Tech or AMIE in ${b} (65% for UR / MP OBC; 55% for MP SC / ST / EWS / PwD)`;
  const OFF = '12th Pass + 1-year Computer Diploma (or BCA / B.Sc. CS / IT, PGDCA-level qualification as listed) + CPCT (Computer Proficiency and Hindi Typing)';
  const V = [
    ['Assistant Engineer (Gen.) – Mechanical', 'P01', '20', 'Level 12 (Rs. 56,100 – 1,77,500)', BE('Mechanical Engineering')],
    ['Assistant Engineer (Gen.) – Electrical', 'P02', '35', 'Level 12 (Rs. 56,100 – 1,77,500)', BE('Electrical / Electrical & Electronics Engineering')],
    ['Assistant Engineer (Gen.) – Electronics', 'P03', '21', 'Level 12 (Rs. 56,100 – 1,77,500)', BE('Electronics / E&I / E&TC / E&C / Instrumentation / I&C Engineering')],
    ['Assistant Engineer (Gen.) – IT', 'P04', '07', 'Level 12 (Rs. 56,100 – 1,77,500)', BE('Information Technology / Computer Science Engineering')],
    ['Assistant Engineer (Civil)', 'P05', '07', 'Level 12 (Rs. 56,100 – 1,77,500)', BE('Civil Engineering')],
    ['Shift Chemist', 'P06', '04', 'Level 12 (Rs. 56,100 – 1,77,500)', 'Regular B.E. / B.Tech in Chemical Engineering or M.Sc. (Chemistry) (65% for UR / MP OBC; 55% for MP SC / ST / EWS / PwD)'],
    ['Accounts Officer', 'P07', '02', 'Level 12 (Rs. 56,100 – 1,77,500)', 'CA / CMA (ICWA) or Regular MBA (Finance) / PGDM (Finance) (60% for UR / MP OBC; 50% for MP SC / ST / EWS / PwD)'],
    ['Medical Officer', 'P08', '06', 'Level 12 (Rs. 56,100 – 1,77,500)', 'MBBS (NMC recognised) + permanent registration with MP Medical Council'],
    ['Security Officer', 'P09', '01', 'Level 12 (Rs. 56,100 – 1,77,500)', 'Graduate + 7 years as DSP / Assistant Commandant / Captain or equivalent in Police / Armed Forces / CAPF, or Ex-Serviceman of that rank'],
    ['Junior Engineer (Plant) – Mechanical', 'P10', '23', 'Level 8 (Rs. 32,800 – 1,03,600)', DIP('Mechanical Engineering')],
    ['Junior Engineer (Plant) – Electrical', 'P11', '22', 'Level 8 (Rs. 32,800 – 1,03,600)', DIP('Electrical / Electrical & Electronics Engineering')],
    ['Junior Engineer (Plant) – Electronics', 'P12', '22', 'Level 8 (Rs. 32,800 – 1,03,600)', DIP('Electronics / E&I / E&TC / E&C / Instrumentation / I&C Engineering')],
    ['Junior Engineer (Civil)', 'P13', '07', 'Level 8 (Rs. 32,800 – 1,03,600)', DIP('Civil Engineering')],
    ['Plant Assistant – Mechanical (Male)', 'P14', '74', 'Level 6 (Rs. 25,300 – 80,500)', '10th Pass + Regular ITI (NCVT / SCVT) in Machinist / Fitter / Welder / Mechanic Pump / Motor Vehicle / Diesel Mechanic (65% for UR / MP OBC; 55% for MP SC / ST / EWS / PwD)'],
    ['Plant Assistant – Electrical (Male)', 'P15', '50', 'Level 6 (Rs. 25,300 – 80,500)', '10th Pass + Regular ITI (NCVT / SCVT) in Electrician / Wireman / Electronics / Instrumentation (65% for UR / MP OBC; 55% for MP SC / ST / EWS / PwD)'],
    ['Junior Stenographer', 'P16', '03', 'Level 6 (Rs. 25,300 – 80,500)', OFF + ' + Hindi or English Shorthand at 80 wpm'],
    ['Office Assistant Grade-III', 'P17', '05', 'Level 4 (Rs. 19,500 – 62,000)', OFF],
    ['Store Assistant', 'P18', '07', 'Level 4 (Rs. 19,500 – 62,000)', OFF],
    ['Security Sub Inspector', 'P19', '02', 'Level 5 (Rs. 22,100 – 70,000)', 'Graduate + 3 years as Sainik / Lance Naik / Naik / Havildar or above in Police / Armed Forces / CAPF / Home Guard, or Ex-Serviceman'],
    ['Fireman (Male)', 'P20', '04', 'Level 4 (Rs. 19,500 – 62,000)', '10th Pass + Fireman course of at least 6 months'],
    ['ECG Technician', 'P21', '01', 'Level 6 (Rs. 25,300 – 80,500)', '12th (Biology) + Diploma / Degree in ECG Technician + MP Paramedical Council registration'],
    ['Lab Technician', 'P22', '02', 'Level 6 (Rs. 25,300 – 80,500)', '12th (Biology) + Diploma / Degree in Lab Technician + MP Paramedical Council registration'],
    ['Pharmacist', 'P23', '02', 'Level 4 (Rs. 19,500 – 62,000)', '12th (Science) + Diploma / Degree in Pharmacy + MP Pharmacy Council registration'],
    ['Radiographer', 'P24', '02', 'Level 6 (Rs. 25,300 – 80,500)', '12th (Biology) + Diploma / Degree / Certificate in Radiography + MP Paramedical Council registration'],
    ['Staff Nurse', 'P25', '02', 'Level 5 (Rs. 22,100 – 70,000)', '12th (PCB) + B.Sc. Nursing or GNM + MP Nurses Registration Council registration'],
    ['Dresser', 'P26', '02', 'Level 3 (Rs. 18,000 – 56,900)', '12th Pass + 3-month Dresser training certificate'],
    ['Security Sainik', 'P27', '41', 'Level 3 (Rs. 18,000 – 56,900)', '12th Pass + 2 years as Sainik / Lance Naik / Naik / Havildar / Agniveer in Police / Armed Forces / CAPF / Home Guard, or Ex-Serviceman'],
    ['Ward Aaya (Female, PwD)', 'P28', '01', 'Level 1 (Rs. 15,500 – 49,000)', '8th Pass']
  ];
  function spec() {
    return {
      lu: `MP Power Generating Company Limited (MPPGCL) has released the ${R('Direct Recruitment 2026-27 (Phase-I) notification')} (Advt. No. 5074 dated 29.12.2026) for ${R('375 posts')} of Assistant Engineer, Junior Engineer, Plant Assistant, Office Assistant, Security Sainik, Medical Officer and other cadres. Online applications will be accepted on MP Online from ${R('11.01.2027 to 31.01.2027')}.`,
      luDate: '29.12.2026', k: 'MPPGCL Recruitment 2026', short: 'MPPGCL Recruitment 2026',
      intro: `Madhya Pradesh Power Generating Company Limited (MPPGCL), Jabalpur, has issued its Direct Recruitment Advertisement 2026-27 (Phase-I), No. 5074 dated 29.12.2026, for 375 posts in 28 cadres, including carried-forward and backlog vacancies. The posts include Assistant Engineer (Generation) in Mechanical, Electrical, Electronics and IT, Assistant Engineer (Civil), Shift Chemist, Accounts Officer, Medical Officer, Junior Engineer (Plant), Plant Assistant (124 posts, male only), Junior Stenographer, Office Assistant Grade-III, Store Assistant, Security Sub Inspector, Fireman, paramedical posts, Security Sainik (41 posts) and Ward Aaya. Online registration on chayan.mponline.gov.in will run from 11.01.2027 (10:30 AM) to 31.01.2027 (11:55 PM). Selection is through a 100-mark Computer Based Test followed by document verification; security posts also have a physical standards and 800 m run test. Pay ranges from Level 1 (Rs. 15,500) to Level 12 (Rs. 56,100 – 1,77,500).`,
      ov: [['Total Posts', '375'], ['Apply Online', R('11.01.2027 – 31.01.2027')], ['Pay', 'Rs. 15,500 – 1,77,500']],
      banner: ['Madhya Pradesh Power Generating Company Limited (MPPGCL)', 'MPPGCL Recruitment 2026-27 (Phase-I)', 'Advt. No. 5074 dated 29.12.2026 – 375 Posts', 'Apply Online: 11.01.2027 to 31.01.2027'],
      overview: [['Recruitment Organization', 'Madhya Pradesh Power Generating Company Limited (MPPGCL), Jabalpur'], ['Advt. No.', '5074 dated 29.12.2026 (Recruitment 2026-27, Phase-I)'], ['Post Name', 'AE, JE, Plant Assistant, Office Assistant, Stenographer, Security, Medical and other posts (28 cadres)'], ['Total Posts', B('375')], ['Pay Scale', 'Level 1 to Level 12 (Rs. 15,500 – 1,77,500)'], ['Selection', 'CBT (100 marks), Document Verification'], ['Apply Mode', 'Online (MP Online)'], ['Job Location', 'Madhya Pradesh'], ['Official Website', 'mppgcl.mp.gov.in']],
      dates: [['Notification Date', '29.12.2026'], ['Apply Start Date', '11.01.2027 (10:30 AM)'], ['Last Date to Apply and Pay Fee', '31.01.2027 (11:55 PM)'], ['CBT Exam Date', 'To be notified'], ['Admit Card', 'Before the exam on chayan.mponline.gov.in']],
      fees: [['Unreserved (UR)', 'Rs. 1200/-'], ['MP Domicile SC / ST / OBC (NCL) / EWS / PwD', 'Rs. 600/-'], ['Mode of Payment', 'Online (Net Banking / Card / UPI)']],
      feeNote: 'The fee includes GST and is non-refundable.',
      age: '21 to 40 years for P01–P08; 18 to 40 years for P10–P18, P20–P26 and P28; 21 to 33 years for Security Officer (P09); 18 to 33 years for Security Sub Inspector (P19) and Security Sainik (P27); age as on 01.01.2026 as given in the notification. Relaxation for MP domicile reserved categories and others as per MP Government rules',
      tables: [{ head: ['Post Name', 'Vacancy', 'Pay Level', 'Qualification'], rows: V.map(v => [v[0], v[2], v[3], v[4]]).concat([[B('Total'), B('375'), '', '']]) }],
      vacNote: 'Plant Assistant (P14, P15) and Fireman (P20) are for male candidates only; Ward Aaya (P28) is for female candidates and is reserved for PwD. EWS candidates get a 10% relaxation in the minimum marks of the qualifying exam. Employees of the MP successor power companies need 60% marks where 65% is asked.',
      patTitle: 'MPPGCL Recruitment 2026 Exam Pattern',
      pattern: [{ head: ['Exam', 'Questions', 'Marks', 'Type'], rows: [['Computer Based Test (CBT)', '100', '100', 'Objective (MCQ), 1 mark each']] }],
      patNote: 'Merit is prepared on CBT marks; candidates are called for document verification in proportion to the vacancies. No CBT is held for Ward Aaya (P28); PwD reserved posts are filled by walk-in on qualification merit.',
      selTitle: 'MPPGCL Recruitment 2026 Selection Process',
      sel: [['Stage 1', 'Computer Based Test (100 marks)'], ['Stage 2', 'Physical standards and 800 m run (Security Officer, Sub Inspector, Sainik only)'], ['Stage 3', 'Document verification'], ['Stage 4', 'Appointment as trainee (training of 3 months to 1 year)']],
      stepsTitle: 'How to Apply for MPPGCL Recruitment 2026',
      steps: ['Read the detailed advertisement / rulebook from the Important Links below.', 'Visit chayan.mponline.gov.in from 11.01.2027 (10:30 AM).', 'Register, choose the post code and fill in the online form.', 'Upload photo, signature and documents, and pay the fee online.', 'Submit by 31.01.2027 (11:55 PM) and print the form.'],
      links: [['MPPGCL Recruitment 2026 Notification (Advt. 5074)', 'Notification', PDF], ['Apply Online (from 11.01.2027)', 'Available Soon', 'https://whatsapp.com/channel/0029VaxxbrREquiPoXTWM229#qs-join'], ['Official Website (Careers)', 'MPPGCL', 'https://mppgcl.mp.gov.in/careers.html']],
      hiH: 'MPPGCL भर्ती 2026: हिंदी में जानकारी',
      hi: 'मध्य प्रदेश पॉवर जनरेटिंग कंपनी लिमिटेड (MPPGCL), जबलपुर ने सीधी भर्ती 2026-27 (फेज-I) का विज्ञापन क्रमांक 5074 दिनांक 29.12.2026 जारी किया है। इसमें सहायक अभियंता, कनिष्ठ अभियंता, संयंत्र सहायक, कार्यालय सहायक, कनिष्ठ शीघ्रलेखक, सुरक्षा सैनिक, चिकित्सा अधिकारी सहित 28 संवर्गों के कुल 375 पद हैं। ऑनलाइन आवेदन एमपी ऑनलाइन (chayan.mponline.gov.in) पर 11.01.2027 से 31.01.2027 तक होंगे। आवेदन शुल्क अनारक्षित के लिए 1200 रुपये और म.प्र. के आरक्षित वर्ग व दिव्यांग के लिए 600 रुपये है। चयन 100 अंकों की कंप्यूटर आधारित परीक्षा और दस्तावेज सत्यापन से होगा।',
      other: [['Exam Admit Card', 'chayan.mponline.gov.in'], ['Helpline (MP Online)', '+91-755-6720200'], ['Training', '3 months to 1 year as per post, with stipend']],
      related: [['https://quicksarkari.com/mppgcl-recruitment-2025-ae-je-group-c-d-346-posts/', 'MPPGCL Recruitment 2025 (Previous: 346 Posts)']],
      faqs: [['How many posts are there in MPPGCL Recruitment 2026?', '375 posts in 28 cadres.'], ['When can I apply?', 'From 11.01.2027 to 31.01.2027 on chayan.mponline.gov.in.'], ['What is the application fee?', 'Rs. 1200 for UR and Rs. 600 for MP SC / ST / OBC / EWS / PwD.'], ['What is the selection process?', 'A 100-mark CBT and document verification (physical test for security posts).'], ['Can women apply for Plant Assistant?', 'No, Plant Assistant and Fireman posts are for male candidates only.']],
      source: 'MPPGCL Detailed Advertisement / Rulebook 2026-27 Phase-I, No. 5074 dated 29.12.2026.', checked: '29.12.2026'
    };
  }
  return { spec };
})();
