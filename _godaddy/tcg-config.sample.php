<?php
/*
 * SAMPLE settings for the website's forms and the Ask Syd chat.
 * On GoDaddy: copy this file to the folder ABOVE the public web folder (next to public_html, not inside it),
 * name it tcg-config.php, and fill in the values there. Never add the filled-in file to GitHub or a chat.
 */
return [
    'to' => '',               // the email address that receives submissions
    'from' => '',             // the address the website sends from: a real mailbox or alias on our own domain
    'recaptcha_secret' => '', // the SECRET key from Google reCAPTCHA (v2, "I'm not a robot" checkbox)
    'claude_key' => '',       // Ask Syd: TCG's key from Claude Console. Empty = Syd can't answer (forms still work)
    'syd_daily_limit' => 2000, // Ask Syd: the most questions he answers in 24 hours, from all visitors together
];
