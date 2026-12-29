"""Build the portable x64 executable with the Windows SDK and VS 2022+."""
import hashlib
import html
import os
from pathlib import Path
import shutil
import subprocess
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
OUT = HERE / "build"
VERSION = "1.0.4443.33"
SHA256 = "a570cb0767db31c525040c4f889aa32cedbd71ff92d5fc2e0e98b85f9530d44b"
URL = f"https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/{VERSION}/microsoft.web.webview2.{VERSION}.nupkg"

def page():
    ui = HERE / 'ui'
    read = lambda p: p.read_text(encoding="utf-8")
    source = read(ui/'index.html')
    source = source.replace('<link rel="stylesheet" href="app.css">',
                            '<style>'+read(ui/'app.css')+'</style>')
    for js in ['i18n.js','protocol.js','app.js']:
        source = source.replace(f'<script src="{js}"></script>',
                                '<script>'+read(ui/js)+'</script>')
    licenses = [HERE.parent/'LICENSE', HERE/'licenses/WebView2-LICENSE.txt',
                HERE/'licenses/WebView2-NOTICE.txt']
    notices = '\n\n'.join(read(path) for path in licenses)
    source = source.replace('<pre id="licenses"></pre>', '<pre id="licenses">'+html.escape(notices)+'</pre>')
    (OUT/'page.html').write_text(source, encoding='utf-8', newline='\n')
    for name in ['app.rc','app.ico']:
        shutil.copyfile(HERE/name,OUT/name)

def sdk():
    package = OUT / 'webview2.nupkg'
    if not package.exists():
        print('Downloading Microsoft WebView2 SDK',VERSION)
        with urllib.request.urlopen(URL,timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest()!=SHA256:
            raise RuntimeError('Unexpected SDK download')
        package.write_bytes(data)
    if hashlib.sha256(package.read_bytes()).hexdigest()!=SHA256:
        raise RuntimeError('SDK checksum mismatch')
    with zipfile.ZipFile(package) as archive:
        for lib in ['include/WebView2.h','x64/WebView2LoaderStatic.lib']:
            (OUT/Path(lib).name).write_bytes(archive.read("build/native/"+lib))
        for name in ('LICENSE.txt','NOTICE.txt'):
            if archive.read(name).replace(b'\r\n',b'\n')!=(HERE/'licenses'/('WebView2-'+name)).read_bytes().replace(b'\r\n',b'\n'):
                raise RuntimeError('SDK notices changed')

def build():
    OUT.mkdir(exist_ok=True)
    page()
    sdk()
    finder = Path(os.environ["ProgramFiles(x86)"])/"Microsoft Visual Studio/Installer/vswhere.exe"
    installs = subprocess.check_output([finder,'-products','*','-requires',
           'Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-property','installationPath','-utf8'],encoding='utf-8')
    paths = [Path(p)/'VC/Auxiliary/Build/vcvars64.bat' for p in installs.splitlines() if p]
    setup = next((p for p in paths if p.is_file()),None)
    if not setup:
        raise RuntimeError("Visual Studio Desktop C++ tools missing")
    (OUT/'make.cmd').write_text(r'''@echo off
call "%TC1_VC%" >nul || exit /b 1
rc /nologo /fo app.res app.rc || exit /b 1
cl /nologo /MP /utf-8 /std:c++20 /EHsc /O2 /MT /W4 /permissive- /DUNICODE /D_UNICODE /DWIN32_LEAN_AND_MEAN /DNOMINMAX /I. ..\main.cpp ..\ble.cpp app.res /Fe:LabBoard-TC1.exe /link /INCREMENTAL:NO /SUBSYSTEM:WINDOWS /DYNAMICBASE /NXCOMPAT /OPT:REF /OPT:ICF WebView2LoaderStatic.lib ole32.lib user32.lib shell32.lib gdi32.lib comdlg32.lib dwmapi.lib advapi32.lib version.lib shlwapi.lib windowsapp.lib || exit /b 1
''', encoding='ascii')
    subprocess.run(['cmd.exe','/d','/c','make.cmd'],cwd=OUT,check=True,
                   env={**os.environ,'TC1_VC':str(setup)})
    path = OUT/'LabBoard-TC1.exe'
    subprocess.run([str(path),'--self-test'],check=True,timeout=40)
    print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())

if __name__=='__main__':
    build()
