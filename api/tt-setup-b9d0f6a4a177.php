<?php /* Owner-only page to paste the TikTok Events API key. The key is saved on the server and never shown again. */
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow'); header('Content-Type: text/html; charset=utf-8');
$P = dirname(__DIR__, 2) . '/private/tiktok'; if (!is_dir($P)) @mkdir($P, 0700, true);
$msg = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && is_file($P . '/token.txt')) { $msg = 'A key is already saved. To change it, ask Claude to reset it first.'; }
elseif ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $t = trim((string)($_POST['k'] ?? ''));
  if (strlen($t) >= 20 && strlen($t) <= 200 && preg_match('/^[A-Za-z0-9_\-\.]+$/', $t)) { file_put_contents($P . '/token.txt', $t, LOCK_EX); @chmod($P . '/token.txt', 0600); $msg = 'Saved. TikTok server tracking is now on. You can close this page.'; }
  else $msg = 'That does not look like a TikTok key. Please copy it again.';
}
if (isset($_GET['status'])) { header('Content-Type: application/json'); $lg = @file($P . '/events.log', FILE_IGNORE_NEW_LINES); echo json_encode(['key_saved' => is_file($P . '/token.txt'), 'last' => array_slice($lg ? $lg : [], -10)]); exit; }
$has = is_file($P . '/token.txt');
?><!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>TikTok key</title>
<body style="font-family:Arial,sans-serif;max-width:520px;margin:40px auto;padding:0 16px;color:#0b1f44">
<h2>SupremeFoam Flagship - TikTok server key</h2>
<p>Status: <b><?php echo $has ? 'a key is saved' : 'no key yet'; ?></b></p>
<?php if ($msg) echo '<p style="background:#e8f5e9;padding:10px;border-radius:8px">' . htmlspecialchars($msg) . '</p>'; ?>
<?php if (!$has): ?><form method="post"><p>Paste the TikTok Events API access token here:</p>
<input name="k" type="password" autocomplete="off" style="width:100%;padding:12px;font-size:16px;border:1px solid #99a;border-radius:8px">
<p><button style="padding:12px 22px;font-size:16px;background:#0c2f72;color:#fff;border:0;border-radius:8px">Save key</button></p></form><?php endif; ?>
<p style="color:#667;font-size:13px">The key is stored privately on the server and is never shown on this page.</p></body>
