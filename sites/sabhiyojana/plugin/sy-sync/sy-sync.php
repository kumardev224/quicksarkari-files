<?php
/**
 * Plugin Name: SY Sync (private)
 * Description: Pulls post packs for sabhiyojana.com from its own GitHub folder. Runs only from the Hostinger cron (cli.php), never from visitors. Can only create/update posts, categories, SEO fields, featured images and media, and purge the cache. It never deletes posts and never changes a post URL.
 * Version: 1.0.0
 * Author: DK Malik
 */
if (!defined('ABSPATH')) exit;

/** Read-only status box under Tools > SY Sync. Nothing here changes the site. */
add_action('admin_menu', function () {
    add_management_page('SY Sync', 'SY Sync', 'manage_options', 'sy-sync', function () {
        require_once __DIR__ . '/lib.php';
        $d = sysync_priv_dir();
        $seq = (int) @file_get_contents($d . '/seq');
        $log = @file($d . '/sync.log') ?: [];
        $tg = is_file($d . '/telegram.txt') ? 'yes' : 'no (add telegram.txt, see README)';
        echo '<div class="wrap"><h1>SY Sync</h1><p>Last pack applied: <b>' . $seq . '</b> &nbsp; Telegram set up: <b>' . esc_html($tg) . '</b></p>';
        echo '<p>Private folder (outside public_html): <code>' . esc_html($d) . '</code></p><pre style="background:#fff;padding:10px;max-height:480px;overflow:auto">';
        foreach (array_slice($log, -60) as $l) echo esc_html($l);
        echo '</pre></div>';
    });
});

/** Last-date list: posts can carry _sy_last_date = "YYYY-MM-DD|label". Snippet 7 can merge these via this helper. */
function sy_sync_last_dates() {
    $out = [];
    $q = get_posts(['post_type' => 'post', 'post_status' => 'publish', 'numberposts' => 300, 'meta_key' => '_sy_last_date', 'fields' => 'ids', 'no_found_rows' => true]);
    foreach ($q as $id) {
        $v = get_post_meta($id, '_sy_last_date', true);
        if (!preg_match('/^(\d{4}-\d{2}-\d{2})\|(.+)$/u', (string) $v, $m)) continue;
        $out[] = [$m[1], $m[2], wp_make_link_relative(get_permalink($id))];
    }
    return $out;
}

/** Read-only: block markup of a PUBLISHED post, so the cloud toolkit can make exact small edits. Nothing private is returned. */
add_action('rest_api_init', function () {
    register_rest_route('sy-sync/v1', '/raw', ['methods' => 'GET', 'permission_callback' => '__return_true', 'callback' => function ($r) {
        $slug = sanitize_title((string) $r->get_param('slug'));
        $p = get_posts(['name' => $slug, 'post_type' => 'post', 'post_status' => 'publish', 'numberposts' => 1]);
        if (!$p) return new WP_Error('none', 'not found', ['status' => 404]);
        $p = $p[0];
        return ['id' => $p->ID, 'slug' => $p->post_name, 'title' => $p->post_title, 'modified' => $p->post_modified, 'excerpt' => $p->post_excerpt, 'content' => $p->post_content,
            'cats' => wp_get_post_categories($p->ID, ['fields' => 'slugs']), 'seo_title' => get_post_meta($p->ID, 'rank_math_title', true), 'seo_desc' => get_post_meta($p->ID, 'rank_math_description', true)];
    }]);
});

/** Read-only status for the cloud runs: last pack applied, whether Telegram is set up, and how many alerts wait. No secrets. */
add_action('rest_api_init', function () {
    register_rest_route('sy-sync/v1', '/status', ['methods' => 'GET', 'permission_callback' => '__return_true', 'callback' => function () {
        require_once __DIR__ . '/lib.php'; $d = sysync_priv_dir(); $q = json_decode((string) @file_get_contents($d . '/tgqueue.json'), true) ?: [];
        return ['seq' => (int) @file_get_contents($d . '/seq'), 'telegram' => (bool) sysync_tg_conf(), 'tg_waiting' => count($q)];
    }]);
});
