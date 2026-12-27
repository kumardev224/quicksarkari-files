# pradeshagenda.com
Static Hindi news site. Story = `content/YYYY/MM/<slug>.md` (header lines, `---`, markdown body) + `media/<image>.webp` (1280x720).
Header keys: title, summary, cat, date (YYYY-MM-DD HH:MM IST), image, image_alt, credit, sources (`name|url;;name|url`) required; seo_title, district, updated, author (desk/devender-malik), caption, tags, top, correction optional.
Publish: `python3 release.py`. Hostinger cron runs `hosting/sync.php` every 5 minutes and pulls new packs. Never edit files on the host.
Story card image without a photo: `assets.card(headline, label, "media/x.webp")`, credit `ग्राफ़िक: प्रदेश एजेंडा`.
Newsroom rules for writing: NEWSROOM.md. Photo library: `stock/` (Pexels, free licence).

Story field `photo: x-photo.webp` (made by `assets.posters`) = clean photo used for og:image and NewsArticle schema; `image:` is what the page shows.
