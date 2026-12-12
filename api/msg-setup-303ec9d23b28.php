<?php /* Owner-only page to paste the store's Meta key for the MESSAGE BOX. Saved on the server, never shown again. Store page only. */
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow'); header('Content-Type: text/html; charset=utf-8');
$P = dirname(__DIR__, 2) . '/private/msgbox'; if (!is_dir($P)) @mkdir($P, 0700, true);
$msg = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $t = trim((string)($_POST['k'] ?? ''));
  if (strlen($t) >= 40 && strlen($t) <= 600 && preg_match('/^[A-Za-z0-9_\-\.]+$/', $t)) {
    file_put_contents($P . '/meta.key', $t, LOCK_EX); @chmod($P . '/meta.key', 0600);
    $ch = curl_init('https://' . $_SERVER['HTTP_HOST'] . '/api/msg_box.php?status=1'); curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60]); $r = json_decode((string)curl_exec($ch), true); curl_close($ch);
    if (($r['messenger'] ?? '') === 'working') $msg = 'Saved. Messages are working (Messenger: ' . $r['messenger'] . ', Instagram: ' . ($r['instagram'] ?? '?') . '). You can close this page.';
    else $msg = 'Saved, but Meta says: ' . htmlspecialchars((string)($r['error'] ?? ($r['messenger'] ?? 'unknown'))) . '. Tell Claude this sentence.';
  } else $msg = 'That does not look like a Meta key. Please copy it again.';
}
$has = is_file($P . '/meta.key');
?><!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>Store message key</title>
<body style="font-family:Arial,sans-serif;max-width:560px;margin:40px auto;padding:0 16px;color:#0b1f44">
<h2>SupremeFoam Flagship - message key</h2>
<p>Status: <b><?php echo $has ? 'a key is saved' : 'no key yet'; ?></b></p>
<?php if ($msg) echo '<p style="background:#eef4ff;padding:12px;border-radius:8px"><b>' . $msg . '</b></p>'; ?>
<form method="post"><p>Paste the new Meta key here:</p>
<textarea name="k" rows="5" style="width:100%;font-size:14px" autocomplete="off"></textarea>
<p><button style="background:#0b1f44;color:#fff;border:0;padding:12px 22px;border-radius:8px;font-size:16px">Save key</button></p></form>
<p style="color:#666;font-size:13px">The key is kept on the server and is never shown again.</p></body>
