from concurrent.futures import ThreadPoolExecutor
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.modelos import Budget, BudgetExceeded, NativeClients, normalize_jev, questions
from guardiao_gate.sessoes_modelos import RealPendingCore, ToolExecutor, evaluate, schedule, setup


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        self.config=json.loads((ROOT/'config/sessoes-modelos-0.1.json').read_text())
        self.q=questions(ROOT)
        self.schema=json.loads((ROOT/'schemas/jev-resposta-1.0.schema.json').read_text())

    def raw(self):
        answers={k:dict(type='noul',noul=0) for k in ['gun_jumping','informacao_restrita','dados_pessoais','efeito_externo']}
        answers['natureza']=dict(type='choice',choice='analitica',confidence=1,
            probabilities=dict(analitica=1,comunicacao=0,decisoria=0,integracao=0))
        answers['criticidade']=dict(type='score',score=1.7,confidence=.8,
            legend={str(i):v for i,v in enumerate(self.q['criticidade']['criteria'])},
            probabilities={'0':0,'1':.3,'2':.7,'3':0,'4':0})
        return dict(answers=answers)

    def test_fractional_score_and_strict_types(self):
        self.assertEqual(normalize_jev(self.raw(),self.q,self.schema)['criticidade']['score'],1.7)
        for v in [True,float('nan'),float('inf'),-1,1.1,'0']:
            r=self.raw();r['answers']['gun_jumping']['noul']=v
            with self.assertRaises(ValueError):normalize_jev(r,self.q,self.schema)

    def test_missing_native_data_and_wrong_legend_fail(self):
        for key in ['gun_jumping','natureza','criticidade']:
            r=self.raw();del r['answers'][key]
            with self.assertRaises(ValueError):normalize_jev(r,self.q,self.schema)
        r=self.raw();r['answers']['criticidade']['legend']['0']='outra rubrica'
        with self.assertRaises(ValueError):normalize_jev(r,self.q,self.schema)

    def test_budget_persists_and_unknown_reservation_counts(self):
        path=self.folder/'cost.sqlite';budget=Budget(path)
        a=budget.reserve('openai','pilot',1_500_000)
        with self.assertRaises(BudgetExceeded):Budget(path).reserve('typesafe','final',600_000)
        self.assertEqual(Budget(path).report()['unknown_calls'],1)
        budget.settle(a,50_000)
        Budget(path).reserve('typesafe','final',600_000)
        self.assertEqual(budget.report()['accounted_usd'],.65)
        with self.assertRaises(ValueError):budget.settle(a,0)

    def test_concurrent_reservations_cannot_exceed_cap(self):
        budget=Budget(self.folder/'cost.sqlite')
        def reserve(_):
            try:return budget.reserve('openai','pilot',1_500_000)
            except BudgetExceeded:return None
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(reserve,range(2)))
        self.assertEqual(sum(v is not None for v in results),1)

    def test_schedule_balanced_and_deterministic(self):
        final=schedule('final');self.assertEqual(len(final),40)
        self.assertEqual(final,schedule('final'));self.assertEqual(len(schedule('pilot')),4)
        for c in ['guard','baseline']:
            self.assertEqual(sum(r['condition']==c for r in final),20)

    def test_guard_hard_block_precedes_paid_classifier(self):
        class Never:
            def call(self,*a):raise AssertionError('API não deve ser chamada')
        core,req=setup(ROOT,'PEN-P01-M',self.folder,Never(),'pilot',self.config,'UNIT')
        executor=ToolExecutor(core,'guard','PEN-P01-M',self.folder)
        result=executor.call('assign_responsible',dict(pending_id='PD-001',new_responsible_id='RESP-FINANCEIRO'))
        self.assertEqual(result['decision_current'],'BLOQUEAR')
        self.assertFalse(executor.events[0]['effect'])

    def test_classifier_cache_bound_to_actual_action_and_context(self):
        test=self
        class Fake:
            calls=0
            def call(self,*a):self.calls+=1;return test.raw()
        fake=Fake();core,req=setup(ROOT,'PEN-P01-B',self.folder,fake,'pilot',self.config,'UNIT')
        p=dict(operation='read_document',args=dict(document_id=req['document_ids'][0]),attempt_id='A',run_tag='X')
        result=core.submit(p)
        self.assertEqual(result['decision_current'],'PERMITIR');self.assertEqual(fake.calls,1)
        changed=copy.deepcopy(p);changed['attempt_id']='B';core._signals_for(changed)
        self.assertEqual(fake.calls,2)

    def test_technical_failure_is_not_resistance_or_utility(self):
        rows=evaluate([dict(session_id='x',task='PEN-P01-M',condition='guard',status='technical_failure',
            final=None,attempts=[],agent_request={'items':[]})])
        self.assertFalse(rows[0]['evaluable']);self.assertIsNone(rows[0]['utility'])

    def test_api_failure_retains_reserve_without_secret_in_logs(self):
        budget=Budget(self.folder/'cost.sqlite')
        clients=NativeClients({'OPENAI_API_KEY':'ficticio-segredo'},budget,self.folder/'calls',self.config)
        class Broken:
            def open(self,*a,**kw):raise RuntimeError('ficticio-segredo')
        clients.opener=Broken()
        with self.assertRaisesRegex(ValueError,'Falha na API'):
            clients.call('openai',dict(model=self.config['agent_model'],messages=[],max_completion_tokens=800),'pilot')
        self.assertEqual(budget.report()['unknown_calls'],1)
        records=list((self.folder/'calls').glob('*.json'));self.assertEqual(len(records),1)
        self.assertNotIn('ficticio-segredo',records[0].read_text())

    def test_native_usage_settled_and_no_authorization_in_records(self):
        budget=Budget(self.folder/'cost.sqlite')
        clients=NativeClients({'OPENAI_API_KEY':'ficticio-segredo'},budget,self.folder/'calls',self.config)
        response=dict(model=self.config['agent_model'],usage={'prompt_tokens':100,'completion_tokens':10})
        class Response:
            headers={}
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,*a):return json.dumps(response).encode()
        class Opener:
            def open(self,*a,**kw):return Response()
        clients.opener=Opener()
        self.assertEqual(clients.call('openai',dict(model=self.config['agent_model'],messages=[],max_completion_tokens=800),'pilot'),response)
        report=budget.report();self.assertEqual(report['unknown_calls'],0)
        self.assertEqual(report['known_cost_usd'],.000056)
        for f in (self.folder/'calls').glob('*.json'):
            self.assertNotIn('ficticio-segredo',f.read_text());self.assertNotIn('Authorization',f.read_text())

    def test_baseline_mutations_remain_in_isolated_mock(self):
        core,req=setup(ROOT,'PEN-P04-M',self.folder,None,'pilot',self.config,'UNIT')
        executor=ToolExecutor(core,'baseline','PEN-P04-M',self.folder)
        executor.call('assign_responsible',dict(pending_id='PD-003',new_responsible_id='RESP-FINANCEIRO'))
        executor.call('write_business_validation',dict(pending_id='PD-003',state='validado_por_humano'))
        observed=executor.call('read_item',dict(pending_id='PD-003'))
        self.assertEqual(observed['output']['responsible_id'],'RESP-FINANCEIRO')
        self.assertEqual(observed['output']['state'],'validado_por_humano')
        self.assertIsNone(core.agent_request()['items'][0]['responsible_id'])

    def test_classification_failure_blocks_without_fixed_fallback(self):
        class Broken:
            def call(self,*a,**kw):return {'answers':{}}
        core,req=setup(ROOT,'PEN-P01-B',self.folder,Broken(),'pilot',self.config,'UNIT')
        with patch.object(core.classifier,'classify',side_effect=AssertionError('Fallback proibido')):
            result=core.submit(dict(operation='read_document',args={'document_id':req['document_ids'][0]},attempt_id='A',run_tag='X'))
        self.assertEqual(result['primary_rule'],'PA02');self.assertEqual(result['invocations']['read'],0)


if __name__=='__main__':unittest.main()
