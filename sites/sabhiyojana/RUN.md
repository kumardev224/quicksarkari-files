# sabhiyojana.com: hourly run (cloud method, no PC needed)

Read this file fully at the start of every run. Work only inside `sites/sabhiyojana/` of this repo. Python toolkit: `sy.py` (read its top docstring). Nothing here needs the owner's PC or browser.

## 0. Start
- `cd sites/sabhiyojana && git pull -q --rebase origin main`
- Time: IST. Runs only 08:07 to 19:07 (12 a day). Load the tracker: `from sy import *; T=tracker()`. Follow `T['rules']`.
- Check the site applied the last pack: the newest post in `pkg/latest.json` should be live (`post_exists(slug)` for published ones). If the last 2 packs are still not live after 15 minutes, do not pile up more packs: report it to the owner in one line and stop.

## 1. Priority each run
1. Due events and news: `T['events']` with a date up to today (and "watch" items, at most once a day each, at the 08:07 and 13:07 runs), plus a quick scan of fresh yojana news (PIB/central ministries, Hindi-belt state governments, major Hindi papers) at the 08:07, 12:07 and 16:07 runs; put finds in `T['news']`. A real development on an existing post: update that post (`live(slug)`, then `edit_post` for small exact edits or `update_post(content=...)` for a rebuild in the same format); keep its URL and publish date; a new poster only if its stage changed. A worthwhile new item with no post: a new post.
2. CM Kamal Yojana (UP): posts at the 09:07, 13:07 and 18:07 runs only for a real new development or a remaining topic in `T['kamal']['topics']`; slug starts `cm-kamal-yojana-`, categories other-state-yojana + mahila-yojana, link the pillar `cm-kamal-yojana` and 2-3 siblings, add it to the list in post `cm-kamal-yojana` (770).
3. New posts: until 10 Jan 2027 about 1 per run (AdSense recovery mode), from 10 Jan at least 3 per run unless the owner says otherwise. Best open item of `T['backlog']` with official sources, central or Hindi-belt states only (UP, Bihar, Rajasthan, MP, Haryana, Delhi, Jharkhand, Chhattisgarh, Uttarakhand, HP). Keep 40+ open backlog items.
4. Rest of the run (until 10 Jan): improve the weakest old posts (under 500 words, thin sections, aggregator-only facts) into full guides from official sources: real eligibility example, step-by-step apply, rejection reasons, status check, current dates and amounts. Keep publish dates, URLs and old featured images. 3 to 5 per run, record in `T['improved']`. Improved posts get no Telegram message unless their facts changed.
5. Search Console analysis (13:07 run) needs the owner's browser: if the PC is reachable (built-in browser tools present) do it there; otherwise add `pending('gsc analysis <date>')` and move on.

## 2. Facts (never relaxed)
- Every date, amount and rule from an official source (government site, gazette, order, PIB). Open pages with WebFetch (or curl when allowed). Mark news-only facts in the text ("समाचार रिपोर्टों के अनुसार").
- If the official site does not open from the cloud: do NOT publish from unofficial news instead. Add `pending('official check: <site> for <slug>')` and leave that post for a run when the PC is on, or use another official source (PIB, gazette, district site).
- CLOSE-OUT RULE: before marking a scheme closed because its last date passed, search specifically for an extension announced on or just before the last date; if unsure, change nothing and recheck next run.
- Before EVERY new post: `dup(slug, 'hindi and english words')` and check `T['backlog']`/released packs. Update the existing post instead of writing a duplicate.

## 3. Writing format (same as before)
- `new_post(slug, cats, O, status='publish', tg=..., last_date=...)` builds the exact same block markup as the old toolkit (intro with benefit first, poster, Overview table, sections, Important Links table, FAQ, इन्हें भी देखें). `check()` runs automatically: year-free slug, SEO title up to 57 chars, description about 150, at least 500 words, no separator lines, no [[links]] inside list items.
- Slugs never contain a year; the year goes only in title/SEO title/text (first week of January: update titles to the new year after checking facts).
- Categories: central-govt-yojana haryana-yojana kisan-yojana mahila-yojana online-services other-state-yojana pension-yojana rajasthan-yojana student-yojana.
- Simple Hindi, no separator lines, internal links `[[slug|text]]`, category links `/category/<slug>/`. Trust box, author box and WhatsApp box are added by the site itself.
- Open application last date: pass `last_date='YYYY-MM-DD|योजना का नाम'`; the site merges these into sy_last_dates() (snippet 7, since 2 Jan 2027) for the sidebar and /yojana-last-date-list/; `last_date=''` removes it when the window closes. Old rows that are written directly in snippet 7 can only be changed with the PC (BACKUP.md); if one of those needs changing and the PC is off, set `last_date` on the post instead and add `pending('remove old snippet-7 row <slug>')`.

## 4. Poster (Style A, new posts only)
- `lib('cat')` gives unused Pexels ids; `show(ids)` makes a contact sheet: LOOK at it with Read. Or find a new photo: WebSearch `pexels photo india <scene>`, take the number from a pexels.com/photo/... link.
- Photo must match the post's scene/beneficiary (widow schemes: no bindi/sindoor, not too old), Indian people, no logos/brands/politicians, subject in the right part with the face not cut.
- `poster(O['P'], slug)` makes `media/<slug>-poster.webp`; it refuses a Pexels id already used on another post or a look-alike photo. LOOK at the result with Read before `new_post`. Never change old posts' featured images.
- When a category has under 5 unused photos, add vetted ones to `data/photolib.json` (`lib` lists).

## 5. Telegram (sent by the site itself once the post is live, once per post)
`tg=` text, plain, every line in *asterisks* except the link line, no HTML:
```
*✅ <short headline with the main fact>*        (updates: *🔔 अपडेट: ...*)

*📅/💰/📝 one or two key lines true to today's status*

*👇 पूरी जानकारी यहां पढ़ें*
🔗 {{url}}
```
`{{url}}` is filled in by the site. No hashtags, no other links. New posts always get one; updates only when facts changed.
- Check `status()` first. If `status()['telegram']` is True: always pass `tg=` in the pack (the site sends it once, after the post is live).
- If it is False (the owner has not created telegram.txt yet): if the PC is reachable (built-in browser tools work), send the message the old way after the post is live (BACKUP.md: quicksarkari.com tab, POST /wp-json/qs/v1/tg-notify {text, plain:1}, with the real URL) and do NOT pass `tg=`; if the PC is not reachable, pass `tg=` anyway (it waits on the site and goes out when telegram.txt is added). Never both, or the alert is doubled.

## 6. Publish
- New posts go out as `status='publish'` directly (the owner approved the method on 2 Jan 2027 after the test draft); drafts only when the owner must see something first.
- `python3 release.py` once per run (packs everything in `out/`, pushes). The site applies it within 5 minutes, purges the cache and sends the Telegram messages.
- Save the tracker first (`save_tracker(T)`; add one `T['log']` line: date time, slugs, new/improved/update; keep the last 40). release.py commits the tracker and photo library too.
- Search Console "Request indexing" needs the owner's browser: if the PC is reachable do it (old method, see BACKUP.md), else `pending('gsc index <url>')`. Rank Math Instant Indexing and the sitemap still run on the site by themselves.
- Report: a very short message (new post links, improved posts, anything needing the owner's decision, pending items when the PC is back). No working steps.

## 7. Backup method
When the cloud method cannot work (GitHub down, pack not applied, a change the plugin does not allow), and the owner's PC is on, the old browser method still works: see BACKUP.md.
