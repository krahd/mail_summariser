"""No account, backend, external service or test dependency is required."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.bridge_mail_fixture import MAX_REQUEST_BYTES, handle


def request(operation, **values):
    return handle(json.dumps({'protocol': 1, 'operation': operation, **values}).encode())


class FixtureTests(unittest.TestCase):
    def test_health(self):
        result = request('health')
        self.assertTrue(result['ok'])
        self.assertEqual(result['source'], 'synthetic')
        self.assertFalse(result['live_access'])
        self.assertFalse(result['write_access'])

    def test_search_and_minimal_disclosure(self):
        result = request('search', query='WORKSHOP')
        self.assertEqual([m['id'] for m in result['messages']], ['fixture-001', 'fixture-002'])
        self.assertTrue(all('body' not in m for m in result['messages']))
        self.assertFalse(result['truncated'])

    def test_unread_and_truncation(self):
        result = request('list_unread', limit=1)
        self.assertEqual([m['id'] for m in result['messages']], ['fixture-002'])
        self.assertTrue(result['truncated'])

    def test_thread_order(self):
        result = request('get_thread', thread_id='thread-001')
        self.assertTrue(result['found'])
        self.assertEqual([m['id'] for m in result['messages']], ['fixture-001', 'fixture-002'])
        self.assertIn('fictional', result['messages'][1]['body'])

    def test_empty_results(self):
        self.assertEqual(request('search', query='nonexistent')['messages'], [])
        result = request('get_thread', thread_id='unknown')
        self.assertFalse(result['found'])
        self.assertEqual(result['messages'], [])

    def test_reject_live_and_mutating_operations(self):
        for operation in ['send', 'archive', 'mark_read', 'get_attachments', 'open_outlook', 'live', 'shell']:
            with self.subTest(operation=operation):
                self.assertFalse(request(operation)['ok'])

    def test_reject_authority_parameters(self):
        for key in ['account', 'path', 'url', 'source', 'provider', 'command', 'include_body']:
            with self.subTest(key=key):
                self.assertFalse(request('search', query='workshop', **{key: 'sentinel'})['ok'])

    def test_reject_bad_schema(self):
        for value in [True, 0, -1, 11, 1.5, '1', None]:
            self.assertFalse(request('list_unread', limit=value)['ok'])
        for query in ['', ' ', 'x' * 161, [], None]:
            self.assertFalse(request('search', query=query)['ok'])
        self.assertFalse(request('get_thread', thread_id=[] )['ok'])
        self.assertFalse(handle(b'{"protocol":true,"operation":"health"}')['ok'])
        self.assertFalse(handle(b'{"protocol":1,"operation":[]}')['ok'])

    def test_reject_malformed_and_bounded_input(self):
        for raw in [b'', b'\xff', b'[]', b'{', b' ' * (MAX_REQUEST_BYTES + 1),
                    b'{"protocol":1,"operation":"health","operation":"search"}',
                    b'{"protocol":1,"operation":"health","value":NaN}',
                    b'[' * 1500 + b']' * 1500]:
            self.assertFalse(handle(raw)['ok'])

    def test_no_input_echo(self):
        sentinel = 'arbitrary-private-text'
        for result in [request('search', query=sentinel), request('health', extra=sentinel),
                       request('get_thread', thread_id=sentinel)]:
            self.assertNotIn(sentinel, json.dumps(result))

    def test_cli_ignores_live_environment(self):
        script = Path(__file__).resolve().parents[1] / 'scripts' / 'bridge_mail_fixture.py'
        env = {**os.environ, 'MAIL_SUMMARISER_DEMO': 'false',
               'MAIL_SUMMARISER_IMAP_PASSWORD': 'fake-secret',
               'HOME': '/nonexistent-fixture-home'}
        proc = subprocess.run([sys.executable, str(script)], input=b'{"protocol":1,"operation":"health"}',
                              capture_output=True, env=env, timeout=5)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stderr, b'')
        self.assertFalse(json.loads(proc.stdout)['live_access'])
        self.assertNotIn(b'fake-secret', proc.stdout)
        bad = subprocess.run([sys.executable, str(script), '--live'], input=b'',
                             capture_output=True, env=env, timeout=5)
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(json.loads(bad.stdout)['ok'])


if __name__ == '__main__':
    unittest.main()
