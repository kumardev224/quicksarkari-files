# Backup: the old browser method (needs the owner's PC with the Claude app open)

Use only when the cloud method cannot do a job (see RUN.md §7), or for Search Console work.
- Built-in browser tools (`mcp__remote-devices__Claude_Browser__*`). Never use or close the tab named "seed" (QuickSarkari). If the pane is closed: navigate (it becomes seed) to https://quicksarkari.com/wp-admin/ first, then open your own tab with tabs_create.
- In your sabhiyojana tab: nonce from `/wp-admin/admin-ajax.php?action=rest-nonce`; GET `/wp-json/wp/v2/pages/1015?context=edit&_fields=content` with X-WP-Nonce, base64-decode as UTF-8, `(0,eval)(it); await SY.init(); await SYfonts();` (same code as tools/sy-toolkit.js).
- IMPORTANT: the tracker and photo library now live in this repo (data/tracker.json, data/photolib.json). Pages 1016 and 1658 on the site are old copies from 2 Jan 2027: do not use them. If a browser run changes something, record it in data/tracker.json here.
- Search Console indexing: tab viewport 1280x900 (resize_window), open https://search.google.com/search-console?resource_id=https%3A%2F%2Fsabhiyojana.com%2F, screenshot, click "Inspect any URL", type the URL, Enter, wait ~15 s, find "Request indexingRequest again", click, wait 30-40 s for "Indexing requested" (click REQUEST INDEXING again if nothing happened). About 10 a day. Then reset viewport (preset desktop).
- Work through `tracker['pcPending']` first when the PC is on, and remove the items done.
