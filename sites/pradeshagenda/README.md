# pradeshagenda.com
Static Hindi news site. Story = `content/YYYY/MM/<slug>.md` (header lines, `---`, markdown body) + `media/<image>.webp` (1280x720).
Header keys: title, summary, cat, date (YYYY-MM-DD HH:MM IST), image, image_alt, credit, sources (`name|url;;name|url`) required; seo_title, district, updated, author (desk/devender-malik), caption, tags, top, correction optional.
Publish: `python3 release.py`. Hostinger cron runs `hosting/sync.php` every 5 minutes and pulls new packs. Never edit files on the host.
Story card image without a photo: `assets.card(headline, label, "media/x.webp")`, credit `ग्राफ़िक: प्रदेश एजेंडा`.
Search engines: every release lists its new/updated stories (`urls` in pkg/latest.json); `hosting/sync.php` on the host then announces feed.xml by WebSub (Google) and the addresses by IndexNow (Bing etc.), result in its sync.log. Nothing to do by hand; the sitemaps (with lastmod) are rebuilt on every release.
AdSense: ADSENSE in config.py puts the owner's meta tag on every page and the script on every page except search and 404; server/ads.txt. Do not remove.
Newsroom rules for writing: NEWSROOM.md. Photo library: `stock/` (Pexels, free licence).

Story field `photo: x-photo.webp` (made by `assets.posters`) = clean photo used for og:image and NewsArticle schema; `image:` is what the page shows.

Push notifications: the last lines of `static/site.js`, marked "QS Push ... (keep this line)", load the owner's own push tool (dkmalik.in) and show the subscribe box. NEVER remove or change them, also when rewriting site.js. Files named by that tool on the server are not ours; leave them alone.

Telegram alerts: `alerts` in pkg/latest.json (made by release.py from new stories and changed `updated:` times) are posted by `hosting/sync.php` to @pradeshagenda. The bot token is only on the host, in telegram.txt next to sync.php (outside public_html). Results are in sync.log.
