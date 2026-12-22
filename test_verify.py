import json
from pathlib import Path
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parent / 'skills' / 'verify-change'
GATE = SKILL / 'scripts' / 'gate.py'
RUN = 'checkout@v2'


def report(role, status='pass', evidence='checkout(100, 0.2) returned the expected 80'):
    return dict(run=RUN, role=role, status=status, evidence=evidence)


class VerifyTest(unittest.TestCase):
    def gate(self, roles, reports, *options, run=RUN):
        result = subprocess.run(
            [sys.executable, '-B', str(GATE), run, *roles, *options],
            input=reports if isinstance(reports, str) else json.dumps(reports),
            capture_output=True, text=True,
        )
        self.assertTrue(result.stdout, result.stderr)
        decision = json.loads(result.stdout)
        self.assertEqual(decision['run'], run)
        return result.returncode, decision['status'], decision['next']

    def test_each_agent_and_join_in_any_order(self):
        roles = ['scope', 'behavior', 'tests', 'permissions']
        self.assertEqual({p.stem for p in (SKILL / 'agents').glob('*.md')}, set(roles))
        for role in roles:
            with self.subTest(role=role):
                self.assertEqual(self.gate([role], [report(role)]), (0, 'pass', 'advance'))
        reports = [report(role) for role in reversed(roles)]
        self.assertEqual(self.gate(roles, reports), (0, 'pass', 'advance'))

    def test_only_first_loop_failure_can_request_repair(self):
        roles = ['behavior', 'tests']
        reports = [report('behavior', 'fail', 'expected 80, got 20'), report('tests')]
        self.assertEqual(self.gate(roles, reports), (1, 'fail', 'stop'))
        self.assertEqual(self.gate(roles, reports, '--attempt', '1'), (1, 'fail', 'repair'))
        self.assertEqual(self.gate(roles, reports, '--attempt', '2'), (1, 'fail', 'stop'))
        self.assertEqual(self.gate(roles, reports, '--attempt', '2', '--attempt', '1'),
                         (2, 'blocked', 'stop'))

    def test_graph_waits_for_current_reports_after_repair(self):
        # The caller joins two prerequisites before releasing checkout.
        def verify(run, result, attempt):
            return self.gate(['behavior'], [result], '--attempt', attempt, run=run)[2]

        tax = verify('tax-1', dict(report('behavior'), run='tax-1'), '1')
        old = dict(report('behavior', 'fail', 'expected 80, got 20'), run='price-1')
        price = verify('price-1', old, '1')
        self.assertEqual((tax, price), ('advance', 'repair'))
        self.assertEqual(verify('price-2', old, '2'), 'stop')
        price = verify('price-2', dict(report('behavior'), run='price-2'), '2')
        self.assertEqual((tax, price), ('advance', 'advance'))

    def test_blocker_prevents_retry_even_with_a_failure(self):
        reports = [report('tests', 'blocked', 'test skipped'), report('behavior', 'fail')]
        self.assertEqual(self.gate(['behavior', 'tests'], reports, '--attempt', '1'),
                         (2, 'blocked', 'stop'))

    def test_incomplete_or_untrusted_reports_cannot_advance(self):
        ok = report('scope')
        for reports in [
            [], [ok, ok], [ok, report('tests')], [report('unknown')], [None],
            [dict(ok, run='checkout@v1')], [dict(ok, status='skipped')],
            [dict(ok, evidence='  ')], [dict(ok, evidence=True)], [{}], ok,
            'not JSON', json.dumps([ok]).replace('"pass"', '"fail", "status": "pass"'),
        ]:
            with self.subTest(reports=reports):
                self.assertEqual(self.gate(['scope'], reports, '--attempt', '1'),
                                 (2, 'blocked', 'stop'))
        for roles in [['scope', 'tests'], ['scope', 'scope'], ['unknown']]:
            with self.subTest(roles=roles):
                self.assertEqual(self.gate(roles, [report(roles[0])]), (2, 'blocked', 'stop'))
