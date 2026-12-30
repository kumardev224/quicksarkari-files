# QuickSarkari event tracker (hourly checks at :20, 07:20–23:20 IST — user rule 21 Dec 2026)
Standing rule from DK Malik (13 Dec 2026): keep track of dated events in posts (apply start on a future date, admit card / result / answer key "Soon", exam dates etc.), check the official source when due, and update the post.

Each run (user rule 21.12.2026 — follow the Upcoming Events page, no site scan):
1. In the quicksarkari.com tab run tracker/events.js (fetch main/tracker/events.js?x=<time>, (0,eval) it). It reads https://quicksarkari.com/upcoming-events/ (LiteSpeed-cached page, no database load) and returns TODAY's events with type (start, last, exam, admit, key, result, update, interview, correction) and the post URL.
2. Act on today's events that need a post update: apply starts (apply link live?), admit card / city slip, answer key, result, exam-related notices, "Update" items, interview/DV notices. Check the official site; if out, update the post (QS Format). Last-date items: only check for an extension notice (once a day, the 16:20 run). Items handled in an earlier run today are skipped (keep a done list in the run notes).
3. tracker/scan.js (heavy, ~10 uncached REST pages) is NOT run on a schedule any more; use it only when the user asks for a full scan of "Soon" links.
4. Report to the user: per post — link, title, what changed. Nothing updated -> send nothing.

## HARD RULE — find the existing post before writing ANY new post (user, 22.12.2026, after a duplicate CPRI post)
The site's normal REST search (`?search=`) does NOT reliably return existing posts (it missed /cpri-recruitment/ for "CPRI"). Before creating any new post, ALWAYS:
1. Title search: `/wp-json/wp/v2/posts?search=<short name>&search_columns=post_title&per_page=20` — try the short name and the full organisation name (e.g. "CPRI" and "Central Power Research Institute").
2. Slug check: `?slug=` for the base slug without year (e.g. cpri-recruitment) AND with -2026 / -2027 / stage suffixes.
3. Or `QS.find('<words>')` from tools/qs.js (title + URL index of all posts).
Only if all three find nothing may a new post be written. If an old post exists, update it (small recruitments keep one URL).
Never repeat this mistake.

## Telegram alert rules (user, 17 Dec 2026 — do not change)
- Load tools/qs.js and send ONLY via `QS.tg(QS.tgMsg(teaser, postUrl, parasLabel, parasUrl))`.
- Fixed layout: teaser line ("✅ … Check Now 👇", no dates/numbers), EMPTY line, "🔗 post link", EMPTY line, "✅ <Exam> Mock Tests 👇" (or "✅ All Exams Mock Tests 👇"), "🔗 paras link".
- One separate message per post; combined messages only when the user asks.
- Job post alerts: include the number of posts in the teaser when vacancies are about 50 or more, e.g. "✅ NMDC Junior Engineer Recruitment 2026 (208 Posts) Short Notice OUT. Check Now 👇". (User rule 17 Dec.)
- Teaser ending must match the update, not a fixed "Check Now 👇": admit card → "Download Link Here 👇"; notification out → "Download PDF 👇"; apply online started → "Apply Link Here 👇"; result → "Result Link Here 👇"; answer key → "Answer Key Link Here 👇"; news/notice → "Read Details 👇". Simple, sober wording. (User rule 17 Dec.)
- Category change → ALWAYS set the Rank Math primary category to the new main category (the Daily Updates page badge reads it). qs.js now does this automatically for any REST post save that sends "categories" (first category = primary); QS.setCats(id,[cats]) for category-only changes. (User rule 17 Dec.)
- NEVER keep "Also Read / Also Check" links in any post — remove them on every update (also the intro must be ONE paragraph). qs.js now refuses any save that still contains them. (User rule, repeated; 17 Dec.)

## Stage system (18.12.2026, narrowed 21.12.2026)
- 21.12.2026: separate stage posts ONLY for big recruitments. Small recruitments keep every stage (exam date, admit card, answer key, result) in their one post/URL. An exam date is NOT a stage (add to notification post, or the admit card post if the exam is near).
- 21.12.2026 (2): exam city intimation is part of the ADMIT CARD stage. If a new post is needed, the city slip post uses the admit card URL ({exam}-admit-card-{year}) and the admit card later goes into the same post — never separate posts for city slip and admit card. "Big" = truly high-search recruitments/exams (SSC, RRB, UPSC, IBPS, large state recruitments with lakhs of candidates). Smaller exams (e.g. NIFTEE, CISF departmental, small boards) = update the existing post. Judge carefully.
- 21.12.2026: Marks Calculator row only for online CBT answer keys; offline/OMR PDF keys get none (QS.lint {offline:true}).
- Every new stage = a FRESH new post with its own URL: {exam}-{stage}-{year}, e.g. ssc-cgl-notification-2026, ssc-cgl-admit-card-2026, ssc-cgl-answer-key-2026, ssc-cgl-result-2026, ssc-cgl-final-result-2026 (add tier/phase/advt when needed).
- Same stage changes (date extension, corrigendum, city slip, zone-wise/part results) = update the same post.
- Never re-slug an old post or put a different stage into it (no result inside a *-recruitment / *-answer-key URL).
- Link stages: add a red "<Stage> (New)" row at the TOP of the old post's Important Links (small save, keep modified date); in the new post link the earlier stages.
- Hub-and-spoke model being built on top of this (exam hubs + stage spokes).

## Hub-and-spoke (live 18.12.2026)
- Exam hubs (pages): /exams/ index; board hubs /ssc/ /rrb/ /upsc/ /upsssc/ /hssc/ /ibps/ /sbi/ /dsssb/ /psssb/ /rssb/; 25 exam hubs (/ssc-cgl/, /hssc-cet/, /up-lekhpal/, /htet-exam/, /ctet-exam/ ...). Code: Code Snippets #59 (snippets/qs-exam-hubs.php).
- Spokes = posts. Each post gets its exam tag + board tag. AFTER EVERY publish/update run `await QS.autoTag(id, title)` (no modified-date change). Strip, hub lists, breadcrumbs and cache purge are automatic.
- New recurring exam (2+ stage posts) not matched: create tag via /wp/v2/tags with meta {qs_kind:'exam', qs_board:'<group>'}, add its regex to QS.examRx; big exams also get a hub page (copy an existing hub's layout, set page meta qs_hub_term and tag meta qs_hub).
- Tag archives redirect to hubs (noindex otherwise); tags are hidden in post footers.

## Selection Process + Exam Pattern + Syllabus posts (standing rule 18.12.2026)
- Every MAJOR recruitment needs ONE combined post: "<Exam> Syllabus <year> and Exam Pattern: Selection Process ..." in category 8 (Syllabus), slug <exam>-syllabus-exam-pattern-selection-process[-year if needed].
- When a new notification of a major recruitment is published, write this post in the same session (facts ONLY from the official notification / official syllabus PDF; never from another exam or memory).
- Layout (same as /up-police-constable-syllabus-exam-pattern-selection-pro/): one intro paragraph, Overview table, Selection Process, Exam Pattern table (+ marking/negative/normalisation), Minimum Qualifying Marks, PST/PET (if any), subject-wise Syllabus, Important Links (official notification PDF on .org, recruitment post, exam hub, Paras mock tests, WhatsApp, Telegram).
- Tag it with the exam + board tags (QS.autoTag). The hub shows it in a pinned blue box and every post of that exam gets a pinned "Syllabus & Pattern" chip automatically.
- Interlink: add a "Syllabus & Exam Pattern" row in the notification post's Important Links (small save) and link the notification from the syllabus post.

## Featured image style (user choice 18.12.2026)
- Use the "rich v2" poster: tools/fi2/rich2.py render(dict(photo, pos, icon, pill, t1, t2, rib, rib2, chips=[(emoji,label,value)x3], seal=(top,big,small), band=[...])) — cream left panel, full-bleed Pexels photo on the right half (fetch via browser from images.pexels.com, upload as stg_ media to quicksarkari.com, curl into workspace), Hindi second heading line, crimson + yellow ribbons, 3 icon chips, orange starburst seal, navy band, logo + QR box. Fonts: Poppins + Mukta (~/.fonts from google/fonts repo) + Noto Color Emoji. 1280x720 WebP.
- The user rejected the cut-out "thumbnail / backdrop / breaking-news" experiments (A/B/C).
- Speed rule (user, 18.12.2026): rich images are for FUTURE posts only (no redo of old ones), and they must never delay publishing. Order: write + publish the post immediately with the quick simple image (qsb.fimg, seconds) and send the Telegram alert; then pick the Pexels photo, render the rich v2 image (render can run as a background job) and swap it in as featured image (media upload + featured_media update with QS.save small / no modified-date change).
- Photo library (19.12.2026): 516 photos in 34 categories (police, army, airforce, navy, coastguard, crpf, railway, metro, bus, airport, highway, bank, teacher, students, examhall, university, office, computer, medical, nursing, science, engineer, electric, refinery, fire, forest, farmer, village, anganwadi, women, post, court, government, sports). ALWAYS pick with `python3 tools/photos/pick.py <category>` (least-recently-used, records use in used.json, commit it) so photos are not repeated. Media uploads of featured images: give the file a name different from the post slug (attachment slug clash breaks old-slug redirects).
- Photo library (18.12.2026, original): tools/photos/<category>_<pexelsid>.jpg + index.json (police, army, airforce, navy, railway, bank, teacher, students, office, medical, engineer, court, women, farmer, post, electric, university, government, science). Pick from the library so the rich image is made in seconds and the post is published WITH the rich image (user rejected "publish with simple image, swap later"). Fetch a new Pexels photo only when no category fits, and add it to the library.
- KVS NVS final result post 22719: has a 'Final Result Status' section (between <!-- qs-status-start/end --> markers). User wants it updated after EVERY new KVS NVS result: move posts Declared/Pending, recompute totals (66 posts total). As of 18.12.2026: 43 declared, 23 pending.
- 39662 Punjab District Court Clerk (SSSC 37C/SSSC/PB/2026, 1270): mock test link 28.12.2026, admit card 06.01.2027 (sssc.gov.in / digialm portal), CBT 13-16.01.2027 — fill admit card link when out.
- Telegram: always pass QS.paras(<post keyword>) into QS.tgMsg (both label + url) — 18.12 the Punjab District Court Clerk alert went out with Free Mock Tests although parasmocktest.com/exams/punjab-haryana-high-court-clerk exists (user corrected). Check parasmocktest.com/exams when unsure.

- 39671 RRB Section Controller CBT Result (CEN 03/2026): zone-wise table, static title. Add other RRB rows (Result & Cutoff PDF, Shortlisted) as they come; Mumbai done 18.12. Score card link live 19.12.2026 5 PM; CBAT 27.01.2027.

- Telegram link rule: before sending an alert for a NEW post, check the returned link has no "-2" style suffix (slug clash with an older post). If it does, set a clean distinct slug first, then send the alert with the final URL.

- Important Links order rule (user told many times): the notice/circular PDF row always goes ABOVE the admit card / result / answer key / apply link row it relates to (Mock Test row may stay first).

- 39708 JKSSB SI Telecom / Constable Telecom & Photographer admit card post: SI admit card live 20.12 (exam 23.12), Constable Telecom 24.12 (exam 27.12), Photographer 27.12 (exam 30.12) - add direct links when live.
- 39706 KEA AO AAO (RPC 1082 + KK 304): apply till 31.12, fee 01.01.2027; exam KK 23.01.2027, RPC 24.01.2027, Kannada 25.01.2027.
- 39704 RRB NTPC Graduate Final Result (CEN 06/2025) zone-wise: only Chennai done 18.12; add other RRBs from rrb.indianrailways.gov.in getdata?cennum=06/2025&loc=<zone> (download via browser base64 chunks; .org fetch is blocked by RRB WAF).

- URL guideline (user 18.12): use judgement, not fixed rules. Usually keep the existing URL and just update content (e.g. FRTA vs final result is a small difference - no need to re-slug); change a URL only when it would be clearly wrong or misleading.

- 19.12.2026 user rule: Telegram fallback Paras label is "All Exams Mock Tests" (not "Free Mock Tests").
- qs.js latest (19.12, All Exams Mock Tests label): https://raw.githubusercontent.com/kumardev224/quicksarkari-files/1d1c884c3c84719c3e83cfe38e024600c75aa886/tools/qs.js
- 19 Dec: QS.tg now opens every quicksarkari.com link in the alert and refuses to send if it is not 200. Always take post links from the save/REST response, never type them.

## RRB JE 2026 roll number search (21.12.2026)
- (22.12.2026 13:35: 20 zones, 58,973 rolls; only Ajmer pending) Post 39937 has an inline roll-number search (wp:html block placed under the Important Links heading, just above the all-zones result table, as the user asked). Source: tools/widgets/rrb-je-2026-roll-search.html + rrb-je-2026-data.json.
- Whenever a new RRB zone result is added to 39937, also add its roll numbers to the widget: extract the 14-digit roll numbers from the zone PDF (count must match "Total Number of candidates shortlisted"), encode as [5-digit prefix, base36 deltas of the remaining 9 digits joined by "."], rebuild the widget, test every roll number, and replace the whole wp:html block in the same single save.
- "Available Soon" cells in the RRB JE zone table have NO link (user, 21.12.2026); declared zones stay at the top of the table.
- RRB PDF download when fetch() returns "Request Rejected" (21.12.2026): navigate the RRB tab to the PDF URL itself (https://rrb.indianrailways.gov.in/-/image/....pdf/examsDocuments), then in that tab run fetch(location.href,{cache:'force-cache'}) → arrayBuffer → base64 chunks. Bengaluru JE worked this way.
- RRB getdata tips (22.12.2026): query WITHOUT the category filter (`/getdata?cennum=04/2026&loc=<zone>`) — some RRBs file results under "Selection List" instead of "Exam Results" (Thiruvananthapuram). Jammu-Srinagar uses loc=jammu (loc=jammu-srinagar returns "Page not found"). Some RRBs publish one combined PDF (result + cutoff) — link it in both columns.
- RRB ALP CBAT 18981 (CEN 01/2025) now has an inline roll-number search (16-digit rolls, 2-digit zone prefix): tools/widgets/rrb-alp-2026-roll-search.html + rrb-alp-2026-data.json; 20 zones (Bengaluru pending). Add new zones the same way, keep modified (QS.setmod back to 2026-12-17 14:04:18).
- RRB NTPC Graduate final 39704 (CEN 06/2025) has an inline roll-number search (16-digit, 2-digit zone prefix): tools/widgets/rrb-ntpc-grad-2026-roll-search.html + rrb-ntpc-grad-2026-data.json (7 zones, 2,063 rolls on 22.12.2026). Add new zones the same way; keep modified (QS.setmod back to the value before the save). Mumbai DV list link on RRB returned 404 on 22.12 — recheck.
- USER RULE (21.12.2026 19:32): adding a zone (result/cutoff) to RRB JE post 39937 must NOT change its modified date — save, then QS.setmod(39937, <modified before the save>). Same for other zone-wise RRB result posts (NTPC Grad 39704, Section Controller 39671).
- NVS results API (21.12.2026): https://navodaya.gov.in/api/public/media?organization_id=100&media_type_id=7&page=1&limit=100 (items: id, start_date, title_english, download_url → /api/public/media/<id>/download?organization_id=100, fetch via .org /qs/v1/fetch). Latest handled id: 372 (TGT PHE/PE + TGT CS added to 22719, status 55 declared / 11 pending). KVS NVS 22719 = parts post → keep modified date (QS.setmod).

## QS Format rule: roll-number search for every PDF result (user, 21.12.2026 22:20)
- DEFAULT: whenever a result is released as a PDF (list of roll numbers / merit list), add an inline "Check result by roll number" search box (wp:html block, data inline, no external script) to the post, placed just above the result table / result links under Important Links. Models: tools/widgets/rrb-je-2026-roll-search.html (zone-wise, base36 deltas) and tools/widgets/rpsc-ras-2026-roll-search.html (qualified + other status lists).
- Extract every roll number from the PDF and check the count against the PDF's own total; test every roll number (Playwright) before saving.
- Very large PDF: publish/update the post first (normal one save), then build the search and add it in a later save when ready (that later save keeps the modified time via QS.setmod).
- Skip small results whose PDF is only a few pages.
- Inline data is fine up to about 30–40k roll numbers; for lists of lakhs, sharded static files would be needed (needs the user's approval to add files on the server) — ask before doing that.

## QS Format rule: newspaper notices without a printed date (user, 22.12.2026)
- If the user sends a newspaper notice / clipping that has no date of its own, the day he sends it IS the notification (publication) date. Write that exact date (e.g. 22.12.2026) in Notification Date / Apply Start Date — never vague text like "December 2026 (Newspaper Notice)".
- "Apply within N days of publication" → calculate the exact last date from that date (e.g. 21 days from 22.12.2026 = 12.01.2027) and write it everywhere (top box, Important Dates, intro, steps).

## QR on notice images: never over text (user, 22.12.2026)
- The WhatsApp QR must never cover any text of a notice. If qr_image finds no empty spot big enough (≥110 px), add a white band at the bottom of the image with the QR (right) and "Scan to join QuickSarkari / WhatsApp Channel for daily govt job updates" (left) instead — see the Haryana PWD AE notice (…_v2.webp).

## QS Format rule: write "QuickSarkari.Com" on every PDF and image (user, 22.12.2026 07:29)
- Every PDF page and every notice image we upload gets the text "QuickSarkari.Com", written like the document's own text (same dark colour, plain bold sans font, size matched to the body text), in blank space only — never over the document's text.
- Not a fixed spot: 1 on small images, more on long images (about one per 650 px of height). PDFs (user 22.12 07:33): once per page, at most 5 in the whole PDF — short PDF (≤5 usable pages) = every page once; long PDF = 5 pages spread evenly (first page included).
- NOT on any PDF page that is part of an offline / application form (application form, proforma, annexure / appendix formats, affidavit, undertaking, challan). Scribe / certificate formats in appendices count as forms.
- Done automatically by tools/qrmark.py: pdf_links(src,dst,skip=(form page indexes)) adds it to PDFs (auto-detects form pages; pass skip=... for scanned forms with no text layer), and qr_image / qr_place add it to images. Always look at the result.

- USER RULE CHANGE (22.12.2026 14:46): zone/part additions MAY update the modified date now — do NOT QS.setmod back anymore (earlier 21.12 rule withdrawn). RRB JE 39937 now has all 21 RRBs (63,174 rolls). NTPC Grad 39704: 10 zones (3,245) incl. Ajmer 345.

## Paras page in Telegram alerts (user correction 29.12.2026)
- Always call `QS.paras(<full post title> + ' ' + <post URL>)` — never a short keyword like 'rrb isolated' or 'mp police' (short keywords fell through to Current Affairs).
- Match the exam AND the job level: railway updates → an RRB page (Isolated/Ministerial → rrb-ministerial-isolated), clerk/clerkship → ssc-chsl, 10th level (peon, MTS, orderly, chowkidar) → ssc-mts, graduate-level accountant/assistant/inspector → ssc-cgl. The PCS page is ONLY for PCS / state civil services / CCE exams, never just because the board is a PSC.
- Before sending, look at the chosen page: if it does not fit the post's exam or level, pick the closest one from parasmocktest.com/exams by hand. Current Affairs only when nothing fits (e.g. school admissions).

## Page cache (user 29.12.2026)
Clear the LiteSpeed page cache after every post update. `QS.save` now does it itself (`QS.purge([post, home, daily-govt-job-updates])`, Toolbox > Purge by URL); check `.purged === 200` in its result. For new posts created by a direct REST POST (not QS.save), call `QS.purge([link, home, daily])` yourself.

## Meta title and description (user 29.12.2026: "you forgot to change the meta title and description")
Whenever a post's title changes (new stage, new update), the Rank Math meta title AND meta description must be updated in the same save. `QS.save(id, h, {title, seo:{desc, kw}})` now refuses a title change without `seo` and calls `_seo` itself. New posts: call `_seo` right after creating. After saving, check the live page `<title>` and `meta[name=description]`.

## RRB official website (user 29.12.2026, told many times)
All RRB zones: https://rrb.indianrailways.gov.in/ — results, cut-offs, notices are there. NEVER open or link old zonal sites (rrbgkp.gov.in, rrbbilaspur.gov.in, rrbajmer.gov.in ...).

- RRB ALP CBT-1 zone results (user 30.12.2026): the "Cut Off PDF" link must ALWAYS be a separate ONE-PAGE branded PDF with only the cut-off page (extract it from the result PDF; drop other channels' promo pages), never the whole result PDF. DEC entry = [count, resultPDF, cutoffs, cutoffPDF].
