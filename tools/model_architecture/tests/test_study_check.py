"""Exercise design review against the committed M4 XML, graph and PNG pairs."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from study_check import verify_study
from workflow import create_study

EXAMPLE = BASE.parents[1] / 'models/minimax_m_4/review.json'


class DesignReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'review.json'
        self.review = json.loads(EXAMPLE.read_text())
        self.delivery = self.review['delivery']
        self.design = self.review['design_review']
        for view in self.delivery['views'].values():
            for key in ('graph', 'drawio', 'png', 'layout_report', 'export_manifest'):
                view[key] = str(EXAMPLE.parent / view[key])

    def check(self):
        self.path.write_text(json.dumps(self.review))
        return verify_study(self.path)

    def test_m4_delivery(self):
        self.assertEqual(verify_study(EXAMPLE), ['overview', 'operator_expansion', 'msa2'])

    def test_pending_template(self):
        create_study({'model': 'example/Target'}, self.path.parent)
        with self.assertRaisesRegex(ValueError, 'comparison'):
            verify_study(self.path)

    def test_missing_detail(self):
        self.delivery['required_views'].remove('msa2')
        del self.delivery['views']['msa2']
        with self.assertRaisesRegex(ValueError, 'Register'):
            self.check()

    def test_each_trigger_requires_detail(self):
        for trigger in ['requested', 'complex', 'new_core']:
            self.design['mechanisms'][0].update(triggers=[trigger], view='overview')
            with self.assertRaisesRegex(ValueError, 'separate detail'):
                self.check()

    def test_reused_view(self):
        self.delivery['views']['msa2'] = self.delivery['views']['overview']
        with self.assertRaisesRegex(ValueError, 'reused'):
            self.check()

    def test_wrong_edge(self):
        self.delivery['views']['msa2']['paths'].append(['m4_pool', 'm4_val'])
        with self.assertRaisesRegex(ValueError, 'missing edge'):
            self.check()

    def test_misplaced_tip(self):
        self.design['tips'][0]['node'] = 'm4_pool'
        with self.assertRaisesRegex(ValueError, 'marker'):
            self.check()

    def test_no_new_core_or_tip(self):
        self.design['mechanisms'] = [self.design['mechanisms'][-1]]
        self.design.update(tips=[], no_tips_reason='No supported claim in this test case')
        self.delivery['required_views'].remove('msa2')
        del self.delivery['views']['msa2']
        self.assertEqual(self.check(), ['overview', 'operator_expansion'])
