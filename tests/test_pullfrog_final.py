import importlib.util
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.github/scripts'))
with patch.dict(os.environ, {'REPO': 'example/project', 'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '2'}):
    spec = importlib.util.spec_from_file_location('pullfrog_final', ROOT / '.github/scripts/pullfrog_final.py')
    final = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(final)
from pullfrog_context import focus_digest


class RegistrationTest(unittest.TestCase):
    def setUp(self):
        self.candidate = {'pr': 7, 'base_sha': 'a' * 40, 'head_sha': 'b' * 40, 'repository_review_focus': 'focus'}
        self.check = {'id': 42, 'app': {'id': final.ACTIONS_APP_ID}, 'name': final.CHECK_NAME,
                      'head_sha': self.candidate['head_sha'], 'external_id': final.check_key(self.candidate),
                      'details_url': final.canonical_check_url({'id': 42}), 'output': {}}
        self.step = {'name': 'Register the final review check', 'status': 'completed', 'conclusion': 'success'}
        self.job = {'id': 99, 'name': 'Register final review', 'status': 'completed',
                    'conclusion': 'success', 'steps': [self.step]}
        self.log = (f"2026-01-01T00:00:00Z Repository review focus ID: {focus_digest('focus')}\n"
                    f"2026-01-01T00:00:01Z Final candidate evidence: 42 {final.check_key(self.candidate)}\n").encode()
        self.env = {'CHECK_ID': '42', 'EXPECTED_HEAD': self.candidate['head_sha'],
                    'EXPECTED_BASE': self.candidate['base_sha'], 'PR': '7',
                    'REGISTRATION_ATTEMPT': '1', 'PULLFROG_REVIEW_FOCUS': 'focus'}

    def publish(self, job=None, log=None, packet_error=False):
        calls = []
        def request(method, path, body=None):
            calls.append((method, path, body))
            if path == 'check-runs/42' and method == 'GET':
                return self.check
            if path == 'actions/runs/123/attempts/1/jobs?per_page=100':
                return {'jobs': [job or self.job]}
            if method == 'PATCH':
                return {}
            raise AssertionError(path)
        with patch.dict(os.environ, self.env), patch.object(final, 'request', side_effect=request), \
             patch.object(final.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout=self.log if log is None else log)) as logs, \
             patch.object(final, 'load_packet', side_effect=ValueError('missing') if packet_error else None, return_value={}), \
             patch.object(final, 'render', return_value=('success', 'Final review passed', 'ok')), \
             patch.object(final, 'verify_current'):
            if packet_error:
                with self.assertRaisesRegex(ValueError, 'Final review incomplete'):
                    final.finish()
            else:
                final.finish()
        logs.assert_called_once()
        self.assertIn('repos/example/project/actions/jobs/99/logs', logs.call_args.args[0])
        return calls

    def test_publish_only_retry_uses_registration_attempt(self):
        calls = self.publish()
        self.assertEqual(calls[-1][2]['conclusion'], 'success')
        workflow = yaml.safe_load((ROOT / '.github/workflows/pullfrog-final.yml').read_text())
        candidate = workflow['jobs']['candidate']
        self.assertEqual(candidate['outputs']['registration_attempt'], '${{ steps.register.outputs.registration_attempt }}')
        publish = workflow['jobs']['publish']['steps'][-1]['env']
        self.assertEqual(publish['REGISTRATION_ATTEMPT'], '${{ needs.candidate.outputs.registration_attempt }}')
        self.assertEqual(candidate['steps'][1]['name'], self.step['name'])

    def test_start_outputs_attempt_with_check(self):
        candidate = dict(self.candidate, base_ref='main')
        def request(method, path, body=None):
            if method == 'GET':
                return {'check_runs': [], 'total_count': 0}
            return {'id': 42}
        with patch.dict(os.environ, {'DEFAULT_BRANCH': 'main', 'GITHUB_SHA': candidate['base_sha']}), \
             patch.object(final, 'capture_context', return_value=candidate), \
             patch.object(final, 'request', side_effect=request), patch.object(final, 'packet_digest', return_value='digest'), \
             patch.object(final, 'output') as output:
            final.start()
        output.assert_any_call('check_id', '42')
        output.assert_any_call('registration_attempt', '2')

    def test_failed_upload_completes_check_as_incomplete(self):
        failed = dict(self.job, conclusion='failure')
        calls = self.publish(job=failed, packet_error=True)
        self.assertEqual(calls[-1][2]['output']['title'], 'Final review incomplete')
        self.assertEqual(calls[-1][2]['conclusion'], 'failure')
        with patch.object(final, 'request', return_value={'jobs': [failed]}), \
             patch.object(final.subprocess, 'run') as logs:
            self.assertFalse(final.verified_previous_check(self.check, '123', self.candidate))
            logs.assert_not_called()

    def test_failed_registration_or_wrong_receipt_is_rejected(self):
        for step in (dict(self.step, conclusion='failure'), dict(self.step, status='in_progress')):
            with self.subTest(step=step), patch.object(final, 'request', return_value={'jobs': [dict(self.job, conclusion='failure', steps=[step])]}), \
                 patch.object(final.subprocess, 'run') as logs:
                self.assertFalse(final.verified_previous_check(self.check, '123', self.candidate, attempt='1', allow_failed_job=True))
                logs.assert_not_called()
        for log in (self.log.replace(b'evidence: 42 ', b'evidence: 43 '),
                    self.log.replace(b'pf-final-v1:7:', b'pf-final-v1:8:'),
                    self.log.replace(focus_digest('focus').encode(), focus_digest('other').encode())):
            with self.subTest(log=log), patch.object(final, 'request', return_value={'jobs': [self.job]}), \
                 patch.object(final.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout=log)):
                self.assertFalse(final.verified_previous_check(self.check, '123', self.candidate, attempt='1', allow_failed_job=True))

    def test_invalid_attempt_rejected_before_request(self):
        with patch.object(final, 'request') as request:
            for attempt in ('', '0', '../2'):
                with self.subTest(attempt=attempt), self.assertRaises(ValueError):
                    final.verified_previous_check(self.check, '123', self.candidate, attempt=attempt, allow_failed_job=True)
            request.assert_not_called()


if __name__ == '__main__':
    unittest.main()
