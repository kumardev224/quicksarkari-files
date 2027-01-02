# sabhiyojana.com (WordPress) — cloud publishing

Posts are written by a scheduled run in the cloud (RUN.md), packed by `release.py` into `pkg/pNNNNN.zip` and listed in `pkg/latest.json`. The site's private plugin **SY Sync** (`plugin/sy-sync/`) is run by a Hostinger cron every 5 minutes:
1. one small request to GitHub for `pkg/latest.json` (WordPress is not even loaded when there is nothing new);
2. for each new pack: download, check the zip's SHA-256 against latest.json and every file against the manifest, then apply;
3. allowed: create/update a post (by slug), categories, Rank Math title/description/focus keyword, featured image and media/PDF upload, LiteSpeed purge, and a Telegram message once the post is live. It cannot delete anything, never changes an existing post's URL and never turns a published post back into a draft;
4. log: `sy-sync-data/sync.log` next to public_html (also shown read-only under Tools > SY Sync).

No passwords, tokens or keys are ever stored in this repo (it is public). The Telegram bot token and chat id live only on the host in `sy-sync-data/telegram.txt` (line 1 token, line 2 chat id).

Cron (Hostinger hPanel > Advanced > Cron Jobs, every 5 minutes):
`/usr/bin/php /home/<user>/domains/sabhiyojana.com/public_html/wp-content/plugins/sy-sync/cli.php`

Files: `sy.py` toolkit (same post format and Style A poster as the old browser toolkit), `plugin/sy-sync/` (installable zip: `dist/sy-sync.zip`), `tools/poster/` (poster page, fonts, logo). The tracker, photo library and working files stay in the private workspace, not in this public repo. Backup method with the owner's browser: BACKUP.md.
