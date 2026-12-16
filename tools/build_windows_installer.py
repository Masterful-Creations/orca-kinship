"""Stage CMake's Release install and package a per-user Windows installer."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from orca_build_paths import NATIVE_APP, ORCA_BUILDS

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cmake', type=Path, required=True)
    parser.add_argument('--build-dir', type=Path, default=NATIVE_APP,
                        help='CMake build directory (default: %(default)s).')
    parser.add_argument('--nsis', type=Path, default=ROOT / 'dist/installer-tools/nsis-3.13/makensis.exe')
    parser.add_argument('--output-dir', type=Path, help='Installer artifacts directory (default: Documents/OrcaBuilds/orca-kinship-installers/<timestamp>).')
    parser.add_argument('--reuse-staging', action='store_true', help='Refresh an existing audited staging directory; all payload audits run again.')
    args = parser.parse_args()
    cache = (args.build_dir / 'CMakeCache.txt').read_text(encoding='utf-8')
    assert 'ORCA_POD_NATIVE_PLATES:BOOL=ON' in cache
    assert 'ORCA_POD_INTEGRATION_TESTS:BOOL=OFF' in cache, 'Do not package an integration-test build.'
    release = json.loads((ROOT / 'packaging/windows/release.json').read_text(encoding='utf-8'))
    version = release['version']
    output = args.output_dir or ORCA_BUILDS / 'orca-kinship-installers' / datetime.now().strftime('%Y%m%d-%H%M%S')
    ORCA_BUILDS.mkdir(parents=True, exist_ok=True)
    build_env = dict(os.environ, TEMP=str(ORCA_BUILDS), TMP=str(ORCA_BUILDS))
    payload = output / 'payload'
    if args.reuse_staging:
        assert (output / 'payload-manifest.json').is_file(), 'Reuse requires an audited payload manifest.'
        assert json.loads((payload / 'resources/kinship/build-info.json').read_text(encoding='utf-8')) == release, 'Staged version differs from this Release.'
    payload.mkdir(parents=True, exist_ok=args.reuse_staging)
    print(f'Staging Release runtime in {payload}', flush=True)
    with (output / 'stage.log').open('wb') as log:
        subprocess.run([str(args.cmake), '--install', str(args.build_dir), '--config', 'Release', '--prefix', str(payload)], env=build_env, stdout=log, stderr=subprocess.STDOUT, check=True)
    for name in ['NOTICE.md', 'THIRD_PARTY.md']:
        shutil.copyfile(ROOT / name, payload / name)
    shutil.copyfile(ROOT / 'assets/branding/orca-kinship-icon.ico', payload / 'OrcaKinship.ico')
    redist = payload / 'redist'
    redist.mkdir(exist_ok=args.reuse_staging)
    bootstrapper = ROOT / 'dist/installer-tools/MicrosoftEdgeWebview2Setup.exe'
    subprocess.run(['pwsh', '-NoProfile', '-Command', f"$s=Get-AuthenticodeSignature -LiteralPath '{bootstrapper}'; if ($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notlike '*O=Microsoft Corporation*') {{exit 1}}"], env=build_env, check=True)
    shutil.copyfile(bootstrapper, redist / bootstrapper.name)
    (payload / 'Kinship.install').write_text('Orca Kinship ' + version + '\n', encoding='utf-8')
    assert json.loads((payload / 'resources/kinship/build-info.json').read_text(encoding='utf-8')) == release
    assert (payload / 'resources/kinship/community-recommendations.json').read_bytes() == (ROOT / 'orca_kinship/data/community_recommendations.json').read_bytes()
    (payload / 'SOURCE.txt').write_text(
        'Orca Kinship is an independent, experimental fork of OrcaSlicer.\n'
        'Maintained by @mmalpartida at Masterful Creations STEAM Academy.\n'
        'See LICENSE.txt, NOTICE.md and THIRD_PARTY.md.\n'
        'Source repository: https://github.com/Masterful-Creations/orca-kinship\n'
        f'Source for this version: https://github.com/Masterful-Creations/orca-kinship/tree/v{version}\n'
        f'Matching source snapshot: Orca-Kinship-{version}-Source.zip in the same release.\n'
        'See docs/building-native.md in the source snapshot for the pinned OrcaSlicer base and build steps.\n',
        encoding='utf-8')
    for required in ['orca-kinship.exe', 'OrcaKinship.dll', 'WebView2Loader.dll', 'msvcp140.dll', 'vcruntime140.dll', 'python/python.exe', 'python/python312.dll', 'resources/profiles', 'resources/tools/uv/uv.exe']:
        assert (payload / required).exists(), f'Missing runtime component: {required}'
    assert not (payload / 'OrcaSlicer.dll').exists()
    assert b'ORCA_POD_TEST_MODE' not in (payload / 'OrcaKinship.dll').read_bytes()
    print('Auditing runtime files and private-data exclusions...', flush=True)
    credentials = set()
    for connection in (ROOT / 'native/private').glob('*connections.json'):
        for row in json.loads(connection.read_text(encoding='utf-8')):
            if isinstance(row, dict):
                for key in ['api_key', 'access_code', 'password']:
                    value = row.get(key, '')
                    if isinstance(value, str) and len(value) >= 6 and value != '88888888':
                        credentials.add(value.encode())
    files = []
    for item in sorted(payload.rglob('*')):
        assert not item.is_symlink() and not item.is_junction(), f'Payload contains a build link: {item}'
        if not item.is_file():
            continue
        relative = item.relative_to(payload).as_posix()
        assert not any(x in relative.lower() for x in ['walkthrough', 'fleet-connections', 'orca-pod-integration', '.git/'])
        assert item.suffix.lower() not in ['.pdb', '.log']
        if item.suffix.lower() in ['.3mf', '.gcode']:
            # Orca's stock calibration/handy models and AMS macros are runtime
            # resources. Require the exact source resource, never a user project.
            assert relative.startswith('resources/')
            original = ROOT / 'native/orca' / relative
            assert original.is_file() and original.read_bytes() == item.read_bytes()
        assert item.name.lower() != 'orcaslicer.conf'
        data = item.read_bytes()
        assert b'overmind.demo/v1' not in data and b'odemoPlayer' not in data, 'Proprietary player detected.'
        assert not any(secret in data for secret in credentials), 'Private credential detected.'
        files.append(dict(path=relative, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    (output / 'payload-manifest.json').write_text(json.dumps(files, indent=2), encoding='utf-8')
    # Literal relative filenames produce a bounded uninstaller. No recursive delete.
    def nsi_path(value: str) -> str:
        return value.replace('$', '$$').replace('"', '$\\"').replace('/', '\\')
    remove = output / 'remove-files.nsh'
    lines = ['Delete "$INSTDIR\\' + nsi_path(item['path']) + '"' for item in files]
    directories = sorted([p for p in payload.rglob('*') if p.is_dir()], key=lambda p: len(p.parts), reverse=True)
    lines.extend('RMDir "$INSTDIR\\' + nsi_path(p.relative_to(payload).as_posix()) + '"' for p in directories)
    remove.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    installer = output / ('Orca-Kinship-' + version + '-Windows-x64-Setup.exe')
    print(f'Compressing {len(files)} files into {installer.name}...', flush=True)
    with (output / 'nsis.log').open('wb') as log:
        subprocess.run([str(args.nsis), '/V3', '/DAPP_VERSION=' + version,
                        '/DAPP_FILE_VERSION=' + release['windows_product_version'],
                        '/DPAYLOAD=' + str(payload), '/DOUTPUT=' + str(installer),
                        '/DREMOVE_MANIFEST=' + str(remove), str(ROOT / 'packaging/windows/OrcaKinship.nsi')], env=build_env, stdout=log, stderr=subprocess.STDOUT, check=True)
    result = dict(version=version, installer=str(installer), sha256=hashlib.sha256(installer.read_bytes()).hexdigest(), bytes=installer.stat().st_size, payload_files=len(files), payload_bytes=sum(f['bytes'] for f in files), integration_hooks=False, private_credentials=False, proprietary_player=False)
    (output / 'build-report.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
