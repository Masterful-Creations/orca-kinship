"""Exercise the private installer, isolated GUI launch, and bounded uninstaller."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import winreg

from test_native_plates import write_config

ROOT = Path(__file__).resolve().parents[1]
KEY = r'Software\Masterful Creations\Orca Kinship'


def ps(code: str):
    result = subprocess.run(['pwsh', '-NoProfile', '-Command', code], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def registered():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            return winreg.QueryValueEx(key, 'InstallDir')[0]
    except FileNotFoundError:
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('installer', type=Path)
    args = parser.parse_args()
    assert registered() is None, 'An existing installation must not be replaced by a smoke test.'
    output = ROOT / 'dist' / ('installer-smoke-' + time.strftime('%Y%m%d-%H%M%S'))
    install = output / 'Installed Kinship'
    output.mkdir(parents=True)
    desktop = Path(ps("[Environment]::GetFolderPath('Desktop') | ConvertTo-Json")) / 'Orca Kinship.lnk'
    programs = Path(ps("[Environment]::GetFolderPath('Programs') | ConvertTo-Json")) / 'Orca Kinship'
    assert not programs.exists(), 'Preserve any existing Start menu folder.'
    backup = output / 'previous-desktop.lnk'
    if desktop.exists():
        shutil.copyfile(desktop, backup)
    report = {}
    proc = None
    try:
        subprocess.run(f'"{args.installer.resolve()}" /S /D={install}', check=True, timeout=600)
        assert registered() == str(install)
        assert (install / 'Uninstall.exe').exists()
        for link in [desktop, programs / 'Orca Kinship.lnk']:
            shortcut = ps(f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{link}'); @{{target=$s.TargetPath;args=$s.Arguments;icon=$s.IconLocation}} | ConvertTo-Json")
            assert Path(shortcut['target']) == install / 'orca-kinship.exe'
            assert shortcut['args'] == ''
            assert str(install / 'OrcaKinship.ico') in shortcut['icon']
        report['shortcuts'] = 'Desktop and Start menu: direct executable, approved icon, no arguments'
        python = subprocess.run([str(install / 'python/python.exe'), '-I', '-c', 'import sys,ssl,json;print(json.dumps({"prefix":sys.prefix,"ssl":ssl.OPENSSL_VERSION}))'], capture_output=True, text=True, check=True)
        assert Path(json.loads(python.stdout)['prefix']) == install / 'python'
        report['python_runtime'] = json.loads(python.stdout)
        data = output / 'isolated-settings'
        write_config(data / 'OrcaSlicer.conf')
        env = os.environ.copy()
        env.pop('ORCA_POD_TEST_MODE', None)
        proc = subprocess.Popen([str(install / 'orca-kinship.exe'), '--datadir', str(data)], cwd=install, env=env)
        deadline = time.monotonic() + 100
        state = {}
        while time.monotonic() < deadline:
            assert proc.poll() is None, 'Installed application exited during launch.'
            state = ps(f"$p=Get-Process -Id {proc.pid}; @{{title=$p.MainWindowTitle;responding=$p.Responding}} | ConvertTo-Json")
            if 'Untitled' in state['title'] and 'Orca Kinship' in state['title'] and state['responding']:
                break
            time.sleep(2)
        else:
            raise AssertionError(f'No responsive blank Kinship window: {state}')
        report['gui'] = state
        modules = ps(f"@((Get-Process -Id {proc.pid}).Modules | Where-Object {{$_.ModuleName -in @('OrcaKinship.dll','python312.dll')}} | Select-Object ModuleName,FileName) | ConvertTo-Json")
        assert any(m['ModuleName'] == 'OrcaKinship.dll' for m in modules)
        assert all(Path(m['FileName']).is_relative_to(install) for m in modules)
        report['modules'] = modules
        ps(f"(Get-Process -Id {proc.pid}).CloseMainWindow() | ConvertTo-Json")
        close_started = time.monotonic()
        assert proc.wait(timeout=45) == 0, 'Application did not shut down cleanly.'
        report['close_seconds'] = round(time.monotonic() - close_started, 2)
        proc = None
        sentinel = install / 'user-owned-keep.txt'
        sentinel.write_text('preserve me', encoding='utf-8')
        appdata = Path(os.environ['APPDATA']) / 'OrcaKinship'
        appdata.mkdir(exist_ok=True)
        settings_sentinel = appdata / (output.name + '.txt')
        settings_sentinel.write_text('preserve settings', encoding='utf-8')
        subprocess.run([str(install / 'Uninstall.exe'), '/S'], check=True, timeout=120)
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline and (registered() or (install / 'orca-kinship.exe').exists()):
            time.sleep(1)
        assert registered() is None and not (install / 'orca-kinship.exe').exists()
        payload_manifest = args.installer.parent / 'payload-manifest.json'
        for packaged in json.loads(payload_manifest.read_text(encoding='utf-8')):
            assert not (install / packaged['path']).exists(), 'A packaged file remains after uninstall.'
        assert sentinel.read_text() == 'preserve me'
        assert settings_sentinel.read_text() == 'preserve settings'
        assert not desktop.exists() and not programs.exists()
        settings_sentinel.unlink()
        report['uninstall'] = 'Packaged app and shortcuts removed; unowned file and AppData preserved'
        report['passed'] = True
    finally:
        if proc and proc.poll() is None:
            proc.terminate()  # Only the test-owned empty process.
            proc.wait(timeout=15)
        if backup.exists():
            shutil.copyfile(backup, desktop)
        (output / 'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'output': str(output), **report}, indent=2))


if __name__ == '__main__':
    main()
