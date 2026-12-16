import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from orca_kinship.recommend import plan_project, write_experiments


class RecommendationTests(unittest.TestCase):
    def fixture(self, folder, version, height='0.2'):
        root = ET.Element('config')
        settings = dict(printer_model='Test', nozzle_diameter='0.4', layer_height=height,
                        min_layer_height='0.1', max_layer_height='0.3',
                        filament_flow_ratio='0.97', nozzle_temperature='215')
        for _ in range(2):
            plate = ET.SubElement(root, 'plate')
            context = dict(version=version, settings=settings, target={})
            if version == 3:
                context.update(baseline=settings, project_settings={'wall_loops': '4'},
                               plate_overrides={})
            ET.SubElement(plate, 'metadata', key='orca_pod_printer_context',
                          value=json.dumps(context))
        path = folder / 'source.3mf'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('Metadata/model_settings.config', ET.tostring(root))
            archive.writestr('3D/3dmodel.model', b'geometry and transforms')
        return path

    def test_copies_preserve_geometry_other_plates_and_calibration(self):
        for version in (1, 2, 3):
            with self.subTest(version=version), tempfile.TemporaryDirectory() as folder:
                folder = Path(folder)
                source = self.fixture(folder, version)
                original = source.read_bytes()
                plan = write_experiments(source, folder / 'out')
                self.assertEqual(source.read_bytes(), original)
                with zipfile.ZipFile(source) as archive:
                    before = ET.fromstring(archive.read('Metadata/model_settings.config'))
                for candidate in plan['candidates']:
                    with zipfile.ZipFile(candidate['project']) as archive:
                        self.assertIsNone(archive.testzip())
                        self.assertEqual(archive.read('3D/3dmodel.model'), b'geometry and transforms')
                        after = ET.fromstring(archive.read('Metadata/model_settings.config'))
                    self.assertEqual(ET.tostring(before[1]), ET.tostring(after[1]))
                    old = json.loads(before[0][0].get('value'))
                    new = json.loads(after[0][0].get('value'))
                    for key, value in old['settings'].items():
                        if key != 'layer_height':
                            self.assertEqual(new['settings'][key], value)
                    self.assertEqual(new['settings']['layer_height'], candidate['changes']['layer_height'])
                    if version == 3:
                        self.assertEqual(new['project_settings'], old['project_settings'])
                        self.assertEqual(new['plate_overrides'], candidate['changes'])
                with self.assertRaises(FileExistsError):
                    write_experiments(source, folder / 'out')

    def test_variable_layers_block_candidates(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.fixture(Path(folder), 3)
            with zipfile.ZipFile(source, 'a') as archive:
                archive.writestr('Metadata/layer_heights_profile.txt', b'custom')
            self.assertEqual(plan_project(source)['candidates'], [])

    def test_finer_option_does_not_increase_layer_height(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.fixture(Path(folder), 3, height='0.12')
            self.assertEqual([c['id'] for c in plan_project(source)['candidates']], ['faster'])


if __name__ == '__main__':
    unittest.main()
