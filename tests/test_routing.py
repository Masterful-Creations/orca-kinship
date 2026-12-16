import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from orca_kinship.core import inspect_project, run_manifest, validate_manifest

ROOT=Path(__file__).resolve().parents[1]

class RoutingTests(unittest.TestCase):
    def manifest(self, folder):
        d=json.loads((ROOT/'examples/two-printers.json').read_text())
        d['project']=str(ROOT/'examples/two-plates.3mf')
        # Validation needs an existing file. These tests never run a real slicer.
        executable = folder / 'mock-slicer.exe'
        executable.touch()
        d['orca_executable'] = str(executable)
        d['output_dir']=str(folder/'outputs')
        for printer in d['printers'].values():
            for k in ['machine','process','filament']:
                printer[k]=str(ROOT/'examples'/printer[k])
        path=folder/'test.json'
        path.write_text(json.dumps(d))
        return path,d

    def test_native_demo_plate_identity(self):
        plates=inspect_project(ROOT/'examples/two-plates.3mf')
        self.assertEqual([p['objects'] for p in plates],[['Pod cube 12 mm'],['Pod cube 16 mm']])

    def test_missing_slicer_is_rejected_before_launch(self):
        with tempfile.TemporaryDirectory() as t:
            path, data = self.manifest(Path(t))
            data['orca_executable'] = 'missing-slicer.exe'
            path.write_text(json.dumps(data))
            with patch('orca_kinship.core.subprocess.run') as run:
                with self.assertRaisesRegex(ValueError, 'executable must exist'):
                    run_manifest(path)
                run.assert_not_called()

    def test_duplicate_plate_is_rejected_before_slicer_starts(self):
        with tempfile.TemporaryDirectory() as t:
            path,d=self.manifest(Path(t))
            d['assignments'][1]['plate']=1
            path.write_text(json.dumps(d))
            with self.assertRaisesRegex(ValueError,'duplicate'):
                validate_manifest(path)

    def test_exit_zero_without_outputs_is_failure_and_source_is_unchanged(self):
        with tempfile.TemporaryDirectory() as t:
            path,d=self.manifest(Path(t))
            before=(ROOT/'examples/two-plates.3mf').read_bytes()
            with patch('orca_kinship.core.subprocess.run') as run:
                run.return_value.returncode=0
                with self.assertRaisesRegex(RuntimeError,'nonempty G-code'):
                    run_manifest(path)
                self.assertEqual(run.call_count,1)
            report=json.loads(next((Path(t)/'outputs').glob('*/report.json')).read_text())
            self.assertEqual(report['status'],'failed')
            self.assertEqual(before,(ROOT/'examples/two-plates.3mf').read_bytes())

if __name__=='__main__':unittest.main()
