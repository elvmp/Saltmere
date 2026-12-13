"""Make an offline inn package. Run npm ci in experiments/inn first.
Place the verified v24.24.0 win-x64 and linux-x64 Node binaries in build/Inn-runtime
as node.exe and node, alongside LICENSE.txt from the Linux distribution.
"""
from pathlib import Path
import hashlib
import zipfile
import sys

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT/'experiments'/'inn'
NODE = ROOT/'build'/'Inn-runtime'
FILES = [
    'server/index.js', 'server/world.js', 'server/voice.js', 'public/index.html',
    'public/style.css', 'public/app.js', 'public/inn.png', 'package.json',
    'package-lock.json', 'README.md', 'open-inn.sh', 'Open Inn.cmd', 'test/server.test.js'
]
HASHES = {
    'node': '33a44002e9325102d5c6b62ded489d780fa5de598991538bc3c83187718ce48f',
    'node.exe': '48d1892809ac34d21aed7b21b3fbf6d6a4273b34a6637215e02f2d8fcefcb38e',
    'LICENSE.txt': '0d3371e921ea91519c5fb046f169eb2fb3ac3a9cee53d06a7e87604425dc491b',
}

def main(dest):
    dest.mkdir(parents=True, exist_ok=True)
    out = dest/'Saltmere-Inn.zip'
    tmp = out.with_suffix('.partial')
    if out.exists():
        raise FileExistsError(out)
    with zipfile.ZipFile(tmp, 'x', zipfile.ZIP_DEFLATED, compresslevel=4) as z:
        def add(f, name):
            if f.is_symlink() or not f.resolve().is_relative_to(ROOT):
                raise ValueError(f)
            data = f.read_bytes()
            if name.endswith('.cmd'):
                data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            if name.endswith('.sh'):
                data = data.replace(b'\r\n', b'\n')
            entry = zipfile.ZipInfo('Saltmere-Inn/' + name)
            entry.create_system = 3
            mode = 0o100755 if name in ('open-inn.sh','runtime/node') else 0o100644
            entry.external_attr = mode << 16
            z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=4)
        for f in FILES:
            add(APP/f,f)
        for f, sha in HASHES.items():
            if hashlib.sha256((NODE/f).read_bytes()).hexdigest() != sha:
                raise ValueError('Unrecognized Node distribution '+f)
            add(NODE/f,'runtime/'+f)
        for mod in ['ws','@fontsource/manrope','@fontsource/cormorant-garamond']:
            folder = APP/'node_modules'/mod
            if not (folder/'LICENSE').is_file():
                raise FileNotFoundError(mod+' license')
            for f in sorted(folder.rglob('*')):
                if f.is_file() and (f.name in ('LICENSE','package.json') or f.suffix in ('.mjs','.js','.woff2')):
                    add(f,f.relative_to(APP).as_posix())
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None:
            raise OSError('Check inn archive')
    tmp.rename(out)
    print(out.name,out.stat().st_size)

if __name__ == '__main__':
    main(Path(sys.argv[1]))
