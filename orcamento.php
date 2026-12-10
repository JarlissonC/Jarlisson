<?php
// Recebe o pedido de orçamento, grava no MySQL e avisa por e-mail.
header('Content-Type: application/json; charset=utf-8');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }

$cfg = require __DIR__ . '/_privado/config-verdenorte.php';

function campo($k, $max = 200) { return mb_substr(trim((string)($_POST[$k] ?? '')), 0, $max); }

// Robô: campo escondido preenchido = descarta em silêncio
if (campo('site') !== '') { echo '{"ok":true}'; exit; }

$d = [
  'nome'      => campo('nome', 120),
  'telefone'  => preg_replace('/[^0-9+() -]/', '', campo('telefone', 30)),
  'email'     => campo('email', 160),
  'municipio' => campo('municipio', 120),
  'servico'   => campo('servico', 80),
  'area_ha'   => campo('area_ha', 30),
  'mensagem'  => campo('mensagem', 2000),
  'consent'   => isset($_POST['consentimento']) ? 1 : 0,
];
$erros = [];
if (mb_strlen($d['nome']) < 2) $erros[] = 'nome';
if (strlen(preg_replace('/\D/', '', $d['telefone'])) < 10) $erros[] = 'telefone';
if ($d['email'] !== '' && !filter_var($d['email'], FILTER_VALIDATE_EMAIL)) $erros[] = 'email';
if (!$d['consent']) $erros[] = 'consentimento';
if ($erros) { http_response_code(422); echo json_encode(['ok'=>false,'erros'=>$erros]); exit; }

$ip = $_SERVER['REMOTE_ADDR'] ?? '';
try {
  $pdo = new PDO("mysql:host=127.0.0.1;port=3306;dbname={$cfg['db_name']};charset=utf8mb4", $cfg['db_user'], $cfg['db_pass'],
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
  $pdo->exec("CREATE TABLE IF NOT EXISTS pedidos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    criado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nome VARCHAR(120) NOT NULL, telefone VARCHAR(30) NOT NULL, email VARCHAR(160),
    municipio VARCHAR(120), servico VARCHAR(80), area_ha VARCHAR(30), mensagem TEXT,
    consentimento TINYINT(1) NOT NULL, ip VARCHAR(45), status VARCHAR(20) NOT NULL DEFAULT 'novo'
  ) CHARACTER SET utf8mb4");
  // Limite simples: no máximo 5 pedidos por IP por hora
  $q = $pdo->prepare("SELECT COUNT(*) FROM pedidos WHERE ip=? AND criado_em > NOW() - INTERVAL 1 HOUR");
  $q->execute([$ip]);
  if ($q->fetchColumn() >= 5) { http_response_code(429); echo '{"ok":false,"erros":["limite"]}'; exit; }
  $s = $pdo->prepare("INSERT INTO pedidos (nome,telefone,email,municipio,servico,area_ha,mensagem,consentimento,ip) VALUES (?,?,?,?,?,?,?,?,?)");
  $s->execute([$d['nome'],$d['telefone'],$d['email'],$d['municipio'],$d['servico'],$d['area_ha'],$d['mensagem'],$d['consent'],$ip]);
} catch (Throwable $e) {
  error_log('verdenorte orcamento: ' . $e->getMessage());
  http_response_code(500); echo '{"ok":false,"erros":["servidor"]}'; exit;
}

// Aviso por e-mail (não bloqueia o cadastro se falhar)
$corpo = "Novo pedido de orçamento pelo site\n\n"
  . "Nome: {$d['nome']}\nTelefone/WhatsApp: {$d['telefone']}\nE-mail: {$d['email']}\n"
  . "Município: {$d['municipio']}\nServiço: {$d['servico']}\nÁrea (ha): {$d['area_ha']}\n\nMensagem:\n{$d['mensagem']}\n";
$cab = "From: Site Verde Norte <{$cfg['mail_from']}>\r\nContent-Type: text/plain; charset=UTF-8\r\n";
if ($d['email'] !== '') $cab .= "Reply-To: {$d['email']}\r\n";
@mail($cfg['mail_to'], '=?UTF-8?B?' . base64_encode('Novo pedido de orçamento: ' . $d['servico']) . '?=', $corpo, $cab);

echo '{"ok":true}';
