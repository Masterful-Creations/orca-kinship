import copy
import hashlib
import io
import json
from pathlib import Path
import unittest
import zipfile

from tools.verify_community_profiles import verify_record


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'orca_kinship/data/community_recommendations.json'


class CommunityCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(CATALOG.read_text(encoding='utf-8'))

    def test_recommendations_reference_originals_and_never_synthesize_settings(self):
        self.assertEqual(self.catalog['schema_version'], 2)
        ids = [item['id'] for item in self.catalog['recommendations']]
        self.assertEqual(len(ids), len(set(ids)))
        for item in self.catalog['recommendations']:
            self.assertEqual(item['changes'], {})
            self.assertNotIn('parameter_evidence', item)
            self.assertIn(item['evidence'], {'author_reported_physical_test', 'legacy_author_profile_family', 'community_reported_profile_family'})
            self.assertTrue(item['artifacts'])
            self.assertTrue(item['source_settings'])
            for artifact in item['artifacts']:
                self.assertRegex(artifact['sha256'], r'^[a-f0-9]{64}$')
                if artifact['revision'] is not None:
                    self.assertRegex(artifact['revision'], r'^[a-f0-9]{40}$')
                    self.assertIn('/' + artifact['revision'] + '/', artifact['url'])
                    self.assertTrue(artifact['url'].startswith('https://raw.githubusercontent.com/'))
                else:
                    self.assertEqual(artifact['format'], 'zip_json')
                    self.assertTrue(artifact['url'].startswith('https://drive.google.com/uc?'))
                    self.assertTrue(artifact['retrieved_on'])
                self.assertGreater(artifact['bytes'], 0)
            for source in item['sources']:
                self.assertIn(source, self.catalog['sources'])

    def test_reported_test_setup_distinguishes_unknowns_and_profile_version(self):
        for item in self.catalog['recommendations']:
            setup = item['tested_with']
            for key in ['printer', 'nozzle_mm', 'material_type', 'material_brand',
                        'material_product', 'material_color', 'material_lot',
                        'slicer', 'slicer_version', 'profile_metadata_version', 'firmware']:
                self.assertIn(key, setup)
            self.assertFalse(item['test_evidence']['independent_replication_verified'])
            self.assertIsNone(item['test_evidence']['replication_count'])
            if item['id'].startswith('trinity_'):
                self.assertEqual(setup['printer'], 'Elegoo Centauri Carbon')
                self.assertEqual(setup['nozzle_mm'], .2)
                self.assertEqual(setup['material_brand'], 'Elegoo')
                self.assertEqual(setup['material_color'], 'Space Gray')
                self.assertIsNone(setup['slicer_version'])
                self.assertEqual(setup['profile_metadata_version'], '1.3.2.9')
            elif item['evidence'] == 'legacy_author_profile_family':
                self.assertIsNone(setup['material_brand'])
                self.assertFalse(item['test_evidence']['exact_artifact_test_linked'])

    def test_missing_goal_evidence_is_a_gap_not_an_invented_recipe(self):
        self.assertEqual(set(self.catalog['coverage']),
                         {'freestanding', 'wearable', 'miniature', 'functional', 'prototype'})
        for goal in ['wearable', 'prototype']:
            self.assertFalse(any(goal in item['types'] and item['test_evidence']['exact_artifact_test_linked']
                                 for item in self.catalog['recommendations']))
            self.assertTrue(self.catalog['coverage'][goal])
        for candidate in self.catalog['candidates']:
            self.assertIn(candidate['status'], {'unverified_artifact', 'incomplete_test_setup'})
            self.assertTrue(candidate['reason'])

    def test_goal_guides_combine_existing_evidence_without_requiring_exact_reproduction(self):
        examples = {item['id'] for collection in ['recommendations', 'print_reports', 'creator_guidance']
                    for item in self.catalog[collection]}
        self.assertEqual(set(self.catalog['goal_guides']), set(self.catalog['coverage']))
        for guide in self.catalog['goal_guides'].values():
            self.assertEqual(guide['changes'], {})
            self.assertEqual(guide['evidence'], 'curated_community_guidance')
            for field in ['recommendation', 'why', 'choose_when', 'adaptation']:
                self.assertTrue(guide[field])
            self.assertLessEqual(set(guide['example_ids']), examples)
            for source in guide['sources']:
                self.assertIn(source, self.catalog['sources'])
        fdg = next(item for item in self.catalog['creator_guidance'] if item['id'] == 'fdg_v20')
        self.assertEqual(fdg['published_settings'], self.catalog['candidates'][0]['observed_settings'])
        self.assertNotIn('support_top_z_distance', fdg['published_settings'])
        loot = next(item for item in self.catalog['creator_guidance'] if item['id'] == 'loot_miniatures')
        self.assertNotIn('support_interface_spacing', loot['published_settings'])
        self.assertNotIn('sparse_infill_speed', loot['published_settings'])

    def test_artifact_verifier_rejects_changed_bytes_and_fabricated_display_values(self):
        data = b'{"wall_loops": "5"}'
        digest = hashlib.sha256(data).hexdigest()
        record = {'id': 'example', 'artifacts': [{'role': 'process', 'path': 'original.json',
                  'sha256': digest, 'bytes': len(data)}], 'source_settings': {'wall_loops':
                  {'value': '5', 'artifact_role': 'process', 'format': 'json', 'pointer': '/wall_loops'}}}
        self.assertEqual(verify_record(record, {digest: data}), 1)
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            verify_record(record, {digest: b'{"wall_loops": "3"}'})
        fabricated = copy.deepcopy(record)
        fabricated['source_settings']['wall_loops']['value'] = '3'
        with self.assertRaisesRegex(ValueError, 'differs from original'):
            verify_record(fabricated, {digest: data})

    def test_non_miniature_reports_keep_missing_fields_and_mixed_results(self):
        reports = {item['id']: item for item in self.catalog['print_reports']}
        for report in reports.values():
            self.assertEqual(report['changes'], {})
            self.assertFalse(report['profile_artifact_verified'])
            self.assertEqual(report['evidence'], 'firsthand_print_report')
            self.assertTrue(report['outcome'])
            self.assertTrue(report['reported_settings'])
            self.assertIsNone(report['tested_with']['slicer_version'])
        face = reports['h2d_faceshell']
        self.assertEqual(face['tested_with']['nozzle_mm'], .4)
        self.assertIn('Bambu Support for PLA', face['tested_with']['support_material'])
        self.assertEqual(face['outcome'], 'usable_with_surface_defects')
        self.assertIsNone(reports['x1c_helmet']['tested_with']['nozzle_mm'])
        self.assertIsNone(reports['x1c_helmet']['tested_with']['material_type'])
        self.assertIsNone(reports['chep_fast_sample']['tested_with']['material_type'])
        self.assertIsNone(reports['chep_fast_sample']['tested_with']['material_brand'])
        prototype = reports['p2s_gopro_prototypes']
        self.assertEqual(prototype['tested_with']['printer'], 'Bambu Lab P2S')
        self.assertEqual(prototype['tested_with']['nozzle_mm'], .4)
        self.assertEqual(prototype['tested_with']['material_brand'], 'SUNLU')
        self.assertEqual(prototype['tested_with']['material_product'], 'PETG-CF')
        self.assertNotIn('temperature', prototype['reported_settings'])
        self.assertNotIn('pressure_advance', prototype['reported_settings'])
        fit = reports['mk4s_fitted_stems']
        self.assertIn('prototype', fit['types'])
        self.assertEqual(fit['tested_with']['nozzle_mm'], .4)
        self.assertEqual(fit['tested_with']['material_brand'], 'Prusament')

    def test_downloaded_process_mismatch_is_not_silently_merged_with_test(self):
        record = next(item for item in self.catalog['recommendations'] if item['id'] == 'kobra_s1_optimized')
        self.assertFalse(record['test_evidence']['exact_artifact_test_linked'])
        self.assertEqual(record['source_settings']['process_base.wall_loops']['value'], '2')
        self.assertEqual(record['reported_benchmark_settings']['wall_loops'], '3')
        self.assertEqual(record['source_settings']['process_base.sparse_infill_density']['value'], '20%')
        self.assertEqual(record['reported_benchmark_settings']['sparse_infill_density'], '15%')

    def test_verifier_reads_nested_original_bundle_without_extracting_or_defaulting(self):
        child = io.BytesIO()
        with zipfile.ZipFile(child, 'w') as archive:
            archive.writestr('process/settings.json', '{"wall_loops": "2"}')
        parent = io.BytesIO()
        with zipfile.ZipFile(parent, 'w') as archive:
            archive.writestr('original.anycubic_printer', child.getvalue())
        data = parent.getvalue()
        digest = hashlib.sha256(data).hexdigest()
        record = {'id': 'nested', 'artifacts': [{'role': 'bundle', 'path': 'original.zip',
            'format': 'zip_json', 'archive_members': ['original.anycubic_printer'],
            'json_members': ['process/settings.json'], 'sha256': digest, 'bytes': len(data)}],
            'source_settings': {'walls': {'value': '2', 'artifact_role': 'bundle', 'format': 'json',
                                        'pointer': '/process~1settings.json/wall_loops'}}}
        self.assertEqual(verify_record(record, {digest: data}), 1)
        record['source_settings']['walls']['value'] = '3'
        with self.assertRaisesRegex(ValueError, 'differs from original'):
            verify_record(record, {digest: data})

    def test_bundled_native_catalog_matches_canonical_data(self):
        bundled = ROOT / 'native/orca/resources/kinship/community-recommendations.json'
        if not bundled.exists():
            self.skipTest('Native checkout is not present')
        self.assertEqual(bundled.read_bytes(), CATALOG.read_bytes())


if __name__ == '__main__':
    unittest.main()
