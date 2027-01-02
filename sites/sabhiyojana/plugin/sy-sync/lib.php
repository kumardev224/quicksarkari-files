<?php
// Shared helpers. No WordPress needed for the first part (cheap check from cron).
if (PHP_SAPI !== 'cli' && !defined('ABSPATH')) { http_response_code(404); exit; }

const SY_REPO_API = 'https://api.github.com/repos/kumardev224/quicksarkari-files/contents/sites/sabhiyojana/pkg/';
const SY_REPO_RAW = 'https://raw.githubusercontent.com/kumardev224/quicksarkari-files/main/sites/sabhiyojana/pkg/';

/** public_html = 3 levels up from wp-content/plugins/sy-sync/; the private folder sits next to public_html. */
function sysync_web_dir() { return dirname(__DIR__, 3); }
function sysync_priv_dir() {
    $d = dirname(sysync_web_dir()) . '/sy-sync-data';
    if (!is_dir($d)) @mkdir($d, 0700, true);
    return $d;
}
function sysync_log($m) {
    $f = sysync_priv_dir() . '/sync.log';
    if (@filesize($f) > 300000) @rename($f, $f . '.1');
    file_put_contents($f, date('c') . ' ' . $m . "\n", FILE_APPEND);
    if (PHP_SAPI === 'cli') echo $m, "\n";
}
function sysync_get($url, $hdr = [], $timeout = 60) {
    $c = curl_init($url);
    curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => 1, CURLOPT_TIMEOUT => $timeout, CURLOPT_FOLLOWLOCATION => 1,
        CURLOPT_USERAGENT => 'sabhiyojana-sync', CURLOPT_HTTPHEADER => $hdr]);
    $b = curl_exec($c); $k = curl_getinfo($c, CURLINFO_HTTP_CODE); curl_close($c);
    return $k === 200 ? $b : null;
}
function sysync_list() {
    $b = sysync_get(SY_REPO_API . 'latest.json?ref=main', ['Accept: application/vnd.github.raw+json'], 30);
    if ($b === null) $b = sysync_get(SY_REPO_RAW . 'latest.json', [], 30);
    $L = json_decode((string) $b, true);
    return isset($L['packs']) && is_array($L['packs']) ? $L : null;
}

/** Telegram: token and chat id live only in sy-sync-data/telegram.txt (line 1 token, line 2 chat id). Never in GitHub. */
function sysync_tg_conf() {
    $l = @file(sysync_priv_dir() . '/telegram.txt', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [];
    $tok = trim($l[0] ?? ''); $chat = trim($l[1] ?? '');
    if (!preg_match('/^\d+:[\w-]{30,}$/', $tok) || !preg_match('/^(-?\d+|@\w{4,})$/', $chat)) return null;
    return [$tok, $chat];
}
function sysync_tg_flush() {
    $qf = sysync_priv_dir() . '/tgqueue.json';
    $q = json_decode((string) @file_get_contents($qf), true) ?: [];
    if (!$q) return;
    $conf = sysync_tg_conf();
    if (!$conf) { sysync_log('telegram: telegram.txt missing or invalid, ' . count($q) . ' message(s) waiting'); return; }
    [$tok, $chat] = $conf;
    foreach ($q as $k => $x) {
        $c = curl_init('https://api.telegram.org/bot' . $tok . '/sendMessage');
        curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => 1, CURLOPT_TIMEOUT => 30, CURLOPT_POST => 1,
            CURLOPT_POSTFIELDS => json_encode(['chat_id' => $chat, 'text' => $x['text'], 'link_preview_options' => ['is_disabled' => false]], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES),
            CURLOPT_HTTPHEADER => ['Content-Type: application/json']]);
        $r = json_decode((string) curl_exec($c), true) ?: ['ok' => false, 'description' => 'no answer']; curl_close($c);
        if (!empty($r['ok'])) { unset($q[$k]); sysync_log('telegram sent ' . $k); }
        else { $q[$k]['n'] = ($x['n'] ?? 0) + 1; sysync_log('telegram failed ' . $k . ': ' . ($r['description'] ?? '')); if ($q[$k]['n'] >= 12) unset($q[$k]); break; }
        sleep(2);
    }
    if ($q) file_put_contents($qf, json_encode($q, JSON_UNESCAPED_UNICODE)); else @unlink($qf);
}
