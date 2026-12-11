<?php /* Flagship TikTok Events API relay (server-side copy of pixel events). Store pixel only. Added 12 Dec 2026. */
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow');
$PIXEL = 'DCE3EBRC77U22OPTEE90';
$P = dirname(__DIR__, 2) . '/private/tiktok';
function done($c = 204) { http_response_code($c); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') done(405);
$tok = trim((string)@file_get_contents($P . '/token.txt'));
if ($tok === '') done(204);
$ip = (string)($_SERVER['HTTP_CF_CONNECTING_IP'] ?? $_SERVER['REMOTE_ADDR'] ?? '');
/* simple limit: 30 events per IP per 10 minutes */
$rl = $P . '/rl'; if (!is_dir($rl)) @mkdir($rl, 0700, true);
$f = $rl . '/' . md5($ip); $ts = is_file($f) ? array_filter(array_map('intval', file($f, FILE_IGNORE_NEW_LINES)), function ($t) { return $t > time() - 600; }) : [];
if (count($ts) >= 30) done(204); $ts[] = time(); @file_put_contents($f, implode("\n", $ts));
$in = json_decode((string)file_get_contents('php://input'), true);
if (!is_array($in)) done(400);
$ev = (string)($in['e'] ?? '');
if (!in_array($ev, ['Contact', 'SubmitForm', 'PlaceAnOrder', 'ViewContent'], true)) done(400);
$id = preg_replace('/[^A-Za-z0-9_\-]/', '', (string)($in['id'] ?? ''));
$url = (string)($in['url'] ?? ''); $pu = parse_url($url);
if (!$pu || !in_array(($pu['host'] ?? ''), ['supremeflagship.com', 'www.supremeflagship.com'], true)) done(400);
$user = ['ip' => $ip, 'user_agent' => substr((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 400)];
$ttclid = preg_replace('/[^A-Za-z0-9_\-\.]/', '', (string)($in['ttclid'] ?? '')); if ($ttclid !== '') $user['ttclid'] = substr($ttclid, 0, 200);
$ttp = preg_replace('/[^A-Za-z0-9_\-\.]/', '', (string)($in['ttp'] ?? '')); if ($ttp !== '') $user['ttp'] = substr($ttp, 0, 200);
$d = ['event' => $ev, 'event_time' => time(), 'user' => $user, 'page' => ['url' => substr($url, 0, 500)]];
if ($id !== '') $d['event_id'] = substr($id, 0, 80);
$cn = substr(strip_tags((string)($in['name'] ?? '')), 0, 100); if ($cn !== '') $d['properties'] = ['content_name' => $cn];
$body = json_encode(['event_source' => 'web', 'event_source_id' => $PIXEL, 'data' => [$d]], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
$ch = curl_init('https://business-api.tiktok.com/open_api/v1.3/event/track/');
curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_HTTPHEADER => ['Access-Token: ' . $tok, 'Content-Type: application/json']]);
$r = (string)curl_exec($ch); $c = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch);
$j = json_decode($r, true);
@file_put_contents($P . '/events.log', date('c') . ' ' . $ev . ' ' . $c . ' ' . (is_array($j) ? ($j['code'] ?? '') . ' ' . ($j['message'] ?? '') : '') . "\n", FILE_APPEND | LOCK_EX);
done(204);
