<?php
/*
 * Ask Syd on GoDaddy: sends a visitor's question to Claude with the site's text and returns the answer.
 * The same job as netlify/functions/ask-syd.mjs, which runs the preview. Reached at /api/ask-syd (.htaccess).
 *
 * Nothing a visitor types is saved or logged. TCG's Claude key lives in tcg-config.php, OUTSIDE the public
 * web folder ('claude_key'). Removing the key turns Syd's answers off at once; visitors then see the contact details.
 * Syd's rules and the site text are in syd/knowledge.php, which _godaddy/build.py makes from netlify/syd/.
 * Works on PHP 7.4 and later.
 */
declare(strict_types=1);

ini_set('display_errors', '0');
mb_internal_encoding('UTF-8');

const MAX_QUESTIONS = 12;       // in one conversation
const MAX_QUESTION = 800;       // characters
const MAX_ANSWER = 4000;
const PER_MINUTE = 10;          // from one visitor
const PER_VISITOR_DAY = 100;
const PER_DAY = 500;            // from everyone together; change with 'syd_daily_limit' in tcg-config.php
const WORKSPACE = 'wrkspc_01VR1iJCwC5DByeySqStePU8'; // TCG's Claude Console workspace: an ID, not a secret

function reply(int $status, array $body): void
{
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    header('X-Robots-Tag: noindex');
    echo json_encode($body, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function load_config(): array
{
    $paths = [];
    if (getenv('TCG_CONFIG')) {
        $paths[] = (string) getenv('TCG_CONFIG');
    }
    // Look in the folders above the public web folder, nearest first.
    $dir = dirname(__DIR__);
    for ($i = 0; $i < 3; $i++) {
        $dir = dirname($dir);
        $paths[] = $dir . '/tcg-config.php';
    }
    foreach ($paths as $p) {
        if (@is_file($p)) {
            $c = require $p;
            if (is_array($c)) {
                return $c;
            }
        }
    }
    return [];
}

/** Counts one more use under $name. Returns false when $max was already reached within $seconds. */
function allow(string $name, int $max, int $seconds): bool
{
    $h = @fopen(sys_get_temp_dir() . '/tcg-syd-' . $name, 'c+');
    if (!$h) {
        return true;
    }
    flock($h, LOCK_EX);
    $now = time();
    $times = array_filter(array_map('intval', explode(',', (string) stream_get_contents($h))), function ($t) use ($now, $seconds) {
        return $t > $now - $seconds;
    });
    $ok = count($times) < $max;
    if ($ok) {
        $times[] = $now;
    }
    ftruncate($h, 0);
    rewind($h);
    fwrite($h, implode(',', $times));
    fclose($h);
    return $ok;
}

/** A scrambled form of the visitor's address, so the real one is never written down. */
function visitor(string $salt): string
{
    $ip = (string) ($_SERVER['REMOTE_ADDR'] ?? '');
    $bin = @inet_pton($ip);
    if ($bin !== false && strlen($bin) === 16) {
        $ip = bin2hex(substr($bin, 0, 8)); // one home or office usually shares this part of an IPv6 address
    }
    return hash_hmac('sha256', $ip, $salt);
}

/** Checks the conversation and keeps only what Claude needs. Returns 'bad', 'long', or the messages. */
function read_messages(string $raw)
{
    $d = json_decode($raw, true);
    $in = is_array($d) ? ($d['messages'] ?? null) : null;
    if (!is_array($in) || !$in || count($in) % 2 === 0 || array_keys($in) !== range(0, count($in) - 1)) {
        return 'bad';
    }
    if (count($in) > MAX_QUESTIONS * 2 - 1) {
        return 'long';
    }
    $out = [];
    foreach ($in as $i => $m) {
        $role = $i % 2 ? 'assistant' : 'user';
        $text = is_array($m) ? ($m['content'] ?? null) : null;
        if (!is_string($text) || ($m['role'] ?? '') !== $role || trim($text) === '' || mb_strlen($text) > ($i % 2 ? MAX_ANSWER : MAX_QUESTION)) {
            return 'bad';
        }
        $out[] = ['role' => $role, 'content' => $text];
    }
    return $out;
}

/** Turns Claude's text into paragraphs, links to our own pages, and whether to show the contact card. */
function tidy(string $text, array $paths): array
{
    $contact = strpos($text, '[[CONTACT]]') !== false;
    // The marker belongs on its own line; if it lands inside a sentence, keep the sentence readable.
    $text = (string) preg_replace('/^[ \t]*\[\[CONTACT\]\][ \t]*$/m', '', str_replace("\r", '', $text));
    $text = (string) preg_replace('/([.!?])[ \t]*\[\[CONTACT\]\]/', '$1', $text);
    $text = str_replace('[[CONTACT]]', 'use the details below', $text);
    $links = [];
    $text = (string) preg_replace_callback('/\[([^\]]+)\]\(([^)\s]+)\)/', function ($m) use (&$links, $paths) {
        if (in_array($m[2], $paths, true) && !isset($links[$m[2]])) {
            $links[$m[2]] = ['label' => $m[1], 'path' => $m[2]];
        }
        return "\x01" . $m[1] . "\x01";
    }, $text);
    $paras = [];
    foreach (explode("\n", $text) as $l) {
        // A line that was only a link becomes part of the "Read more" list; an inline link keeps its words.
        if (preg_match('/^\s*[-•]?\s*\x01[^\x01]*\x01\.?\s*$/u', $l)) {
            continue;
        }
        $l = trim(str_replace(["\x01", '**'], '', $l));
        if ($l !== '') {
            $paras[] = $l;
        }
    }
    return ['paras' => $paras, 'links' => array_slice(array_values($links), 0, 3), 'contact' => $contact];
}

/* ---------- Handle the request ---------- */

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    reply(405, ['error' => 'method']);
}
$origin = (string) preg_replace('#^https?://#i', '', (string) ($_SERVER['HTTP_ORIGIN'] ?? ''));
if ($origin === '' || strcasecmp($origin, (string) ($_SERVER['HTTP_HOST'] ?? '')) !== 0) {
    reply(403, ['error' => 'origin']);
}
$raw = (string) file_get_contents('php://input', false, null, 0, 220001);
if (strlen($raw) > 220000) {
    reply(413, ['error' => 'long']);
}
$messages = read_messages($raw);
if (!is_array($messages)) {
    reply(400, ['error' => $messages]);
}

$c = load_config();
$key = trim((string) ($c['claude_key'] ?? ''));
if ($key === '') {
    error_log('Ask Syd: no claude_key in tcg-config.php');
    reply(503, ['error' => 'off']);
}
$who = visitor($key);
if (!allow($who . '-m', PER_MINUTE, 60)) {
    reply(429, ['error' => 'busy']);
}
if (!allow($who . '-d', PER_VISITOR_DAY, 86400)) {
    reply(503, ['error' => 'limit']);
}
if (!allow(hash_hmac('sha256', 'everyone', $key), max(1, (int) ($c['syd_daily_limit'] ?? PER_DAY)), 86400)) {
    error_log('Ask Syd: the daily limit for all visitors was reached');
    reply(503, ['error' => 'limit']);
}

define('TCG_SYD', true);
$k = require __DIR__ . '/knowledge.php';
$payload = json_encode([
    'model' => (string) ($c['syd_model'] ?? 'claude-haiku-5-5'),
    'max_tokens' => 2000,
    'output_config' => ['effort' => 'low'],
    // The rules and site text are the same every time, so Claude reuses them between questions at a lower price.
    'system' => [['type' => 'text', 'text' => $k['system'], 'cache_control' => ['type' => 'ephemeral']]],
    'messages' => $messages,
], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);

@set_time_limit(45);
$ch = curl_init((string) ($c['claude_url'] ?? 'https://api.anthropic.com/v1/messages'));
curl_setopt_array($ch, [
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => $payload,
    CURLOPT_HTTPHEADER => [
        'Content-Type: application/json',
        'x-api-key: ' . $key,
        'anthropic-version: 2023-06-01',
        'anthropic-workspace-id: ' . (string) ($c['claude_workspace'] ?? WORKSPACE),
        'Expect:',
    ],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_CONNECTTIMEOUT => 5,
    CURLOPT_TIMEOUT => 28,
]);
$res = curl_exec($ch);
$status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
$data = is_string($res) ? json_decode($res, true) : null;
if ($status !== 200 || !is_array($data)) {
    // Claude's own error text (a wrong key, no credit left) is safe to log; it never includes the visitor's words.
    $e = is_array($data) ? (array) ($data['error'] ?? []) : [];
    error_log('Ask Syd: Claude did not answer (' . ($status ?: 'no connection') . ' ' . ($e['type'] ?? '') . ') ' . mb_substr((string) ($e['message'] ?? ''), 0, 200));
    reply(502, ['error' => 'upstream']);
}

$text = '';
foreach ((array) ($data['content'] ?? []) as $b) {
    if (is_array($b) && ($b['type'] ?? '') === 'text') {
        $text .= (string) $b['text'];
    }
}
$out = tidy($text, $k['paths']);
if (!$out['paras'] || ($data['stop_reason'] ?? '') === 'refusal') {
    $out = ['paras' => ['I can’t help with that one here, but David and Adam would be glad to talk.'], 'links' => [], 'contact' => true];
}
reply(200, $out);
