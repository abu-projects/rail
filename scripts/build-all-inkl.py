"""Package an isolated Apache/PHP release without changing the Pages checkout."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
out = root / 'output'
out.mkdir(exist_ok=True)
with TemporaryDirectory() as tmp:
    work = Path(tmp)
    for folder in ('scripts', 'assets'):
        shutil.copytree(root / folder, work / folder, ignore=shutil.ignore_patterns('.DS_Store', '__pycache__'))
    for name in ('home.css', 'home.js', 'rail.svg', '_headers'):
        shutil.copy2(root / name, work / name)
    (work / 'functions').mkdir()
    subprocess.run([sys.executable, 'scripts/build-cloudflare.py'], cwd=work,
                   env={**os.environ, 'RAIL_HOSTING': 'all-inkl'}, check=True)
    site = work / 'dist'
    (site / '_headers').unlink()
    shutil.copytree(root / 'scripts/all-inkl', site, dirs_exist_ok=True)
    # Reuse the production branded email without executing the old transport.
    source = (root / 'functions/api/contact.js').read_text()
    html = source.split('return `<!doctype html>', 1)[1].split('`;', 1)[0]
    if set(re.findall(r'\$\{(.*?)\}', html)) != {'safeName','safeModel','safeMessage','safeEmail','replyUrl'}:
        raise ValueError('Check contact template variables')
    (site / 'enquiry.html').write_text('<!doctype html>' + html)
    link = next(line.strip()[6:] for line in (root / '_headers').read_text().splitlines() if line.strip().startswith('Link: '))
    with (site / '.htaccess').open('a') as f:
        f.write(f"\nHeader set Link '{link}'\n")
    for file in site.rglob('*'):
        if file.suffix in ('.html','.md','.js','.json') and re.search('Cloudflare Pages|Resend',file.read_text()):
            raise ValueError(f'Stale provider reference: {file}')
    print(shutil.make_archive(str(out / 'railcycles-all-inkl'), 'zip', site))
