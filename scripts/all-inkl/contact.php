<?php
declare(strict_types=1);
$data = readRequest(16000, true);
$failure = ['ok'=>false];
if (!is_object($data)) finish(400, $failure);
if (!empty($data->website)) finish(200, ['ok'=>true]);
if (!property_exists($data, 'model')) $data->model = '';
foreach (['name'=>100,'email'=>254,'message'=>3000,'model'=>60] as $field=>$limit) {
    $value = $data->$field ?? null;
    if (!is_string($value) || str_contains($value, "\0") || mb_strlen($value, 'UTF-8') > $limit) finish(400, $failure);
}
$name = trim($data->name);
$email = $data->email;
$message = trim($data->message);
$models = [''=>'General enquiry'];
foreach (json_decode(file_get_contents(__DIR__.'/agent/catalog.json'))->models as $bike) {
    $models[$bike->id] = $bike->name;
}
if ($name === '' || $message === '' || preg_match('/[\r\n]/', $data->name)
    || !filter_var($email, FILTER_VALIDATE_EMAIL) || preg_match('/[\r\n]/', $email)
    || !isset($models[$data->model])) finish(400, $failure);

// Limit accepted requests without storing visitor details or trusting forwarded headers.
$key = hash('sha256', __DIR__ . ':' . ($_SERVER['REMOTE_ADDR'] ?? ''));
$lock = fopen(sys_get_temp_dir().'/rail-'.$key, 'c+');
if (!$lock || !flock($lock, LOCK_EX)) finish(503, $failure);
$times = array_filter(explode(',', stream_get_contents($lock)), fn($t) => (int)$t > time()-600);
if (count($times) >= 5) finish(429, $failure);
$times[] = time();
rewind($lock);
ftruncate($lock, 0);
fwrite($lock, implode(',', $times));
fclose($lock);

$model = $models[$data->model];
$escape = static fn($value) => htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
$template = file_get_contents(__DIR__.'/enquiry.html');
if (!$template || !function_exists('mail')) finish(503, $failure);
$html = strtr($template, [
    '${safeName}'=>$escape($name), '${safeEmail}'=>$escape($email),
    '${safeModel}'=>$escape($data->model === '' ? 'Allgemeine Anfrage' : $model),
    '${safeMessage}'=>nl2br($escape($message), false), '${replyUrl}'=>'mailto:'.rawurlencode($email),
]);
$text = "Name: $name\nEmail: $email\nModel: $model\n\n$message";
$boundary = 'rail-'.bin2hex(random_bytes(16));
$body = '';
foreach (['text/plain'=>$text,'text/html'=>$html] as $type=>$content) {
    $body .= "--$boundary\r\nContent-Type: $type; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
        . chunk_split(base64_encode($content));
}
$body .= "--$boundary--\r\n";
$headers = ['From'=>'RAIL Cycles <tech@railcycles.ch>', 'Reply-To'=>$email, 'MIME-Version'=>'1.0',
    'Content-Type'=>'multipart/alternative; boundary="'.$boundary.'"'];
$sent = mail('tech@railcycles.ch', 'RAIL website enquiry: '.$model, $body, $headers, '-ftech@railcycles.ch');
finish($sent ? 200 : 502, ['ok'=>$sent]);
