<?php
// Hostinger cron entry (every 5 minutes):  php /home/<user>/domains/sabhiyojana.com/public_html/wp-content/plugins/sy-sync/cli.php
// Cheap check first: one small HTTPS request to GitHub. WordPress is loaded only when a new pack exists.
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__ . '/lib.php';
$d = sysync_priv_dir();
$lk = fopen($d . '/lock', 'c'); if (!flock($lk, LOCK_EX | LOCK_NB)) exit;

sysync_tg_flush();                                   // retry waiting Telegram messages (no WordPress needed)
$have = (int) @file_get_contents($d . '/seq');
$L = sysync_list(); if (!$L) { sysync_log('no list'); exit(1); }
$todo = array_values(array_filter($L['packs'], fn($p) => (int) $p['seq'] > $have));
if (!$todo) exit;                                // nothing new: done, WordPress never loaded

define('WP_USE_THEMES', false);
// WordPress and some plugins expect a web request: give them the site's own host
$_SERVER += ['HTTP_HOST' => 'sabhiyojana.com', 'SERVER_NAME' => 'sabhiyojana.com', 'REQUEST_URI' => '/', 'REQUEST_METHOD' => 'GET', 'SERVER_PORT' => '443', 'REMOTE_ADDR' => '127.0.0.1'];
$_SERVER['HTTPS'] = 'on';
register_shutdown_function(function () { $e = error_get_last(); if ($e && in_array($e['type'], [E_ERROR, E_PARSE, E_CORE_ERROR, E_COMPILE_ERROR], true)) sysync_log('FATAL ' . $e['message'] . ' @ ' . $e['file'] . ':' . $e['line']); });
require sysync_web_dir() . '/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/image.php';

const SY_OPS = ['post'];                          // the only operation a pack may contain
const SY_STATUS = ['draft', 'publish'];
const SY_MEDIA_EXT = ['webp', 'jpg', 'jpeg', 'png', 'pdf'];

function sysync_fail($m) { sysync_log('STOP: ' . $m); exit(1); }

/** Upload one file from the pack into the Media Library (reused if the same file was uploaded before). */
function sysync_media($zip, $name, $files, $parent = 0, $alt = '') {
    $ext = strtolower(pathinfo($name, PATHINFO_EXTENSION));
    if (!in_array($ext, SY_MEDIA_EXT, true) || !preg_match('~^media/[a-z0-9-]+\.[a-z]+$~', $name)) sysync_fail('media name not allowed: ' . $name);
    $sha = $files[$name] ?? null; if (!$sha) sysync_fail('media not in manifest: ' . $name);
    $old = get_posts(['post_type' => 'attachment', 'post_status' => 'inherit', 'meta_key' => '_sy_sha', 'meta_value' => $sha, 'numberposts' => 1, 'fields' => 'ids']);
    if ($old) return (int) $old[0];
    $tmp = wp_tempnam($name); file_put_contents($tmp, $zip->getFromName($name));
    $id = media_handle_sideload(['name' => basename($name), 'tmp_name' => $tmp], $parent);
    if (is_wp_error($id)) { @unlink($tmp); sysync_fail('upload failed ' . $name . ': ' . $id->get_error_message()); }
    update_post_meta($id, '_sy_sha', $sha);
    if ($alt !== '') update_post_meta($id, '_wp_attachment_image_alt', sanitize_text_field($alt));
    return (int) $id;
}

function sysync_cats($list) {
    $ids = [];
    foreach ((array) $list as $c) {
        $slug = is_array($c) ? ($c['slug'] ?? '') : $c; $name = is_array($c) ? ($c['name'] ?? $slug) : $slug;
        if (!preg_match('/^[a-z0-9-]+$/', $slug)) sysync_fail('bad category ' . $slug);
        $t = get_term_by('slug', $slug, 'category');
        if (!$t) { $r = wp_insert_term(sanitize_text_field($name), 'category', ['slug' => $slug]); if (is_wp_error($r)) sysync_fail('category ' . $slug); $ids[] = (int) $r['term_id']; sysync_log('category created ' . $slug); }
        else $ids[] = (int) $t->term_id;
    }
    return $ids;
}

function sysync_post($op, $zip, $files) {
    $slug = (string) ($op['slug'] ?? '');
    if (!preg_match('/^[a-z0-9]+(-[a-z0-9]+)*$/', $slug) || preg_match('/(19|20)\d\d/', $slug)) sysync_fail('slug not allowed: ' . $slug);
    $ex = get_posts(['name' => $slug, 'post_type' => 'post', 'post_status' => ['publish', 'draft', 'pending', 'future', 'private'], 'numberposts' => 1]);
    $ex = $ex ? $ex[0] : null;
    $status = (string) ($op['status'] ?? ($ex ? $ex->post_status : 'draft')); if (!in_array($status, SY_STATUS, true)) sysync_fail('status not allowed: ' . $status . ' ' . $slug);
    if ($ex && $ex->post_status === 'publish' && $status !== 'publish') sysync_fail('a published post cannot go back to draft: ' . $slug);
    $author = get_user_by('slug', 'dk-malik'); $author = $author ? $author->ID : 1;
    wp_set_current_user($author);   // same as saving from wp-admin: block markup is not stripped, Rank Math hooks run

    $content = (string) ($op['content'] ?? ($ex ? $ex->post_content : ''));
    foreach ((array) ($op['edits'] ?? []) as $e) {   // small edits on the LIVE content (keeps manual changes made on the site)
        if (!$ex || !is_array($e) || count($e) !== 2) sysync_fail('bad edit for ' . $slug);
        if (substr_count($content, (string) $e[0]) !== 1) { sysync_log('SKIP post ' . $slug . ': edit text not found exactly once'); return; }
        $content = str_replace((string) $e[0], (string) $e[1], $content);
    }
    foreach ((array) ($op['media'] ?? []) as $m) {          // PDFs / extra images used inside the content: {{media:media/x.pdf}}
        $mid = sysync_media($zip, $m, $files, $ex ? $ex->ID : 0);
        $content = str_replace('{{media:' . $m . '}}', esc_url(wp_get_attachment_url($mid)), $content);
    }
    $arr = ['post_type' => 'post', 'post_status' => $status, 'post_content' => $content];
    if (isset($op['title'])) $arr['post_title'] = wp_strip_all_tags((string) $op['title']);
    if (isset($op['excerpt'])) $arr['post_excerpt'] = sanitize_textarea_field((string) $op['excerpt']);
    if (isset($op['cats'])) $arr['post_category'] = sysync_cats($op['cats']);
    if ($ex) { $arr['ID'] = $ex->ID; $arr['post_name'] = $ex->post_name; }   // URL never changes
    else { $arr['post_name'] = $slug; $arr['post_author'] = $author; }
    $id = $ex ? wp_update_post(wp_slash($arr), true) : wp_insert_post(wp_slash($arr), true);
    if (is_wp_error($id)) sysync_fail('save failed ' . $slug . ': ' . $id->get_error_message());
    $now = get_post($id);
    if ($ex && $now->post_name !== $ex->post_name) sysync_fail('URL changed unexpectedly for ' . $slug);   // should never happen
    if (!$ex && $now->post_name !== $slug) sysync_log('note: WordPress gave new post the URL ' . $now->post_name . ' (slug was taken)');

    if (!empty($op['seo']) && is_array($op['seo'])) {
        $map = ['title' => 'rank_math_title', 'desc' => 'rank_math_description', 'focus' => 'rank_math_focus_keyword'];
        foreach ($map as $k => $meta) if (isset($op['seo'][$k])) update_post_meta($id, $meta, sanitize_text_field((string) $op['seo'][$k]));
    }
    if (!empty($op['image'])) {
        if ($ex && has_post_thumbnail($id) && empty($op['replace_image'])) sysync_log('kept existing featured image of ' . $slug);
        else {
            $alt = (string) ($op['image_alt'] ?? ''); $mid = sysync_media($zip, (string) $op['image'], $files, $id, $alt);
            set_post_thumbnail($id, $mid);
            $c = get_post_field('post_content', $id);
            if (strpos($c, '{{img}}') !== false) {      // the poster also shows inside the post, as on the old toolkit
                $src = wp_get_attachment_image_url($mid, 'large') ?: wp_get_attachment_url($mid);
                $blk = '<!-- wp:image {"id":' . $mid . ',"sizeSlug":"large"} -->' . "\n" . '<figure class="wp-block-image size-large"><img src="' . esc_url($src) . '" alt="' . esc_attr($alt) . '" class="wp-image-' . $mid . '"/></figure>' . "\n" . '<!-- /wp:image -->';
                wp_update_post(wp_slash(['ID' => $id, 'post_content' => str_replace('{{img}}', $blk, $c)]));
            }
        }
    }
    if (array_key_exists('last_date', $op)) {
        $v = (string) $op['last_date'];
        if ($v === '') delete_post_meta($id, '_sy_last_date');
        elseif (preg_match('/^\d{4}-\d{2}-\d{2}\|.{2,80}$/u', $v)) update_post_meta($id, '_sy_last_date', sanitize_text_field($v));
    }
    do_action('litespeed_purge_post', $id);
    sysync_log(($ex ? 'updated ' : 'created ') . $status . ' ' . $id . ' /' . $now->post_name . '/');

    // Telegram: once per message text, and only when the post is live
    if (!empty($op['tg']) && get_post_status($id) === 'publish') {
        $text = trim((string) $op['tg']); $h = sha1($text);
        if (get_post_meta($id, '_sy_tg_sha', true) !== $h) {
            $text = str_replace('{{url}}', get_permalink($id), $text);
            $qf = sysync_priv_dir() . '/tgqueue.json'; $q = json_decode((string) @file_get_contents($qf), true) ?: [];
            $q['p' . $id . '-' . substr($h, 0, 8)] = ['text' => $text, 'n' => 0];
            file_put_contents($qf, json_encode($q, JSON_UNESCAPED_UNICODE));
            update_post_meta($id, '_sy_tg_sha', $h);
        }
    }
}

foreach ($todo as $p) {
    $seq = (int) $p['seq'];
    if ($have && $seq !== $have + 1) sysync_fail('gap before pack ' . $seq);
    if (!preg_match('/^p\d{5}\.zip$/', (string) $p['file'])) sysync_fail('bad pack name');
    $z = sysync_get(SY_REPO_RAW . $p['file'], [], 120);
    if ($z === null || !hash_equals((string) $p['sha256'], hash('sha256', $z))) sysync_fail('pack ' . $seq . ' missing or hash mismatch');
    $t = $d . '/pack.zip'; file_put_contents($t, $z);
    $zip = new ZipArchive; if ($zip->open($t) !== true) sysync_fail('zip error');
    $man = json_decode((string) $zip->getFromName('manifest.json'), true);
    if (!is_array($man) || (int) ($man['seq'] ?? 0) !== $seq || !isset($man['files'], $man['ops'])) sysync_fail('bad manifest in ' . $seq);
    for ($i = 0; $i < $zip->numFiles; $i++) {       // every file must be listed in the manifest with the right hash
        $n = $zip->getNameIndex($i); if ($n === 'manifest.json' || substr($n, -1) === '/') continue;
        if (!isset($man['files'][$n]) || !hash_equals($man['files'][$n], hash('sha256', $zip->getFromIndex($i)))) sysync_fail('file hash mismatch ' . $n);
    }
    foreach ($man['ops'] as $op) {
        if (!in_array($op['op'] ?? '', SY_OPS, true)) sysync_fail('operation not allowed: ' . ($op['op'] ?? '?'));
        $ck = $op['content_file'] ?? null;              // long content is stored as a file in the pack
        if ($ck) { if (!isset($man['files'][$ck])) sysync_fail('content file not in manifest'); $op['content'] = $zip->getFromName($ck); }
        sysync_post($op, $zip, $man['files']);
    }
    $zip->close(); @unlink($t);
    do_action('litespeed_purge_url', home_url('/'));
    file_put_contents($d . '/seq', $seq); $have = $seq; sysync_log('pack ' . $seq . ' applied');
}
sysync_tg_flush();
