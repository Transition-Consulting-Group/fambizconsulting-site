<?php
/*
 * Receives the Contact form and the Family Business Health Check on GoDaddy (cPanel) hosting,
 * checks for spam, and emails each submission. Nothing is saved on the server.
 *
 * The receiving address and the reCAPTCHA secret key live in tcg-config.php, OUTSIDE the public web folder.
 * Start from _godaddy/tcg-config.sample.php. Never put real values in this file: the repo is public.
 * Works on PHP 7.4 and later.
 */
declare(strict_types=1);

ini_set('display_errors', '0');
mb_internal_encoding('UTF-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

const SCALE = ['Strongly Disagree' => 0, 'Disagree' => 25, 'Neither Disagree nor Agree' => 50, 'Agree' => 75, 'Strongly Agree' => 100];
const AREAS = ['family' => 'Family', 'business' => 'Business', 'ownership' => 'Ownership', 'governance' => 'Governance'];
const TOPICS = [
    'consulting' => 'Consulting for my family business',
    'peer-alliance' => 'The Peer Alliance: Current & Emerging Leaders',
    'peer-alliance-next-gen' => 'The Peer Alliance: Next-Gen group',
    'referral' => 'Referring a family',
    'speaking' => 'Speaking or media',
    'other' => 'Something else',
];
const ABOUT = [
    'generation_business' => 'In what generation is your family business?',
    'generation_you' => 'What generation are you in your family business?',
    'generation_you_other' => 'If Other, please specify',
    'family_working' => 'How many family members are working in your business?',
    'family_owners' => 'How many family members have an ownership stake in your business?',
    'employees' => 'How many employees work in the business?',
];
/* Keep these in step with the statements in health-check/index.html (_godaddy/test.py checks that they match). */
const STATEMENTS = [
    'family' => [
        'The quality of communication among family members is good.',
        'We constructively manage disagreements and conflicts.',
        'We have a shared set of values that guide how the family relates to the business.',
        'We have a clear family business policy, including entry criteria and compensation.',
        'The family is aligned on the long-term direction and purpose of the business.',
    ],
    'business' => [
        'The management team is aligned on the future direction of the business.',
        'The business has a formally documented and communicated strategic plan.',
        'The future of leadership is clear, including who will lead, when the transition will occur, and how it will occur.',
        'The next generation has, or is developing, the capabilities and leadership skills needed to run the business.',
        'The senior generation is emotionally and practically ready to “let go” of day-to-day control.',
    ],
    'ownership' => [
        'Ownership and management are aligned on the vision and future direction of the business.',
        'Owners have a clear understanding of their rights, roles, responsibilities, and decision-making ability.',
        'The ownership group has clearly communicated its expectations around growth, risk, profitability, and liquidity for the business.',
        'There is an appropriate level of transparency between the business and the ownership group (financials, performance, and risk).',
        'The future of ownership is clear, including who will own it, in what proportions, how it will be passed, and over what time frame.',
    ],
    'governance' => [
        'We have a formal governance process in place, including a Board of Advisors or Board of Directors.',
        'We have a fiduciary Board of Directors, including outside, independent members.',
        'Decision making is clear and appropriately communicated among ownership, the Board, and management.',
        'We have clearly defined roles and responsibilities for the Board.',
        'We have clear criteria for Board membership (skills, experience, independence, and family representation).',
    ],
];
const FALLBACK = 'Please try again, or call or email us using the contact details at the bottom of our website.';

function wants_json(): bool
{
    return strpos((string) ($_SERVER['HTTP_ACCEPT'] ?? ''), 'application/json') !== false;
}

function finish(int $status, string $message, string $redirect = ''): void
{
    if (wants_json()) {
        http_response_code($status);
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['ok' => $redirect !== '', 'message' => $message, 'redirect' => $redirect], JSON_UNESCAPED_UNICODE);
        exit;
    }
    if ($redirect !== '') {
        header('Location: ' . $redirect, true, 303);
        exit;
    }
    http_response_code($status);
    header('Content-Type: text/html; charset=utf-8');
    $m = htmlspecialchars($message, ENT_QUOTES, 'UTF-8');
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        . '<title>Your message was not sent | Transition Consulting Group</title><link rel="stylesheet" href="/assets/css/site.css"></head>'
        . '<body><main class="section"><div class="wrap stack"><h1 class="h2">Your message was not sent.</h1><p>' . $m
        . '</p><p>Use your browser&#8217;s Back button to return to the form.</p></div></main></body></html>';
    exit;
}

/** One line of text: no line breaks or control characters, so it is safe in email headers. */
function line(string $key, int $max = 200): string
{
    $v = $_POST[$key] ?? '';
    $v = is_string($v) ? mb_scrub($v) : '';
    $v = (string) preg_replace('/[\p{Cc}\p{Zl}\p{Zp}\s]+/u', ' ', $v);
    return mb_substr(trim($v), 0, $max);
}

function paragraph(string $key, int $max = 10000): string
{
    $v = $_POST[$key] ?? '';
    $v = is_string($v) ? mb_scrub($v) : '';
    $v = str_replace(["\r\n", "\r"], "\n", $v);
    $v = (string) preg_replace('/[^\P{Cc}\n\t]/u', '', $v);
    return mb_substr(trim($v), 0, $max);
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

/** At most 10 tries from one address in 10 minutes. Keeps only a scrambled address and times, in a temporary file. */
function too_many(string $salt): bool
{
    $f = sys_get_temp_dir() . '/tcg-form-' . hash_hmac('sha256', (string) ($_SERVER['REMOTE_ADDR'] ?? ''), $salt);
    $h = @fopen($f, 'c+');
    if (!$h) {
        return false;
    }
    flock($h, LOCK_EX);
    $now = time();
    $times = array_filter(array_map('intval', explode(',', (string) stream_get_contents($h))), function ($t) use ($now) {
        return $t > $now - 600;
    });
    $over = count($times) >= 10;
    if (!$over) {
        $times[] = $now;
    }
    ftruncate($h, 0);
    rewind($h);
    fwrite($h, implode(',', $times));
    fclose($h);
    return $over;
}

/** Returns 'ok', 'failed' (the visitor should tick the box again), or 'unavailable' (Google or a key is the problem). */
function check_recaptcha(array $c): string
{
    $token = $_POST['g-recaptcha-response'] ?? '';
    if (!is_string($token) || $token === '') {
        return 'failed';
    }
    $ch = curl_init($c['recaptcha_verify_url'] ?? 'https://www.google.com/recaptcha/api/siteverify');
    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => http_build_query(['secret' => $c['recaptcha_secret'], 'response' => $token]),
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_TIMEOUT => 10,
    ]);
    $body = curl_exec($ch);
    $r = is_string($body) ? json_decode($body, true) : null;
    if (!is_array($r)) {
        error_log('TCG form: could not reach reCAPTCHA');
        return 'unavailable';
    }
    if (!empty($r['success'])) {
        return 'ok';
    }
    $codes = (array) ($r['error-codes'] ?? []);
    if (array_intersect($codes, ['missing-input-secret', 'invalid-input-secret'])) {
        error_log('TCG form: the reCAPTCHA secret key is wrong');
        return 'unavailable';
    }
    return 'failed';
}

function band(int $n): string
{
    return $n >= 75 ? 'Strong' : ($n >= 50 ? 'Developing' : 'Needs attention');
}

/** Scores the answers here, with the same rules as the results page, instead of trusting numbers sent by the browser. */
function health_check_body(): string
{
    $scores = [];
    $detail = '';
    foreach (AREAS as $a => $label) {
        $vals = [];
        $detail .= "\n" . strtoupper($label) . "\n";
        foreach (STATEMENTS[$a] as $i => $statement) {
            $ans = line($a . '_' . ($i + 1), 40);
            if (isset(SCALE[$ans])) {
                $vals[] = SCALE[$ans];
            } elseif ($ans !== 'Not Applicable') {
                $ans = 'Not answered';
            }
            $detail .= '- ' . $statement . "\n  " . $ans . "\n";
        }
        $scores[$a] = $vals ? [(int) round(array_sum($vals) / count($vals)), count($vals)] : null;
    }
    $have = array_filter($scores);
    $overall = $have ? (int) round(array_sum(array_column($have, 0)) / count($have)) : null;

    $b = "SCORES\nOverall: " . ($overall === null ? 'Not scored' : $overall . ' / 100 (' . band($overall) . ')') . "\n";
    foreach (AREAS as $a => $label) {
        $s = $scores[$a];
        $b .= $label . ': ' . ($s === null ? 'Not scored (no answers)' : $s[0] . ' / 100 (' . band($s[0]) . ', ' . $s[1] . ' of 5 answered)') . "\n";
    }
    $b .= "\nABOUT THE BUSINESS\n";
    foreach (ABOUT as $k => $q) {
        $v = line($k);
        if ($v !== '' || $k !== 'generation_you_other') {
            $b .= $q . "\n  " . ($v === '' ? 'Not answered' : $v) . "\n";
        }
    }
    return $b . $detail;
}

/* ---------- Handle the request ---------- */

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    finish(405, 'This address only receives forms from our website.');
}
$origin = (string) ($_SERVER['HTTP_ORIGIN'] ?? '');
if ($origin !== '' && strcasecmp((string) preg_replace('#^https?://#i', '', $origin), (string) ($_SERVER['HTTP_HOST'] ?? '')) !== 0) {
    finish(403, 'This address only receives forms from our website.');
}

$form = line('form-name', 40);
$thanks = ['inquiry' => '/contact/thanks/', 'health-check' => '/health-check/thanks/'];
if (!isset($thanks[$form])) {
    finish(400, 'We could not tell which form this came from. ' . FALLBACK);
}
if (line('bot-field') !== '') {
    finish(200, '', $thanks[$form]); // Hidden trap field: only spam programs fill it in. Pretend it worked, send nothing.
}

$c = load_config();
if (empty($c['to']) || empty($c['from']) || empty($c['recaptcha_secret'])) {
    error_log('TCG form: tcg-config.php is missing or incomplete');
    finish(503, 'Our form is not working right now, so your message was not sent. ' . FALLBACK);
}

$name = line('name', 100);
$email = line('email', 200);
$phone = line('phone', 50);
$company = line('company', 150);
$message = paragraph($form === 'inquiry' ? 'message' : 'anything_else');
if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    finish(422, 'Please enter your name and a valid email address.');
}
if ($form === 'inquiry' && $message === '') {
    finish(422, 'Please tell us a little about your situation.');
}
if ($form === 'health-check' && $company === '') {
    finish(422, 'Please enter your company.');
}
if (too_many((string) $c['recaptcha_secret'])) {
    finish(429, 'We have received several submissions from you in a short time. Please wait 10 minutes and try again.');
}
$check = check_recaptcha($c);
if ($check === 'failed') {
    finish(422, 'Please tick the “I’m not a robot” box and send the form again.');
}
if ($check === 'unavailable') {
    finish(503, 'We could not complete the spam check, so your message was not sent. ' . FALLBACK);
}

if ($form === 'inquiry') {
    $topic = TOPICS[line('topic', 40)] ?? 'Not chosen';
    $subject = 'Website inquiry from ' . $name;
    $body = "Name: $name\nEmail: $email\nPhone: " . ($phone ?: 'Not given') . "\nTopic: $topic\n\nMESSAGE\n$message\n";
} else {
    $subject = 'Health Check from ' . $name . ', ' . $company;
    $follow = line('follow_up', 10);
    $body = "Name: $name\nCompany: $company\nEmail: $email\nPhone: " . ($phone ?: 'Not given')
        . "\nWants us to follow up: " . (in_array($follow, ['Yes', 'No'], true) ? $follow : 'Not answered') . "\n\n"
        . health_check_body() . "\nANYTHING ELSE\n" . ($message ?: 'Nothing added') . "\n";
}
// Label suspicious messages rather than blocking them, so a real inquiry is never lost.
if (preg_match_all('#https?://|www\.#i', $message) > 3) {
    $subject = '[Possible spam] ' . $subject;
}
$body .= "\n--\nSent from the form on " . ($_SERVER['HTTP_HOST'] ?? 'the website') . ". Reply to this email to answer $name.\n";

$headers = [
    'From' => 'TCG Website <' . $c['from'] . '>',
    'Reply-To' => $email,
    'MIME-Version' => '1.0',
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => 'base64',
];
$sent = mail(
    (string) $c['to'],
    mb_encode_mimeheader($subject, 'UTF-8', 'B', "\r\n", 9),
    chunk_split(base64_encode($body), 76, "\r\n"),
    $headers,
    '-f' . $c['from']
);
if (!$sent) {
    error_log('TCG form: the server refused to send the email');
    finish(500, 'Something went wrong on our side, so your message was not sent. ' . FALLBACK);
}
finish(200, '', $thanks[$form]);
