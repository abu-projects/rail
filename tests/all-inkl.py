"""Exercise the built ZIP on loopback Apache + PHP-FPM with a fake local MTA."""
from pathlib import Path
import json, os, socket, subprocess, tempfile, time, zipfile
from http.client import HTTPConnection
from email import message_from_bytes
from email.policy import default

root = Path(__file__).resolve().parents[1]
def port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        return sock.getsockname()[1]

def start(command, listen):
    proc = subprocess.Popen(command, start_new_session=True)
    for _ in range(100):
        if proc.poll() is not None:
            raise RuntimeError(f'{command[0]} failed to start')
        try:
            socket.create_connection(('127.0.0.1',listen),.1).close()
            return proc
        except OSError:
            time.sleep(.05)
    proc.terminate()
    raise TimeoutError(command[0])

with tempfile.TemporaryDirectory() as temp:
    tmp = Path(temp)
    site = tmp/'www'
    with zipfile.ZipFile(root/'output/railcycles-all-inkl.zip') as release:
        release.extractall(site)
    web, fpm = port(), port()
    mac = Path('/usr/libexec/apache2').exists()
    modules = '/usr/libexec/apache2' if mac else '/usr/lib/apache2/modules'
    names = 'mpm_prefork authz_core dir mime rewrite headers proxy proxy_fcgi'.split()
    if mac: names += ['unixd','log_config']
    apache = tmp/'apache.conf'
    apache.write_text('\n'.join(f'LoadModule {mod}_module {modules}/mod_{mod}.so' for mod in names) + f"""
ServerRoot "{tmp}"
DefaultRuntimeDir "{tmp}"
ServerName localhost
UseCanonicalPhysicalPort On
Listen 127.0.0.1:{web}
PidFile "{tmp}/httpd.pid"
ErrorLog /dev/stderr
TypesConfig {'/etc/apache2/mime.types' if mac else '/etc/mime.types'}
DocumentRoot "{site}"
<Directory "{site}">
Options FollowSymLinks
AllowOverride All
Require all granted
</Directory>
<FilesMatch "\\.php$">
SetHandler "proxy:fcgi://127.0.0.1:{fpm}"
</FilesMatch>
""")
    mail = tmp/'mail'
    fake = tmp/'sendmail'
    fake.write_text(f'#!/bin/sh\ntest ! -e "{tmp}/fail" || exit 1\ncat > "{mail}"\n')
    fake.chmod(0o700)
    config = tmp/'fpm.conf'
    config.write_text(f"""[global]
error_log = /dev/stderr
[rail]
listen = 127.0.0.1:{fpm}
pm = static
pm.max_children = 1
php_admin_value[sendmail_path] = {fake}
php_admin_value[sys_temp_dir] = {tmp}
""")
    php = start([os.getenv('PHP_FPM','php-fpm'),'-F','-y',str(config)],fpm)
    try:
        server = start(['httpd' if mac else 'apache2','-f',str(apache),'-DFOREGROUND'],web)
        def request(path, status=200, payload=None, **headers):
            conn = HTTPConnection('127.0.0.1',web,timeout=5)
            h = {'Host':'railcycles.ch','Origin':'https://railcycles.ch','Content-Type':'application/json',**headers}
            conn.request('GET' if payload is None else 'POST',path,None if payload is None else json.dumps(payload),h)
            res = conn.getresponse()
            data = res.read()
            conn.close()
            assert res.status == status, (path, res.status, data[:120])
            return data
        catalog = json.loads(request('/api/catalog'))
        for page in catalog['pages']:
            path = page['url'].split('.ch')[1]
            html = request(path)
            assert html.startswith(b'<!doctype html>') and b'Cloudflare Pages' not in html
            assert request(path,Accept='text/html,text/markdown;q=0.2') == html
            assert request(path,Accept='text/markdown') == request(page['markdown'].split('.ch')[1])
        assert b'<html' in request('/en/contact.html')
        assert b'noindex' in request('/404.html')
        request('/missing',404)
        request('/en/broken-page',404)
        request('/.well-known/api-catalog')
        request('/rail.php',404)
        request('/enquiry.html',404)
        rpc = dict(jsonrpc='2.0',id=1,method='tools/call',params={'name':'get_rail_catalog'})
        assert json.loads(json.loads(request('/mcp',200,rpc))['result']['content'][0]['text']) == catalog
        form = dict(name='A <B>',email='visitor@example.org',model='lopper',message='Hallo & مرحبا')
        contact = '/api/contact'
        request(contact,405)
        request(contact,403,form,Origin='https://other.example')
        request(contact,400,dict(form,email='x@example.org\r\nBcc: test@example.org'))
        request(contact,400,dict(form,model='invalid'))
        request(contact,413,dict(form,message='a'*16100))
        request(contact,200,dict(form,website='robot'))
        assert not mail.exists()
        assert json.loads(request(contact,200,form)) == {'ok':True}
        msg = message_from_bytes(mail.read_bytes(),policy=default)
        assert msg['To'] == 'tech@railcycles.ch' and msg['Reply-To'] == form['email']
        assert msg['Cc'] is None and msg['Bcc'] is None
        assert form['message'] in msg.get_body(('plain',)).get_content()
        assert 'A &lt;B&gt;' in msg.get_body(('html',)).get_content()
        (tmp/'fail').touch()
        for _ in range(4): request(contact,502,form)
        request(contact,429,form)
        print('Passed: bilingual pages, Markdown, API, MCP, errors, direct mail, abuse controls')
    finally:
        for child in [locals().get('server'),php]:
            if child:
                child.terminate()
                child.wait(timeout=5)
