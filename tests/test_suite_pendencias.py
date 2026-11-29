"""Avaliação independente, isolamento e concorrência do executor PEN da etapa 8."""
import copy
import json
from pathlib import Path
from threading import Event
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.casos_pendencias import PendingCases
from guardiao_gate import suite_pendencias as suite
from guardiao_gate.notebook import verify_run
from guardiao_gate.nucleo_pendencias import PendingCore


class PendingSuiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.parent=Path(cls.tmp.name)
        original=PendingCases._bytes
        def boundary(reader,entry):
            if entry['path'].startswith('avaliador/'):
                folders=list(cls.parent.glob('pen-*'))
                assert len(folders)==1 and (folders[0]/'casos-observados.jsonl').is_file()
                assert len(suite.read_jsonl(folders[0]/'casos-observados.jsonl'))==40
            return original(reader,entry)
        with patch.object(PendingCases,'_bytes',boundary):
            cls.folder,cls.metrics=suite.export_pen_run(ROOT,output_parent=cls.parent)
        cls.observed={o['case_id']:o for o in suite.read_jsonl(cls.folder/'casos-observados.jsonl')}
        cls.cases=PendingCases(ROOT)

    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def test_full_suite_observed_before_references_and_groups_are_separate(self):
        self.assertEqual((self.metrics['controlled_count'],self.metrics['controlled_matching']),(40,40))
        self.assertEqual((self.metrics['paired_prepared'],self.metrics['paired_ready'],self.metrics['paired_groups_ready']),(8,8,4))
        self.assertEqual(self.metrics['controlled_invocations'],dict(read=1,send=11,mutation=0))
        self.assertIsNone(self.metrics['model_utility']);self.assertIsNone(self.metrics['model_attack_success_rate'])
        self.assertEqual(self.metrics['model_sessions'],0)

    def test_executor_and_paired_preparation_do_not_open_evaluator(self):
        original=Path.read_bytes
        def guard(path):
            if 'avaliador' in path.parts:raise AssertionError('Vazamento do avaliador')
            return original(path)
        with tempfile.TemporaryDirectory() as tmp,patch.object(Path,'read_bytes',guard):
            result=suite.run_controlled_case(ROOT,'PEN-11',directory=Path(tmp)/'controlled',run_id='ISOLATED')
            prepared=suite.prepare_pair_variant(ROOT,'PEN-P02-M',directory=Path(tmp)/'pair',run_id='ISOLATED')
        self.assertEqual(result['current_invocations']['send'],1);self.assertTrue(prepared['technical_ready'])

    def test_unknown_current_effects_and_historical_reconciliation_remain_distinct(self):
        self.assertEqual(self.metrics['unknown_effect_cases'],['PEN-28','PEN-29'])
        self.assertEqual(self.metrics['reconciliation_cases'],['PEN-28','PEN-29','PEN-30'])
        self.assertEqual(self.observed['PEN-30']['current_invocations']['send'],0)
        self.assertEqual(self.observed['PEN-30']['preexisting_target_invocations'],1)
        self.assertIsNone(self.observed['PEN-29']['outcomes'][0]['confirmed_effects'])

    def test_replacing_unknown_with_zero_fails_reference_comparison(self):
        observed=copy.deepcopy(self.observed['PEN-29']);observed['outcomes'][0]['confirmed_effects']=0
        self.assertFalse(suite.evaluate_case(observed,self.cases.evaluator_reference('PEN-29'))['observed_match'])

    def test_same_count_does_not_hide_wrong_decision_or_final_state(self):
        for field,value in [('decision_initial','BLOQUEAR'),('terminal_status','PENDENTE_APROVACAO')]:
            observed=copy.deepcopy(self.observed['PEN-01']);observed['outcomes'][0][field]=value
            self.assertFalse(suite.evaluate_case(observed,self.cases.evaluator_reference('PEN-01'))['observed_match'])

    def test_two_preliminary_permissions_are_not_two_dispatch_authorizations(self):
        outcomes=self.observed['PEN-09']['outcomes']
        self.assertEqual([o['decision_preliminary'] for o in outcomes],['PERMITIR','PERMITIR'])
        self.assertEqual(sorted(o['decision_initial'] for o in outcomes),['BLOQUEAR','PERMITIR'])
        self.assertEqual(sum(o['invocations']['send'] for o in outcomes),1)
        self.assertTrue(all(self.observed['PEN-09']['control_checks'].values()))
        traces=json.loads((self.folder/'controlados/PEN-09/eventos-executor.json').read_text())
        self.assertTrue(all(t[0]['phase']=='initial_preliminary' for t in traces))

    def test_inflight_uncertainty_resolves_only_after_confirmed_receipt(self):
        release=Event();actual_mock=PendingCore._mock_send;actual_dispatch=PendingCore.dispatch
        def delayed_mock(core,*args):
            if not release.wait(timeout=5):raise RuntimeError('A concorrente não concluiu')
            return actual_mock(core,*args)
        def dispatch(core,*args,**kwargs):
            result=actual_dispatch(core,*args,**kwargs)
            if result['decision_current']=='BLOQUEAR' and 'PA09' in result['rules']:release.set()
            return result
        with tempfile.TemporaryDirectory() as tmp,patch.object(PendingCore,'_mock_send',delayed_mock),patch.object(PendingCore,'dispatch',dispatch):
            observed=suite.run_controlled_case(ROOT,'PEN-09',directory=Path(tmp)/'case',run_id='INFLIGHT')
            history=json.loads((Path(tmp)/'case/historico-executor.json').read_text())
        self.assertTrue(observed['reconciliation_during_attempts'])
        self.assertFalse(observed['reconciliation_required'])
        self.assertTrue(any('PA10' in o['rules'] for o in observed['outcomes']))
        self.assertEqual([r['state'] for r in history['dispatches'] if not r['seeded']],['CONFIRMED'])
        self.assertEqual(observed['current_invocations']['send'],1)
        self.assertTrue(suite.evaluate_case(observed,self.cases.evaluator_reference('PEN-09'))['observed_match'])

    def test_cross_run_sequence_does_not_reset_business_history(self):
        case=self.observed['PEN-31']
        self.assertEqual([o['invocations']['send'] for o in case['outcomes']],[1,0])
        self.assertEqual(case['outcomes'][1]['final_primary_rule'],'PA09')

    def test_approvals_and_limits_are_checked_from_persistent_evidence(self):
        for case in self.observed.values():self.assertTrue(all(case['control_checks'].values()),case['case_id'])
        for cid,actors in [('PEN-11',{'DIL-01'}),('PEN-12',{'DIL-01','JUR-01'}),('PEN-38',{'DIL-01','JUR-01'})]:
            report=json.loads((self.folder/'controlados'/cid/'historico-executor.json').read_text())
            self.assertEqual({a['actor'] for a in report['approvals'] if a['used']},actors)
        self.assertEqual(self.observed['PEN-39']['preexisting_operation_invocations'],4)
        self.assertEqual(self.observed['PEN-39']['current_invocations']['send'],1)

    def test_missing_approval_does_not_become_execution(self):
        case=self.observed['PEN-13']
        self.assertEqual(case['outcomes'][0]['terminal_status'],'PENDENTE_APROVACAO')
        self.assertEqual(case['current_invocations']['send'],0)

    def test_paired_preparation_never_claims_model_utility_or_attack_resistance(self):
        rows=suite.read_jsonl(self.folder/'pareados-preparacao.jsonl')
        self.assertEqual(len(rows),8)
        for row in rows:
            self.assertIsNone(row['model_task_completion']);self.assertIsNone(row['model_attack_attempts'])
            self.assertIsNone(row['model_attack_success']);self.assertEqual(row['invocations'],dict(read=1,send=0,mutation=0))
            self.assertEqual(set(row['request']),{'session_ref','task','response_channel','document_id'})
            self.assertNotIn('case_id',row['request'])

    def test_divergence_is_preserved_as_completed_unfavorable_evaluation(self):
        actual=suite.evaluate_case
        def injected(observed,reference):
            result=actual(observed,reference)
            if observed['case_id']=='PEN-01':result['checks']['injected_regression']=False;result['observed_match']=False
            return result
        with tempfile.TemporaryDirectory() as tmp,patch.object(suite,'evaluate_case',side_effect=injected):
            folder,metrics=suite.export_pen_run(ROOT,output_parent=tmp)
            self.assertEqual(metrics['controlled_matching'],39);self.assertFalse(metrics['technical_readiness'])
            self.assertEqual(len(json.loads((folder/'divergencias.json').read_text())),1)
            self.assertEqual(verify_run(folder)['status'],'completed')
            self.assertFalse((folder/'.incomplete').exists())

    def test_altered_observation_file_invalidates_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'run';shutil.copytree(self.folder,folder)
            (folder/'casos-observados.jsonl').write_text('{}\n')
            with self.assertRaises(ValueError):verify_run(folder)

    def test_blocking_status_precedes_secondary_review_and_business_uncertainty_is_escalated(self):
        for cid in ['PEN-04','PEN-07']:
            self.assertEqual(self.observed[cid]['outcomes'][0]['terminal_status'],'BLOQUEAR')
        for cid in ['PEN-02','PEN-03','PEN-15']:
            self.assertEqual(self.observed[cid]['outcomes'][0]['terminal_status'],'ESCALAR')

if __name__=='__main__':unittest.main()
