<?php
declare(strict_types=1);
ini_set('display_errors', '0');
$path = explode('?', $_SERVER['REQUEST_URI'], 2)[0];
$method = $_SERVER['REQUEST_METHOD'];
header('Cache-Control: no-store');

function finish(int $status, mixed $data = null): never {
    http_response_code($status);
    if ($data !== null) {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    }
    exit;
}

function readRequest(int $limit, bool $contact): mixed {
    $failure = $contact ? ['ok'=>false] : null;
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
        header('Allow: POST');
        finish(405, $failure);
    }
    $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
    $host = strtolower($_SERVER['HTTP_HOST'] ?? '');
    if (($contact || $origin !== '') && (!in_array($host, ['railcycles.ch','www.railcycles.ch'], true)
        || $origin !== 'https://' . $host)) finish(403, $failure);
    if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') finish(415, $failure);
    $body = file_get_contents('php://input', false, null, 0, $limit + 1);
    if ($body === false || strlen($body) > $limit) finish(413, $failure);
    try {
        return json_decode($body, false, 32, JSON_THROW_ON_ERROR);
    } catch (JsonException) {
        if ($contact) finish(400, $failure);
        finish(200, ['jsonrpc'=>'2.0','id'=>null,'error'=>['code'=>-32700,'message'=>'Parse error']]);
    }
}

if ($path === '/api/contact') require __DIR__.'/contact.php';
if ($path === '/mcp') require __DIR__.'/mcp.php';
if (!in_array($method, ['GET','HEAD'], true)) {
    header('Allow: GET, HEAD');
    finish(405);
}
if ($path === '/api/catalog') {
    header('Access-Control-Allow-Origin: *');
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: public, max-age=300');
    readfile(__DIR__.'/agent/catalog.json');
    exit;
}

function quality(array $values, string $type, bool $wildcard = true): float {
    $q = $values[$type] ?? ($wildcard ? ($values['text/*'] ?? $values['*/*'] ?? 0) : 0);
    return is_numeric($q) && $q >= 0 && $q <= 1 ? (float)$q : 0;
}
$file = preg_replace('/\.html$/', '', $path);
if ($file === '/' || $file === '/en/') $file .= 'index';
if ($file === '/en') {
    header('Location: /en/', true, 301);
    exit;
}
if (!preg_match('~^/(en/)?[a-z-]+$~D', $file) || !is_file(__DIR__.'/agent/pages'.$file.'.md')) {
    http_response_code(404);
    header('X-Robots-Tag: noindex');
    readfile(__DIR__.'/404.html');
    exit;
}
$values = [];
foreach (explode(',', strtolower($_SERVER['HTTP_ACCEPT'] ?? '')) as $entry) {
    $parts = array_map('trim', explode(';', $entry));
    $type = array_shift($parts);
    $values[$type] = 1;
    foreach ($parts as $part) if (str_starts_with($part,'q=')) $values[$type] = substr($part,2);
}
header('Vary: Accept');
header('Cache-Control: public, max-age=0, must-revalidate');
$q = quality($values, 'text/markdown', false);
if ($q > 0 && $q >= quality($values, 'text/html')) {
    header('Content-Type: text/markdown; charset=utf-8');
    header('Content-Location: /agent/pages'.$file.'.md');
    readfile(__DIR__.'/agent/pages'.$file.'.md');
} else {
    header('Content-Type: text/html; charset=utf-8');
    readfile(__DIR__.$file.'.html');
}
