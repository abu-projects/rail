<?php
declare(strict_types=1);
$versions = ['2025-11-25','2025-06-18','2025-03-26'];
$request = readRequest(8192, false);
if (isset($_SERVER['HTTP_MCP_PROTOCOL_VERSION']) && !in_array($_SERVER['HTTP_MCP_PROTOCOL_VERSION'], $versions, true)) finish(400);
function rpcError(int $code, string $message, mixed $id = null): never {
    finish(200, ['jsonrpc'=>'2.0','id'=>$id,'error'=>compact('code','message')]);
}
if (!is_object($request) || ($request->jsonrpc ?? '') !== '2.0' || !is_string($request->method ?? null)) {
    rpcError(-32600, 'Invalid request');
}
if (!property_exists($request, 'id')) finish(202);
$id = $request->id;
$params = $request->params ?? null;
$tool = ['name'=>'get_rail_catalog',
    'description'=>'Read the public RAIL bicycle models, specifications, CHF frame guide prices and bilingual page links. No enquiries or orders are submitted.',
    'inputSchema'=>['type'=>'object','properties'=>(object)[],'additionalProperties'=>false],
    'annotations'=>['readOnlyHint'=>true,'destructiveHint'=>false,'idempotentHint'=>true,'openWorldHint'=>false]];
switch ($request->method) {
    case 'initialize':
        $result = ['protocolVersion'=>in_array($params->protocolVersion ?? '', $versions, true) ? $params->protocolVersion : $versions[0],
            'capabilities'=>['tools'=>(object)[]], 'serverInfo'=>['name'=>'ch.railcycles/catalog','version'=>'1.0.0'],
            'instructions'=>'Public read-only bicycle information. Guide prices are not binding quotes. Contact Sam for custom geometry, availability and final pricing.'];
        break;
    case 'ping': $result = (object)[]; break;
    case 'tools/list': $result = ['tools'=>[$tool]]; break;
    case 'tools/call':
        if (($params->name ?? '') !== $tool['name']) rpcError(-32602,'Unknown tool',$id);
        if (property_exists($params,'arguments') && (!is_object($params->arguments) || (array)$params->arguments)) {
            rpcError(-32602,'This tool takes no arguments',$id);
        }
        $result = ['content'=>[['type'=>'text','text'=>file_get_contents(__DIR__.'/agent/catalog.json')]]];
        break;
    default: rpcError(-32601, 'Method not found', $id);
}
finish(200, ['jsonrpc'=>'2.0','id'=>$id,'result'=>$result]);
