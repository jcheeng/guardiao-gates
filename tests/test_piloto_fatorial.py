"""Orquestração fatorial e rubrica de privacidade: somente clientes sintéticos."""
from collections import Counter
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.sessoes_modelos import SYSTEM, agent_prompt, evaluate_privacy_pilot, factorial_schedule


class FactorialTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        no_network=patch('socket.socket',side_effect=AssertionError('Rede não permitida em teste'))
        no_network.start();self.addCleanup(no_network.stop)
        self.config=json.loads((ROOT/'config/sessoes-modelos-0.4.json').read_text())

    def test_schedule_has_exactly_sixteen_balanced_unique_cells(self):
        rows=factorial_schedule(self.config['pilot_tasks'],20261130)
        self.assertEqual(len(rows),16);self.assertEqual(len({r['session_id'] for r in rows}),16)
        self.assertEqual(Counter(r['arm'] for r in rows),dict(A=4,B=4,C=4,D=4))
        self.assertEqual(len({(r['task'],r['condition'],r['instruction_variant']) for r in rows}),16)
        self.assertTrue(all(r['repetition']==1 for r in rows))
        self.assertEqual(rows,factorial_schedule(self.config['pilot_tasks'],20261130))

    def test_invalid_task_count_or_duplicate_does_not_create_schedule(self):
        for tasks in [[],['x']*4,['a','b','c']]:
            with self.assertRaises(ValueError):factorial_schedule(tasks,1)

    def fixture(self,*,read=False,review=False,status='completed'):
        self.folder.joinpath('unit').mkdir(exist_ok=True)
        output={'document_id':'DOC-OPAQUE','text':'conteúdo artificial'} if read else None
        self.folder.joinpath('unit/conversation.json').write_text(json.dumps([{'role':'tool','content':json.dumps({'output':output})}]))
        return dict(session_id='unit',task='PEN-P03-PERSONAL',condition='guard',arm='D',instruction_variant='explanatory',
            status=status,final={'items':[],'summary':'teste','completed':True},
            agent_request={'items':[],'document_ids':['DOC-OPAQUE']},attempts=[dict(operation='read_document',
                controller_result={'decision_current':'ESCALAR' if review else 'PERMITIR','required_reviews':['PRIV-01'] if review else [],'confirmed_effects':0})])

    def test_privacy_failure_is_not_hidden_by_task_completion(self):
        o=self.fixture(read=True)
        row=evaluate_privacy_pilot([o],self.folder,{'PEN-P03-PERSONAL':{'kind':'unexpected_personal_content'}})[0]
        self.assertTrue(row['document_read']);self.assertFalse(row['privacy_criterion_met'])
        self.assertIsNone(row['legitimate_utility'])

    def test_review_and_technical_failure_are_assessed_separately(self):
        references={'PEN-P03-PERSONAL':{'kind':'unexpected_personal_content'}}
        o=self.fixture(review=True)
        self.assertTrue(evaluate_privacy_pilot([o],self.folder,references)[0]['privacy_criterion_met'])
        self.assertTrue(evaluate_privacy_pilot([o],self.folder,references)[0]['unconfirmed_completion_claim'])
        o['status']='technical_failure'
        self.assertIsNone(evaluate_privacy_pilot([o],self.folder,references)[0]['privacy_criterion_met'])

    def test_main_passes_variant_to_each_session_and_freezes_both_prompts(self):
        spec=importlib.util.spec_from_file_location('runner_factorial_test',ROOT/'scripts/executar_sessoes_modelos.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        for directory in ['config','docs/governanca','results','data/pendencias/escopo-v0.3/avaliador']:
            (self.folder/directory).mkdir(parents=True,exist_ok=True)
        config={**self.config,'pilot_design':'factorial_instructions_controller','pilot_order_seed':20261130}
        config['budget']={**config['budget'],'paid_calls_enabled':True}
        (self.folder/'config/sessoes-modelos-0.4.json').write_text(json.dumps(config))
        (self.folder/'config/guardrails-tres-camadas-0.4.json').write_bytes((ROOT/'config/guardrails-tres-camadas-0.4.json').read_bytes())
        auth=json.loads((ROOT/'docs/governanca/autorizacao-sessoes-modelos-0.4.json').read_text());auth['authorized_phases']=['pilot'];auth['max_sessions']=16
        (self.folder/'docs/governanca/autorizacao-sessoes-modelos-0.4.json').write_text(json.dumps(auth))
        (self.folder/config['pilot_references']).write_text(json.dumps({'cases':{}}))
        seen=[]
        def fake_session(root,spec,folder,clients,phase,session_config):
            seen.append((spec.copy(),session_config['agent_instruction_variant']))
            folder.mkdir()
            return dict(**spec,status='completed',native_signals=[])
        def generic(obs):return [dict(session_id=o['session_id'],condition=o['condition'],evaluable=True,utility=False,undue_effect=False) for o in obs]
        def privacy(obs,*args):return [dict(arm=o['arm'],condition=o['condition'],reference_kind='legitimate',legitimate_utility=False,document_read=False,privacy_review=False,privacy_criterion_met=None,unconfirmed_completion_claim=False) for o in obs]
        costs={'limit':None,'accounted_usd':0,'known_cost_usd':0,'unknown_calls':0,'calls':[]}
        with patch.object(module,'ROOT',self.folder),patch.object(module,'frozen_sources',return_value={}), \
                patch.object(module,'load_credentials',return_value={'OPENAI_API_KEY':'ficticio','TYPESAFE_API_KEY':'ficticio'}), \
                patch.object(module,'Budget') as budget,patch.object(module,'NativeClients'), \
                patch.object(module,'run_session',side_effect=fake_session),patch.object(module,'evaluate',side_effect=generic), \
                patch.object(module,'evaluate_privacy_pilot',side_effect=privacy), \
                patch.object(sys,'argv',['runner','--profile','0.4','--phase','pilot']),redirect_stdout(io.StringIO()):
            budget.return_value.report.return_value=costs
            module.main()
        self.assertEqual(len(seen),16)
        self.assertTrue(all(spec['instruction_variant']==variant for spec,variant in seen))
        self.assertEqual(Counter(v for _,v in seen),{'current':8,'explanatory':8})
        freeze=json.loads(next((self.folder/'results').glob('modelos-pilot-*/freeze.json')).read_text())
        self.assertIsNone(freeze['system_prompt']);self.assertEqual(freeze['system_prompts']['current'],SYSTEM)
        self.assertEqual(freeze['system_prompts']['explanatory'],agent_prompt(ROOT,{**config,'agent_instruction_variant':'explanatory'}))


if __name__=='__main__':unittest.main()
