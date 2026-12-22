"""Exercise deployment ordering and wrong-directory protection without a live login."""
from ftplib import error_perm
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

deploy = runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/deploy-all-inkl.py'))

class Target(dict):
    def pwd(self): return '/'
    def mlsd(self): return [(name,{}) for name in self]
    def mkd(self,path): pass
    def size(self,path): return len(self.get(path,b''))
    def retrbinary(self,cmd,write):
        name = cmd.split(' ',1)[1]
        if name not in self: raise error_perm('550 absent')
        write(self[name])
    def storbinary(self,cmd,stream,blocksize): self[cmd.split(' ',1)[1]] = stream.read()
    def rename(self,source,target): self[target] = self.pop(source)

with ZipFile(BytesIO(),'w') as z:
    for name in ['index.html','en/index.html','contact.php','.htaccess','assets/logo.png']:
        z.writestr(name,name)
    for first in (True, False):
        other = Target({'index.html':b'other site',deploy['MARKER']:b'another project'})
        before = other.copy()
        try: deploy['publish'](other,z,first)
        except RuntimeError: pass
        else: raise AssertionError('unsafe target accepted')
        assert other == before
    try: deploy['publish'](Target({'index.htm':b'unknown'}),z,True)
    except RuntimeError: pass
    else: raise AssertionError('unknown index accepted')
    rail = Target()
    deploy['publish'](rail,z,True)
    assert list(rail)[-1] == 'index.html'
    rail['custom'] = b'preserve'
    rail['contact.php'] = b'broken.php!'
    deploy['publish'](rail,z)
    assert rail['custom'] == b'preserve' and rail['contact.php'] == b'contact.php'
print('Passed: deployment isolation, bootstrap, ordering, update')
