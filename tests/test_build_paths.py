"""Check Windows build defaults without compiling Orca or staging a real release."""
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'


class BuildPathTests(unittest.TestCase):
    def test_compiled_profile_paths(self):
        from tools.check_windows_build_paths import contains_build_path

        for encoding in ('utf-8', 'utf-16-le'):
            with self.subTest(encoding=encoding):
                def flagged(text):
                    return contains_build_path(text.encode(encoding), {'Builder'}, [r'D:\private-source'])

                self.assertTrue(flagged(r'C:\Users\Personal\Orca\build.pdb'))
                self.assertTrue(flagged(r'C:\\Users\\Personal\\Orca\\build.pdb'))
                self.assertTrue(flagged('c:/users/Builder2/source'))
                self.assertTrue(flagged('D:/Private-Source/app.cpp'))
                self.assertFalse(flagged('C:/Users/BUILDER/source'))
                self.assertFalse(flagged('https://example.org/users/sample'))
                self.assertTrue(flagged('C:/Users/Builder/a D:/USERS/other/b'))

    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(folder.cleanup)
        self.profile = Path(folder.name) / 'Test User'
        self.builds = self.profile / 'Documents' / 'OrcaBuilds'

    def test_python_installer_paths(self):
        for custom in (False, True):
            with self.subTest(custom=custom):
                app = self.profile / 'custom' if custom else self.builds / 'opbuild/app'
                app.mkdir(parents=True)
                (app / 'CMakeCache.txt').write_text(
                    'ORCA_POD_NATIVE_PLATES:BOOL=ON\nORCA_POD_INTEGRATION_TESTS:BOOL=OFF\n')
                output = self.profile / 'release'
                argv = ['build_windows_installer.py', '--cmake', 'cmake']
                if custom:
                    argv.extend(['--build-dir', str(app), '--output-dir', str(output)])
                with (patch.object(sys, 'argv', argv),
                      patch.object(sys, 'path', [str(TOOLS), *sys.path]),
                      patch.dict(sys.modules),
                      patch.object(Path, 'home', return_value=self.profile),
                      patch.dict(os.environ, TEMP='wrong-temp', TMP='wrong-tmp'),
                      patch.object(subprocess, 'run', side_effect=InterruptedError) as cmake):
                    sys.modules.pop('orca_build_paths', None)
                    with self.assertRaises(InterruptedError):
                        runpy.run_path(str(TOOLS / argv[0]), run_name='__main__')
                    command = cmake.call_args.args[0]
                    self.assertEqual(Path(command[2]), app)
                    payload = Path(command[-1])
                    self.assertTrue(payload.is_dir())
                    if custom:
                        self.assertEqual(payload, output / 'payload')
                    else:
                        self.assertEqual(payload.parent.parent, self.builds / 'orca-kinship-installers')
                    for key in ('TEMP', 'TMP'):
                        self.assertEqual(cmake.call_args.kwargs['env'][key], str(self.builds))

    @unittest.skipUnless(os.name == 'nt' and shutil.which('pwsh'), 'Requires Windows PowerShell 7')
    def test_powershell_build_environment(self):
        script = r"""
        $ErrorActionPreference = 'Stop'
        $helper = './tools/Invoke-OrcaBuildEnvironment.ps1'
        $homeDir = Join-Path $env:USERPROFILE 'Documents\OrcaBuilds'
        $env:TEMP = 'wrong-temp'
        $env:TMP = 'wrong-tmp'
        & $helper -Action {
            param($root)
            if ($root -ne (Join-Path $homeDir 'opbuild')) { throw "Wrong build root $root" }
            if (!(Test-Path $homeDir) -or $env:TEMP -ne $homeDir -or $env:TMP -ne $homeDir) {
                throw 'Wrong temporary directory'
            }
        }
        if ($env:TEMP -ne 'wrong-temp' -or $env:TMP -ne 'wrong-tmp') { throw 'Leaked settings' }
        $env:TEMP = $null
        $env:TMP = $null
        try {
            & $helper -BuildRoot 'custom' -Action {
                param($root)
                if ($root -ne 'custom' -or $env:TEMP -ne $homeDir -or $env:TMP -ne $homeDir) {
                    throw 'Wrong custom build settings'
                }
                throw 'simulated failure'
            }
        } catch {
            if ($_.Exception.Message -ne 'simulated failure') { throw }
        }
        if ($null -ne $env:TEMP -or $null -ne $env:TMP) { throw 'Leaked settings after failure' }
        exit 0
        """
        subprocess.run(['pwsh', '-NoProfile', '-Command', script], cwd=ROOT, check=True,
                       env=dict(os.environ, USERPROFILE=str(self.profile)))
