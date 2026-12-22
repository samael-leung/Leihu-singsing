"""Build an architecture-neutral source installer; native wheels install on each Mac."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
BASE='https://raw.githubusercontent.com/samael-leung/Leihu-singsing/refs/heads/macos-upstream/macos-installer/releases/'

def files():
    paths=[p for p in ROOT.glob('*.py') if p.name!='installer.py']
    for folder in ['static','tests','tools']:
        paths.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
    paths.extend(ROOT/name for name in ['README.md','README_MACOS.md','README_UPSTREAM.md','LICENSE.md','VERSION','MACOS_VERSION',
        'requirements-mac.txt','requirements-mac-common.txt','requirements-mac-arm64.txt','requirements-mac-x86_64.txt',
        'Install-Mac.command','Start-Mac.command','Repair-Mac.command','Update-Mac.command','setup/install-mac.sh','setup/start-mac.sh','setup/update-mac.sh'])
    return sorted(set(paths))

def main():
    version=(ROOT/'VERSION').read_text().strip();build=(ROOT/'MACOS_VERSION').read_text().strip()
    out=ROOT/'macos-installer/out';out.mkdir(parents=True,exist_ok=True)
    name=f'LeihuLiantai-macOS-{version}-{build}.zip';target=out/name
    manifest={'files':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}}
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files():z.write(p,'LeihuLiantai-macOS/'+p.relative_to(ROOT).as_posix())
        z.writestr('LeihuLiantai-macOS/package-manifest.json',json.dumps(manifest,ensure_ascii=False,indent=1))
    metadata=dict(version=version,build=int(build),distribution='source-preview',apple_notarized=False,asset=dict(name=name,url=BASE+name,size=target.stat().st_size,sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
    (out/'update.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print('Unsigned source preview; Apple notarization has not been performed.')
    print(target,metadata['asset']['size'],metadata['asset']['sha256'])
if __name__=='__main__':main()
