import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import cost_tag_validator as ctv

TF = '''
resource "aws_instance" "web" {
  tags = {
    tenant_id   = "cust_88213"
    environment = "prod"
    service     = "checkout-api"
    cost_center = "eng-42"
    owner       = "team-payments"
    tenancy     = "dedicated"
  }
}
'''

TF_MISSING = '''
resource "aws_instance" "web" {
  tags = {
    tenant_id = "cust_88213"
  }
}
'''

YAML = '''
metadata:
  labels:
    tenant_id: cust_88213
    environment: prod
    service: checkout-api
    cost_center: eng-42
    owner: Team-Payments
    tenancy: shared
'''

JSON_TAGS = '{"tags": {"tenant_id": "cust_1", "environment": "prod", "service": "svc", ' \
            '"cost_center": "eng-1", "owner": "team-x", "tenancy": "shared"}}'


class TestExtraction(unittest.TestCase):
    def test_terraform_tags(self):
        blocks = ctv.extract_tag_blocks(TF)
        self.assertTrue(blocks)
        self.assertEqual(blocks[0]['tenant_id'], 'cust_88213')
        self.assertEqual(blocks[0]['tenancy'], 'dedicated')

    def test_yaml_labels(self):
        blocks = ctv.extract_tag_blocks(YAML)
        self.assertTrue(blocks)
        self.assertEqual(blocks[0]['environment'], 'prod')
        self.assertEqual(blocks[0]['owner'], 'Team-Payments')

    def test_json_tags(self):
        blocks = ctv.extract_tag_blocks(JSON_TAGS)
        self.assertTrue(blocks)
        self.assertEqual(blocks[0]['service'], 'svc')

    def test_no_blocks_in_plain_file(self):
        self.assertEqual(ctv.extract_tag_blocks('hello world\n'), [])


class TestValidation(unittest.TestCase):
    def test_complete_block_passes(self):
        present, problems = ctv.validate_block(ctv.extract_tag_blocks(TF)[0])
        self.assertEqual(problems, [])
        self.assertIn('owner', present)

    def test_missing_keys_are_reported(self):
        _present, problems = ctv.validate_block(ctv.extract_tag_blocks(TF_MISSING)[0])
        kinds = {p[0] for p in problems}
        self.assertIn('missing_key', kinds)
        missing = {p[1] for p in problems}
        self.assertIn('environment', missing)
        self.assertIn('tenancy', missing)

    def test_bad_tenancy_value(self):
        block = dict(ctv.extract_tag_blocks(TF)[0])
        block['tenancy'] = 'hybrid'
        _present, problems = ctv.validate_block(block)
        self.assertIn('bad_tenancy', {p[0] for p in problems})

    def test_unknown_environment(self):
        block = dict(ctv.extract_tag_blocks(TF)[0])
        block['environment'] = 'production'
        _present, problems = ctv.validate_block(block)
        self.assertIn('unknown_environment', {p[0] for p in problems})

    def test_empty_value(self):
        block = dict(ctv.extract_tag_blocks(TF)[0])
        block['owner'] = ''
        _present, problems = ctv.validate_block(block)
        self.assertIn('empty_value', {p[0] for p in problems})


class TestMainRuns(unittest.TestCase):
    """The entry point must work on a real directory.

    The extraction and validation helpers were covered from the start, but
    main() was never called, so a missing import shipped a tool that crashed
    on every documented invocation. These tests call main() the way the
    README tells a user to.
    """

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / 'main.tf').write_text(TF, encoding='utf-8')
        self.addCleanup(self._tmp.cleanup)

    def _run(self, argv):
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ctv.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_main_scans_a_compliant_directory(self):
        code, out, _err = self._run([str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn('Cost tag validator', out)

    def test_main_json_output_is_valid_json(self):
        code, out, _err = self._run([str(self.root), '--json'])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload['resources_scanned'], 1)
        self.assertEqual(payload['resources_fully_tagged'], 1)

    def test_main_report_output_is_one_line(self):
        code, out, _err = self._run([str(self.root), '--report'])
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 1)
        self.assertIn('attributable', out)

    def test_main_reports_a_non_compliant_directory(self):
        (self.root / 'bad.tf').write_text(TF_MISSING, encoding='utf-8')
        code, out, _err = self._run([str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn('Missing or invalid keys', out)

    def test_main_fails_on_a_missing_path(self):
        """A path that does not exist is an error, not a clean scan.

        os.walk yields nothing for a missing directory, so the scan used to
        finish with zero resources and exit 0. In CI that reads as a pass.
        """
        code, out, err = self._run([str(self.root / 'does-not-exist')])
        self.assertEqual(code, 2)
        self.assertIn('not found', err.lower())
        self.assertEqual(out, '')

    def test_main_fails_on_a_file_instead_of_a_directory(self):
        target = self.root / 'main.tf'
        code, _out, err = self._run([str(target)])
        self.assertEqual(code, 2)
        self.assertIn('not a directory', err.lower())

    def test_report_line_says_key_in_the_singular(self):
        (self.root / 'case.tf').write_text(
            TF.replace('owner       = "team-payments"',
                       'owner       = "Team-Payments"'), encoding='utf-8')
        code, out, _err = self._run([str(self.root), '--report'])
        self.assertIn('Case conflicts on 1 key:', out)
        self.assertNotIn('1 keys', out)

    def test_report_line_says_keys_in_the_plural(self):
        (self.root / 'case.tf').write_text(
            TF.replace('owner       = "team-payments"',
                       'owner       = "Team-Payments"'), encoding='utf-8')
        (self.root / 'case2.tf').write_text(
            TF.replace('service     = "checkout-api"',
                       'service     = "Checkout-Api"'), encoding='utf-8')
        code, out, _err = self._run([str(self.root), '--report'])
        self.assertIn('Case conflicts on 2 keys:', out)


class TestReadmeMatchesTheTool(unittest.TestCase):
    """The README quotes the tool's output.

    The wording used to drift away from the code without anybody noticing,
    so these checks tie the quoted text to what the tool actually prints.
    """

    @classmethod
    def setUpClass(cls):
        cls.readme = (Path(__file__).parent / 'README.md').read_text(encoding='utf-8')

    def test_readme_quotes_every_fixed_line_the_tool_prints(self):
        for line in ('Cost tag validator',
                     '  Tagged resources found  ',
                     '  Fully compliant         ',
                     '  Attributable            ',
                     '  Missing or invalid keys',
                     '  Case conflicts (these split your reports)',
                     '  Shared resources need a split method agreed with finance,'):
            self.assertIn(line, self.readme)

    def test_readme_quotes_the_report_wording_the_tool_uses(self):
        for phrase in ('carry the full 5-key taxonomy',
                       'Case conflicts on 1 key:',
                       'resources are missing keys.',
                       'Tool: https://github.com/rahmankhanjohn/cost-tag-validator'):
            self.assertIn(phrase, self.readme)

    def test_readme_test_badge_matches_the_real_test_count(self):
        suite = unittest.defaultTestLoader.loadTestsFromModule(
            sys.modules[__name__])
        count = suite.countTestCases()
        self.assertIn('tests-%d%%20passing' % count, self.readme)


if __name__ == '__main__':
    unittest.main()
