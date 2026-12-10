<?php
// Painel simples para ver e baixar os pedidos. Protegido por senha (config fora da pasta pública).
session_start();
$cfg = require __DIR__ . '/_privado/config-verdenorte.php';
if (isset($_GET['sair'])) { session_destroy(); header('Location: painel.php'); exit; }
if (!empty($_POST['senha'])) {
  if (password_verify($_POST['senha'], $cfg['painel_hash'])) { session_regenerate_id(true); $_SESSION['ok'] = 1; }
  else { sleep(2); $erro = 'Senha incorreta.'; }
}
if (empty($_SESSION['ok'])) { ?>
<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Painel | Verde Norte</title>
<body style="font-family:system-ui;background:#fffaf1;display:grid;place-items:center;min-height:100vh">
<form method="post" style="background:#fff;padding:28px;border-radius:18px;box-shadow:0 10px 30px #0001;min-width:280px">
<h2 style="color:#1e4d36;margin:0 0 14px">Pedidos de orçamento</h2>
<?php if (!empty($erro)) echo "<p style='color:#b00'>$erro</p>"; ?>
<input type="password" name="senha" placeholder="Senha" required style="width:100%;padding:10px;border:1px solid #ccc;border-radius:10px">
<button style="margin-top:12px;width:100%;padding:10px;border:0;border-radius:999px;background:#3a8f5c;color:#fff;font-weight:600">Entrar</button>
</form></body></html>
<?php exit; }

$pdo = new PDO("mysql:host=127.0.0.1;port=3306;dbname={$cfg['db_name']};charset=utf8mb4", $cfg['db_user'], $cfg['db_pass'], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
if (isset($_POST['id'], $_POST['status'])) {
  $pdo->prepare("UPDATE pedidos SET status=? WHERE id=?")->execute([in_array($_POST['status'],['novo','em contato','fechado','descartado'])?$_POST['status']:'novo', (int)$_POST['id']]);
}
try { $rows = $pdo->query("SELECT * FROM pedidos ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC); } catch (Throwable $e) { $rows = []; }
if (isset($_GET['csv'])) {
  header('Content-Type: text/csv; charset=utf-8'); header('Content-Disposition: attachment; filename="pedidos-verdenorte.csv"');
  $o = fopen('php://output', 'w'); fwrite($o, "\xEF\xBB\xBF");
  if ($rows) { fputcsv($o, array_keys($rows[0]), ';'); foreach ($rows as $r) fputcsv($o, $r, ';'); }
  exit;
}
function h($s){return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');}
?>
<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Painel | Verde Norte</title>
<style>body{font-family:system-ui;background:#fffaf1;color:#24342b;margin:0;padding:24px}h1{color:#1e4d36}table{border-collapse:collapse;width:100%;background:#fff;border-radius:12px;overflow:hidden;font-size:.9rem}th,td{padding:10px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}th{background:#e6f4e9}a.b{display:inline-block;padding:8px 16px;border-radius:999px;background:#3a8f5c;color:#fff;text-decoration:none;margin-right:8px}</style>
<h1>Pedidos de orçamento (<?= count($rows) ?>)</h1>
<p><a class="b" href="?csv=1">Baixar planilha (CSV)</a><a class="b" style="background:#888" href="?sair=1">Sair</a></p>
<div style="overflow-x:auto"><table><tr><th>Data</th><th>Nome</th><th>Contato</th><th>Município</th><th>Serviço</th><th>Área</th><th>Mensagem</th><th>Status</th></tr>
<?php foreach ($rows as $r): $tel = preg_replace('/\D/','',$r['telefone']); if (strlen($tel) <= 11) $tel = '55'.$tel; ?>
<tr><td><?= h(date('d/m/Y H:i', strtotime($r['criado_em']))) ?></td><td><?= h($r['nome']) ?></td>
<td><a href="https://wa.me/<?= h($tel) ?>" target="_blank"><?= h($r['telefone']) ?></a><br><?= h($r['email']) ?></td>
<td><?= h($r['municipio']) ?></td><td><?= h($r['servico']) ?></td><td><?= h($r['area_ha']) ?></td><td><?= nl2br(h($r['mensagem'])) ?></td>
<td><form method="post"><input type="hidden" name="id" value="<?= (int)$r['id'] ?>"><select name="status" onchange="this.form.submit()">
<?php foreach (['novo','em contato','fechado','descartado'] as $st) echo '<option'.($st===$r['status']?' selected':'').'>'.$st.'</option>'; ?>
</select></form></td></tr>
<?php endforeach; ?></table></div>
