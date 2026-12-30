<?php
/* SupremeFoam Flagship TEAM BOX (30 Dec 2026): for the private team link only.
   Tablet:  POST {"t":<team code>,"do":"refresh"}            -> starts the "live stock" task (at most once in 2 minutes)
            POST {"t":<team code>,"do":"bill","bill":{...}}  -> keeps the bill made on the tablet, then starts the same task
            POST {"t":<team code>,"do":"check","id":<bill>}  -> is it in the showroom system? if not, starts the task again
   Task (proof like the other store boxes): GET ?challenge=1 -> CODE; add "# teambox-proof CODE" to the owner queue Google Doc; then within 15 minutes
            GET ?take=1&code=CODE                            -> bills waiting for the showroom system
            GET ?done=<id>:<rev>,...&code=CODE               -> marks them as entered
            POST ?stock=1&code=CODE  (body = locked stock)   -> puts the new locked stock file on the website
   The task address and key are pasted by the owner on the setup page, kept in <site>/private/team and never shown. Never KONEX. */
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow');
const TEAM = 'a428c4543d101b5eacb36048afdb8c88816805e38568d785867d32f5dd098c53'; // sha256 of the code in the private link
const DOC = 'https://docs.google.com/document/d/1gzsMITdV52NUJRaauiCqZJsJcMUR9tI5DBc8MQTl9V4/export?format=txt';
$SITE = getenv('TEAM_SITE') ?: dirname(__DIR__, 2); $P = $SITE . '/private/team'; $Q = "$P/bills"; if (!is_dir($Q)) @mkdir($Q, 0700, true);
function out(array $a, int $c = 200): void { http_response_code($c); echo json_encode($a, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit; }
function http(string $m, string $u, array $h = [], string $body = ''): array { $ch = curl_init($u); curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => $m === 'GET', CURLOPT_TIMEOUT => 25, CURLOPT_HTTPHEADER => $h]);
  if ($m === 'POST') { curl_setopt($ch, CURLOPT_POST, true); curl_setopt($ch, CURLOPT_POSTFIELDS, $body); }
  $b = (string)curl_exec($ch); $c = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch); return [$c, $b]; }
function wait_list(string $f, int $max): void { $r = is_file($f) ? array_filter(array_map('intval', file($f, FILE_IGNORE_NEW_LINES)), fn($t) => $t > time() - 600) : []; if (count($r) >= $max) out(['ok' => false, 'error' => 'wait'], 429); }
/* starts the task; one start covers everybody for 2 minutes */
function fire(string $P): string {
  $j = is_file("$P/fire.json") ? json_decode((string)file_get_contents("$P/fire.json"), true) : null; if (!is_array($j) || empty($j['url']) || empty($j['key'])) return 'off';
  $f = fopen("$P/last_fire", 'c+'); if (!$f || !flock($f, LOCK_EX)) return 'busy';
  if ((int)stream_get_contents($f) > time() - 120) { fclose($f); return 'running'; }
  [$c] = http('POST', $j['url'], ['Authorization: Bearer ' . $j['key'], 'anthropic-version: 2023-06-01', 'anthropic-beta: experimental-cc-routine-2026-04-01', 'Content-Type: application/json'], '{}');
  $ok = $c >= 200 && $c < 300; if ($ok) { ftruncate($f, 0); rewind($f); fwrite($f, (string)time()); } fclose($f);
  @file_put_contents("$P/team_box.log", date('c') . ' start ' . $c . "\n", FILE_APPEND); return $ok ? 'started' : 'failed'; }
function bills(string $Q): array { $L = []; foreach (glob("$Q/*.json") ?: [] as $f) { $b = json_decode((string)file_get_contents($f), true); if (is_array($b) && ($b['done'] ?? 0) < ($b['rev'] ?? 1)) $L[] = $b; } usort($L, fn($a, $b) => $a['at'] <=> $b['at']); return $L; }

if ($_SERVER['REQUEST_METHOD'] === 'POST' && !isset($_GET['stock'])) {   // the tablet
  wait_list("$P/fail", 20); $in = (string)file_get_contents('php://input', false, null, 0, 60001); $r = strlen($in) <= 60000 ? json_decode($in, true) : null;
  if (!is_array($r) || !is_string($r['t'] ?? null) || !hash_equals(TEAM, hash('sha256', $r['t']))) { @file_put_contents("$P/fail", time() . "\n", FILE_APPEND); out(['ok' => false, 'error' => 'forbidden'], 403); }
  if (($r['do'] ?? '') === 'refresh') { $s = fire($P); out(['ok' => in_array($s, ['started', 'running'], true), 'error' => $s]); }
  if (($r['do'] ?? '') === 'bill') {
    if (!is_file("$P/fire.json")) out(['ok' => false, 'error' => 'off']);
    $b = $r['bill'] ?? null; if (!is_array($b) || !preg_match('/^[0-9a-f]{16}$/', (string)($b['id'] ?? '')) || !preg_match('/^T-\d{4}-\d{6}$/', (string)($b['no'] ?? '')) || !is_array($b['lines'] ?? null) || !$b['lines'] || count($b['lines']) > 60) out(['ok' => false, 'error' => 'bill'], 400);
    $f = "$Q/{$b['id']}.json"; $old = is_file($f) ? json_decode((string)file_get_contents($f), true) : null; $b['rev'] = max(1, (int)($b['rev'] ?? 1)); $b['done'] = (int)($old['done'] ?? 0); $b['at'] = (int)($old['at'] ?? time());
    if ($old && (int)$old['rev'] > $b['rev']) out(['ok' => true]);
    if (count(glob("$Q/*.json") ?: []) > 5000) out(['ok' => false, 'error' => 'full'], 507);
    if (file_put_contents("$f.tmp", json_encode($b, JSON_UNESCAPED_UNICODE), LOCK_EX) === false || !rename("$f.tmp", $f)) out(['ok' => false, 'error' => 'save'], 500); @chmod($f, 0600);
    out(['ok' => true, 'start' => fire($P)]); }
  if (($r['do'] ?? '') === 'check') {   // has the bill reached the showroom system? if one is still waiting, start the task again
    $i = (string)($r['id'] ?? ''); $f = "$Q/$i.json"; if (!preg_match('/^[0-9a-f]{16}$/', $i) || !is_file($f)) out(['ok' => false, 'error' => 'bill'], 400);
    $b = json_decode((string)file_get_contents($f), true); $d = (int)($b['done'] ?? 0) >= (int)($b['rev'] ?? 1); out(['ok' => true, 'done' => $d, 'start' => $d ? '' : fire($P)]); }
  out(['ok' => false, 'error' => 'use refresh, bill or check'], 400); }

if (isset($_GET['status'])) out(['ok' => true, 'ready' => is_file("$P/fire.json")]);
wait_list("$P/fail2", 10); $CH = "$P/ch"; if (!is_dir($CH)) @mkdir($CH, 0700, true);   // several runs may overlap: each has its own code
if (isset($_GET['challenge'])) { foreach (glob("$CH/*") ?: [] as $x) if ((int)@filemtime($x) < time() - 900) @unlink($x); if (count(glob("$CH/*") ?: []) > 40) out(['ok' => false, 'error' => 'wait'], 429);
  $n = bin2hex(random_bytes(16)); file_put_contents("$CH/$n", '0', LOCK_EX); header('Content-Type: text/plain; charset=utf-8'); echo 'CODE ' . $n; exit; }
$given = (string)($_GET['code'] ?? ''); $ok = false;
if (preg_match('/^[0-9a-f]{32}$/', $given) && is_file("$CH/$given") && (int)filemtime("$CH/$given") > time() - 900) {
  if (trim((string)file_get_contents("$CH/$given")) === '1') $ok = true;
  else { [$c, $t] = http('GET', (getenv('TEAM_DOC') ?: DOC . '&r=' . time())); $ok = $c === 200 && strpos($t, 'teambox-proof ' . $given) !== false; if ($ok) file_put_contents("$CH/$given", '1', LOCK_EX); } }
if (!$ok) { @file_put_contents("$P/fail2", time() . "\n", FILE_APPEND); out(['ok' => false, 'error' => 'forbidden'], 403); }

if (isset($_GET['take'])) out(['ok' => true, 'bills' => bills($Q)]);
if (isset($_GET['done'])) { $n = 0; foreach (explode(',', (string)$_GET['done']) as $x) { if (!preg_match('/^([0-9a-f]{16}):(\d{1,4})$/', $x, $m) || !is_file("$Q/$m[1].json")) continue; $b = json_decode((string)file_get_contents("$Q/$m[1].json"), true); $b['done'] = max((int)$b['done'], (int)$m[2]); file_put_contents("$Q/$m[1].json", json_encode($b, JSON_UNESCAPED_UNICODE), LOCK_EX); $n++; } out(['ok' => true, 'marked' => $n]); }
if (isset($_GET['stock']) && $_SERVER['REQUEST_METHOD'] === 'POST') { $in = (string)file_get_contents('php://input', false, null, 0, 400001); $j = json_decode($in, true); $f = dirname(__DIR__) . '/assets/team-stock.json';
  if (strlen($in) > 400000 || !is_array($j) || ($j['v'] ?? 0) !== 1 || strlen((string)base64_decode((string)($j['iv'] ?? ''), true)) !== 12 || strlen((string)base64_decode((string)($j['d'] ?? ''), true)) < 2000 || count($j) !== 3) out(['ok' => false, 'error' => 'not a locked stock file'], 400);
  if (file_put_contents("$f.tmp", json_encode($j), LOCK_EX) === false || !rename("$f.tmp", $f)) out(['ok' => false, 'error' => 'save'], 500); @chmod($f, 0644); out(['ok' => true, 'saved' => strlen($in)]); }
out(['ok' => false, 'error' => 'use take, done or stock'], 400);
