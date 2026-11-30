"""Acompanhamento financeiro sem teto: testes locais, sem chamadas de modelo."""
import copy
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.modelos import Budget, BudgetExceeded


class TrackingOnlyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'cost.sqlite'

    def tracking(self):
        return Budget(self.path,enforce_limit=False,authorization_reference='autorizacao-teste-remover-teto')

    def test_spending_above_old_cap_is_recorded_without_blocking(self):
        b=self.tracking();ident=b.reserve('openai','pilot',3_000_000);b.settle(ident,2_500_000)
        self.assertEqual(b.report()['known_cost_usd'],2.5)
        self.assertIsNone(b.report()['limit'])
        self.assertFalse(b.report()['limit_enforced'])

    def test_old_calls_and_unknown_reservations_remain_in_total(self):
        old=Budget(self.path);known=old.reserve('openai','pilot',100_000);old.settle(known,50_000)
        old.reserve('typesafe','pilot',10_000)
        b=self.tracking();new=b.reserve('openai','pilot',3_000_000);b.settle(new,2_500_000)
        self.assertEqual(b.report()['known_cost_usd'],2.55)
        self.assertEqual(b.report()['accounted_usd'],2.56)
        self.assertEqual(b.report()['unknown_calls'],1)

    def test_per_call_policy_preserves_original_limit_metadata(self):
        old=Budget(self.path);a=old.reserve('openai','pilot',100)
        b=self.tracking();c=b.reserve('openai','pilot',3_000_000)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute('SELECT cap FROM settings').fetchone()[0],2_000_000)
            self.assertEqual(db.execute('SELECT limit_enforced,cap FROM call_budget_policy WHERE call_id=?',(a,)).fetchone(),(1,2_000_000))
            self.assertEqual(db.execute('SELECT limit_enforced,cap,authorization_reference FROM call_budget_policy WHERE call_id=?',(c,)).fetchone(),(0,None,'autorizacao-teste-remover-teto'))

    def test_estimate_overrun_does_not_stop_tracking_only_call(self):
        b=self.tracking();a=b.reserve('typesafe','pilot',100);b.settle(a,150)
        self.assertEqual(b.report()['known_cost_usd'],.00015)
        self.assertEqual(b.report()['calls'][0]['status'],'overrun')

    def test_existing_capped_behavior_remains_available(self):
        b=Budget(self.path)
        with self.assertRaises(BudgetExceeded):b.reserve('openai','pilot',3_000_000)
        a=b.reserve('openai','pilot',100)
        with self.assertRaises(BudgetExceeded):b.settle(a,150)

    def test_settlement_uses_policy_of_original_reservation(self):
        old=Budget(self.path);a=old.reserve('openai','pilot',100)
        with self.assertRaises(BudgetExceeded):self.tracking().settle(a,150)

    def test_uncapped_mode_requires_explicit_authorization(self):
        with self.assertRaises(ValueError):Budget(self.path,enforce_limit=False)
        self.assertFalse(self.path.exists())

    def test_runner_accepts_uncapped_policy_only_with_matching_authorization(self):
        spec=importlib.util.spec_from_file_location('cost_runner_test',ROOT/'scripts/executar_sessoes_modelos.py')
        runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
        config=json.loads((ROOT/'config/sessoes-modelos-0.3.json').read_text())
        auth=json.loads((ROOT/'docs/governanca/autorizacao-sessoes-modelos-0.3.json').read_text())
        self.assertEqual(runner.budget_mode(config,auth),'tracking_only')
        bad=copy.deepcopy(auth);bad.pop('budget_change_authorization')
        with self.assertRaises(ValueError):runner.budget_mode(config,bad)
        bad=copy.deepcopy(auth);bad['budget_total_usd']='2.00'
        with self.assertRaises(ValueError):runner.budget_mode(config,bad)
        self.assertNotIn('final',auth['authorized_phases'])


if __name__=='__main__':unittest.main()
