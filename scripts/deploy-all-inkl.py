"""Publish a verified release to a directory-scoped, explicit FTPS login."""
from ftplib import FTP, FTP_TLS, error_perm
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
import os
import ssl
import zipfile

MARKER = '.railcycles-deployment'
IDENTITY = b'abu-projects/rail:railcycles.ch\n'

class DeploymentFTP(FTP_TLS):
    # Some FTPS servers require the data connection to reuse the control session.
    def ntransfercmd(self, cmd, rest=None):
        conn, size = FTP.ntransfercmd(self, cmd, rest)
        if not self._prot_p:
            conn.close()
            raise RuntimeError('Encrypted data connection required')
        return self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session), size


def read(ftp, path):
    data = BytesIO()
    ftp.retrbinary('RETR ' + path, data.write)
    return data.getvalue()

def put(ftp, path, content):
    staging = str(PurePosixPath(path).with_name('.rail-upload-' + PurePosixPath(path).name))
    ftp.storbinary('STOR ' + staging, BytesIO(content), blocksize=65536)
    if read(ftp, staging) != content:
        raise RuntimeError('FTPS verification failed: ' + path)
    ftp.rename(staging, path)

def publish(ftp, release, initialize=False):
    if ftp.pwd() != '/':
        raise RuntimeError('Expected a dedicated FTP root')
    if initialize:
        # Keep the original KAS index.htm untouched. Only accept the inspected file.
        existing = {name for name, _ in ftp.mlsd()} - {'.', '..'}
        if existing:
            if existing != {'index.htm'} or 'index.htm' in release.namelist():
                raise RuntimeError('Refusing to initialize a populated root')
            if sha256(read(ftp, 'index.htm')).hexdigest() != '53554e7d7cea99a43cd852c599a2c158e7444e12203e2f6e2a567bb1cec9293c':
                raise RuntimeError('Unexpected KAS index file')
        put(ftp, MARKER, IDENTITY)
    if read(ftp, MARKER) != IDENTITY:
        raise RuntimeError('Wrong deployment directory')
    dirs = set()
    paths = [x for x in release.namelist() if not x.endswith('/')]
    for name in paths:
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or '\r' in name or '\n' in name or name == MARKER:
            raise ValueError(name)
    def priority(name):
        if name == 'index.html': return 4
        if name.endswith('.html'): return 3
        if name == '.htaccess': return 2
        return 0 if name.startswith('assets/') else 1
    for name in sorted(paths, key=priority):
        for parent in reversed(PurePosixPath(name).parents):
            folder = str(parent)
            if folder == '.' or folder in dirs: continue
            try:
                ftp.mkd(folder)
            except error_perm:
                ftp.cwd('/' + folder)
                ftp.cwd('/')
            dirs.add(folder)
        content = release.read(name)
        # Preserve files outside the release and skip identical assets.
        try:
            if ftp.size(name) == len(content) and read(ftp, name) == content: continue
        except error_perm as exc:
            if not str(exc).startswith('550'): raise
        put(ftp, name, content)
    for name in ('index.html','en/index.html','.htaccess','contact.php'):
        if read(ftp, name) != release.read(name):
            raise RuntimeError('Verification failed: ' + name)
    print(f'Verified release with {len(paths)} files')

if __name__ == '__main__':
    host = os.environ['ALL_INKL_FTP_HOST']
    if not host.endswith('.kasserver.com') or '/' in host:
        raise ValueError('Expected an ALL-INKL host')
    with DeploymentFTP(context=ssl.create_default_context(), timeout=40) as ftp:
        ftp.connect(host, 21)
        ftp.login(os.environ['ALL_INKL_FTP_USER'], os.environ['ALL_INKL_FTP_PASSWORD'])
        ftp.prot_p()
        ftp.voidcmd('TYPE I')
        with zipfile.ZipFile(Path(__file__).resolve().parents[1]/'output/railcycles-all-inkl.zip') as release:
            publish(ftp, release, os.getenv('RAIL_INITIALIZE') == 'yes')
