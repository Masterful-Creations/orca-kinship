"""Run only the installer snapshot function against a disposable Windows profile."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
from orca_build_paths import ORCA_BUILDS

ROOT = Path(__file__).resolve().parents[1]
NSIS = ROOT / 'dist/installer-tools/nsis-3.13/makensis.exe'


def test_upgrade():
    source = (ROOT / 'packaging/windows/OrcaKinship.nsi').read_text(encoding='utf-8-sig')
    release = json.loads((ROOT / 'packaging/windows/release.json').read_text(encoding='utf-8-sig'))
    assert source.index('Call SnapshotKinship') < source.index('File /r "')
    body = source.split('Function SnapshotKinship\n')[1].split('FunctionEnd')[0]
    old_version = next(line for line in body.splitlines() if 'ReadRegStr' in line)
    assert '$INSTDIR' not in body
    with TemporaryDirectory(dir=ORCA_BUILDS / 'opbuild') as name:
        path = Path(name)
        data = path / 'profile/OrcaKinship'
        backup = path / 'local/OrcaKinship/Backups'
        for rel in ('OrcaSlicer.conf','user/default/test.json','family-queue/pending.json',
                    'family-history/history.json','family-library/snapshot.gcode','cache/skip','owner.lock'):
            f = data / rel
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_text(rel)
        body = body.replace('$APPDATA', str(path / 'profile')).replace('$LOCALAPPDATA', str(path / 'local'))
        script = path / 'test.nsi'
        for test, previous in [('downgrade','99.0.0-preview.1'), ('upgrade','2.5.4-preview.31'), ('failure','2.5.4-preview.9')]:
            if test == 'failure':
                # A regular file makes backup directory creation fail.
                (path / 'blocked').write_text('occupied')
                body = body.replace(str(path / 'local'), str(path / 'blocked'))
            exe = path / (test + '.exe')
            snapshot = body.replace(old_version, f'StrCpy $0 "{previous}"')
            script.write_text(f'''Unicode true
RequestExecutionLevel user
Name "Kinship upgrade test"
OutFile "{exe}"
!include LogicLib.nsh
!include WordFunc.nsh
!include StrFunc.nsh
$STRREP
!define APP_VERSION "{release['version']}"
!define APP_FILE_VERSION "{release['windows_product_version']}"
Function SnapshotKinship
{snapshot}
FunctionEnd
Section
Call SnapshotKinship
SectionEnd
Function .onInstFailed
SetErrorLevel 1
FunctionEnd
'''.replace('$STRREP', '$' + '{StrRep}'), encoding='utf-8-sig')
            subprocess.run([str(NSIS), '/V2', str(script)], cwd=path, check=True)
            result = subprocess.run([str(exe), '/S'], cwd=path, timeout=45, creationflags=subprocess.CREATE_NO_WINDOW)
            assert (result.returncode == 0) == (test == 'upgrade'), (test, result.returncode)
            if test == 'downgrade':
                assert not backup.exists()
            if test == 'upgrade':
                copies = list(backup.glob('setup-*/data'))
                assert len(copies) == 1
                expected = {p.relative_to(data) for p in data.rglob('*') if p.is_file() and p.name not in ('skip','owner.lock')}
                assert expected == {p.relative_to(copies[0]) for p in copies[0].rglob('*') if p.is_file()}
                for rel in expected:
                    assert (data/rel).read_bytes() == (copies[0]/rel).read_bytes()
            print(test, 'passed')


if __name__ == '__main__':
    test_upgrade()
