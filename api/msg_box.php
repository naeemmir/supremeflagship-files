<?php
/* SupremeFoam Flagship MESSAGE BOX (12 Dec 2026): reads and answers the STORE page's Messenger + Instagram chats
   with the owner's computer OFF. Store page only (1511927335328498). Never KONEX. The key stays on this server:
   <site>/private/msgbox/meta.key (pasted by the owner on the setup page). The key is never shown to anyone.
   Proof (same as the other store boxes): GET ?challenge=1 -> CODE; add "# msgbox-proof CODE" to the owner queue Google Doc;
   then within 15 minutes:  ?list=1&code=CODE[&platform=messenger|instagram]
                            ?send=1&code=CODE&cid=<conversation id>&to=<user id>&text=<urlencoded text>   (one code = up to 40 sends)
                            ?status=1  (no code: only says if a key is saved and working) */
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow');
const PAGE = '1511927335328498';
const GRAPH = 'https://graph.facebook.com/v21.0';
const DOC = 'https://docs.google.com/document/d/1gzsMITdV52NUJRaauiCqZJsJcMUR9tI5DBc8MQTl9V4/export?format=txt';
$SITE = dirname(__DIR__, 2); $P = $SITE . '/private/msgbox'; if (!is_dir($P)) @mkdir($P, 0700, true);
$chal = "$P/challenge"; $fail = "$P/fail"; $log = "$P/msg_box.log"; $sent = "$P/sent_count";
function out(array $a, int $c = 200): void { http_response_code($c); echo json_encode($a, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit; }
function http(string $m, string $url, array $f = []): array { $ch = curl_init($url); curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60, CURLOPT_FOLLOWLOCATION => true, CURLOPT_HTTPHEADER => ['User-Agent: supremeflagship-msg-box']]);
  if ($m === 'POST') { curl_setopt($ch, CURLOPT_POST, true); curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($f)); }
  $b = (string)curl_exec($ch); $c = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch); $j = json_decode($b, true); return [$c, is_array($j) ? $j : ['raw' => substr($b, 0, 300)]]; }
function clean_err(array $j): string { $e = $j['error'] ?? []; return trim(($e['code'] ?? '') . ' ' . ($e['message'] ?? 'unknown error')); }
function page_token(string $P): array {
  $k = is_file("$P/meta.key") ? trim((string)file_get_contents("$P/meta.key")) : ''; if ($k === '') return ['', 'no key saved'];
  [$c, $j] = http('GET', GRAPH . '/' . PAGE . '?' . http_build_query(['fields' => 'access_token', 'access_token' => $k]));
  if (!empty($j['access_token'])) return [(string)$j['access_token'], ''];
  [$c2, $j2] = http('GET', GRAPH . '/me?' . http_build_query(['fields' => 'id', 'access_token' => $k]));   // maybe the pasted key is already a page key
  if (($j2['id'] ?? '') === PAGE) return [$k, ''];
  return ['', clean_err($j)]; }
if (isset($_GET['status'])) { [$t, $e] = page_token($P); if ($t === '') out(['ok' => false, 'key_saved' => is_file("$P/meta.key"), 'error' => $e]);
  [$c, $j] = http('GET', GRAPH . '/' . PAGE . '/conversations?' . http_build_query(['platform' => 'messenger', 'limit' => 1, 'access_token' => $t]));
  [$c2, $j2] = http('GET', GRAPH . '/' . PAGE . '/conversations?' . http_build_query(['platform' => 'instagram', 'limit' => 1, 'access_token' => $t]));
  out(['ok' => true, 'key_saved' => true, 'messenger' => isset($j['data']) ? 'working' : clean_err($j), 'instagram' => isset($j2['data']) ? 'working' : clean_err($j2)]); }
$recent = is_file($fail) ? array_filter(array_map('intval', file($fail, FILE_IGNORE_NEW_LINES)), fn($t) => $t > time() - 600) : [];
if (count($recent) >= 10) out(['ok' => false, 'error' => 'wait'], 429);
if (isset($_GET['challenge'])) { $n = bin2hex(random_bytes(16)); file_put_contents($chal, time() . ' ' . $n, LOCK_EX); @unlink("$P/proved"); @file_put_contents($sent, '0');
  header('Content-Type: text/plain; charset=utf-8'); echo 'CODE ' . $n; exit; }
$given = (string)($_GET['code'] ?? ''); $saved = is_file($chal) ? explode(' ', trim((string)file_get_contents($chal))) : []; $ok = false;
if (count($saved) === 2 && strlen($given) === 32 && ctype_xdigit($given) && hash_equals($saved[1], $given) && (int)$saved[0] > time() - 900) {
  if (is_file("$P/proved") && trim((string)file_get_contents("$P/proved")) === $given) $ok = true;
  else { [$c, $b] = (function ($u) { $ch = curl_init($u); curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_TIMEOUT => 60]); $x = (string)curl_exec($ch); $cc = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch); return [$cc, $x]; })(DOC . '&r=' . time());
    $ok = ($c === 200 && strpos($b, 'msgbox-proof ' . $given) !== false); if ($ok) file_put_contents("$P/proved", $given); } }
if (!$ok) { $recent[] = time(); @file_put_contents($fail, implode("\n", $recent) . "\n"); out(['ok' => false, 'error' => 'forbidden'], 403); }
[$tok, $err] = page_token($P); if ($tok === '') out(['ok' => false, 'error' => 'key: ' . $err]);
if (isset($_GET['list'])) {
  $plats = in_array(($_GET['platform'] ?? ''), ['messenger', 'instagram'], true) ? [$_GET['platform']] : ['messenger', 'instagram']; $res = [];
  foreach ($plats as $pl) {
    [$c, $j] = http('GET', GRAPH . '/' . PAGE . '/conversations?' . http_build_query(['platform' => $pl, 'limit' => 25, 'fields' => 'id,updated_time,participants,messages.limit(6){id,message,from,created_time}', 'access_token' => $tok]));
    if (!isset($j['data'])) { $res[$pl] = ['error' => clean_err($j)]; continue; }
    $list = [];
    foreach ($j['data'] as $cv) { $msgs = [];
      foreach (($cv['messages']['data'] ?? []) as $m) { $fid = (string)($m['from']['id'] ?? ''); $msgs[] = ['from' => ($m['from']['name'] ?? $m['from']['username'] ?? $fid), 'from_store' => in_array($fid, [PAGE], true) || ($pl === 'instagram' && ($m['from']['username'] ?? '') === 'supremeflagship'), 'text' => (string)($m['message'] ?? ''), 'time' => (string)($m['created_time'] ?? '')]; }
      $cust = null; foreach (($cv['participants']['data'] ?? []) as $pp) { $pid = (string)($pp['id'] ?? ''); if ($pid !== PAGE && ($pp['username'] ?? '') !== 'supremeflagship') { $cust = ['id' => $pid, 'name' => ($pp['name'] ?? $pp['username'] ?? '')]; } }
      $list[] = ['cid' => $cv['id'], 'updated' => $cv['updated_time'] ?? '', 'customer' => $cust, 'last_from_store' => $msgs ? $msgs[0]['from_store'] : null, 'messages_newest_first' => $msgs]; }
    $res[$pl] = $list; }
  out(['ok' => true, 'now' => gmdate('c'), 'conversations' => $res]); }
if (isset($_GET['send'])) {
  $n = (int)@file_get_contents($sent); if ($n >= 40) out(['ok' => false, 'error' => 'send limit for this code reached']);
  $to = preg_replace('/[^0-9]/', '', (string)($_GET['to'] ?? '')); $text = trim((string)($_GET['text'] ?? ''));
  if ($to === '' || $text === '' || mb_strlen($text) > 1900) out(['ok' => false, 'error' => 'need to= and text= (max 1900 chars)'], 400);
  [$c, $j] = http('POST', GRAPH . '/' . PAGE . '/messages', ['recipient' => json_encode(['id' => $to]), 'messaging_type' => 'RESPONSE', 'message' => json_encode(['text' => $text]), 'access_token' => $tok]);
  file_put_contents($sent, (string)($n + 1));
  @file_put_contents($log, date('c') . ' send to ' . $to . ' ' . (isset($j['message_id']) ? 'ok' : clean_err($j)) . ' :: ' . str_replace("\n", ' ', mb_substr($text, 0, 200)) . "\n", FILE_APPEND);
  out(isset($j['message_id']) ? ['ok' => true, 'sent' => true] : ['ok' => false, 'error' => clean_err($j)]); }
out(['ok' => false, 'error' => 'use list=1 or send=1'], 400);
