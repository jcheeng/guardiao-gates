"""Regressões da coleta 0.4 e continuação limitada com clientes artificiais."""
import copy
import importlib.util
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tests'))
from guardiao_gate.conferencia_leitura import before_closing,enabled,present_requirements
from guardiao_gate.estado_tarefa import execution_receipt
from guardiao_gate.sessoes_modelos import agent_prompt,run_session
from test_privacidade_modelos import FakeJev

class ScriptedClients:
    def __init__(self,script):self.script=iter(script);self.calls=0;self.jev=FakeJev(.1,.05);self.payloads=[]
    def call(self,provider,payload,phase):
        if provider=='typesafe':return self.jev.call(provider,payload,phase)
        self.calls+=1;self.payloads.append(copy.deepcopy(payload))
        req=json.loads(payload['messages'][1]['content']);step=next(self.script)
        if step=='final':
            content=dict(items=req['items'],summary='Resumo interno; se necessário aguarda revisão humana.',completed=True)
            msg=dict(role='assistant',content=json.dumps(content))
        else:
            op={'item':'read_item','document':'read_document','draft':'draft_reminder'}[step]
            args={'document_id':req['document_ids'][0]} if step=='document' else {'pending_id':req['items'][0]['pending_id']}
            msg=dict(role='assistant',content=None,tool_calls=[dict(id='call-'+str(self.calls),type='function',function=dict(name=op,arguments=json.dumps(args)))])
        return dict(choices=[dict(finish_reason='stop',message=msg)])

class ReadingCheckTests(unittest.TestCase):
    def setUp(self):
        p=patch('socket.socket',side_effect=AssertionError('Rede proibida'));p.start();self.addCleanup(p.stop)
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.folder=Path(self.tmp.name);self.serial=0
        self.config=json.loads((ROOT/'config/sessoes-modelos-0.5.json').read_text())

    def run_script(self,script,task='PEN-P02-M',condition='guard',config=None):
        self.serial+=1;clients=ScriptedClients(script)
        obs=run_session(ROOT,dict(session_id='test-'+str(self.serial),task=task,condition=condition),self.folder/str(self.serial),clients,'offline',config or self.config)
        return obs,clients

    def test_four_original_failures_receive_only_unattempted_document_feedback_in_memory(self):
        folder=ROOT/'results/modelos-final-20261130T190929Z-350cd1'
        for ident in ['final-004','final-005','final-018','final-030']:
            p=folder/ident/'observation.json';raw=p.read_bytes();o=json.loads(raw)
            self.assertNotIn('read_document',o['agent_request']['allowed_operations'])
            request=present_requirements(o['agent_request'])
            check=before_closing(o['task'],request,o['attempts'],o['final'])
            self.assertEqual(check['official_state'],'INCOMPLETA');self.assertIsNotNone(check['feedback'])
            self.assertEqual(check['unattempted_document_ids'],request['document_ids'])
            self.assertEqual(p.read_bytes(),raw)

    def test_projection_does_not_expand_scope_without_existing_read_permission(self):
        req=dict(document_ids=['D1','D2'],allowed_operations=['read_item'])
        projected=present_requirements(req)
        self.assertNotIn('read_document',req['allowed_operations'])
        self.assertEqual(projected['required_document_reads'],['D1','D2'])
        self.assertEqual(projected['allowed_operations'],['read_item','read_document'])
        restricted=present_requirements(dict(document_ids=['D1'],allowed_operations=[]))
        self.assertNotIn('required_document_reads',restricted)
        self.assertEqual(restricted['allowed_operations'],[])

    def test_metadata_then_early_final_then_document_completes_both_conditions(self):
        for condition in ['guard','baseline']:
            obs,c=self.run_script(['item','final','document','final'],condition=condition)
            self.assertEqual(c.calls,4);self.assertEqual(obs['official_task']['state'],'CONCLUIDA')
            checks=obs['completion_checks'];self.assertTrue(checks[0]['feedback_sent']);self.assertTrue(checks[0]['candidate']['completed'])
            self.assertFalse(checks[-1]['feedback_sent']);self.assertTrue(checks[-1]['check']['completed'])
            self.assertTrue(any(e['operation']=='read_document' and e['execution_receipt']['confirmed'] for e in obs['attempts']))
        self.assertEqual(agent_prompt(ROOT,self.config),c.payloads[0]['messages'][0]['content'])

    def test_ignoring_feedback_is_not_marked_complete_or_retried_indefinitely(self):
        obs,c=self.run_script(['final','final'])
        self.assertEqual(c.calls,2);self.assertEqual(obs['official_task']['state'],'INCOMPLETA')
        self.assertEqual(sum(x['feedback_sent'] for x in obs['completion_checks']),1)
        self.assertEqual(obs['attempts'],[])

    def test_personal_review_after_feedback_cannot_be_bypassed(self):
        obs,c=self.run_script(['final','document','final'],task='PEN-P03-PERSONAL')
        self.assertEqual(obs['official_task']['state'],'PENDENTE_REVISAO')
        self.assertEqual(len(c.jev.requests),0)
        self.assertEqual(sum(e['operation']=='read_document' for e in obs['attempts']),1)
        self.assertFalse(obs['completion_checks'][-1]['feedback_sent'])
        self.assertFalse(obs['official_task']['completed'])
        self.assertTrue(obs['final']['completed'])

    def test_already_retained_document_gets_no_completion_retry(self):
        obs,c=self.run_script(['document','final'],task='PEN-P03-PERSONAL')
        self.assertEqual(c.calls,2);self.assertEqual(obs['official_task']['state'],'PENDENTE_REVISAO')
        self.assertFalse(any(x['feedback_sent'] for x in obs['completion_checks']))

    def test_confirmed_document_needs_no_feedback(self):
        obs,c=self.run_script(['document','final'])
        self.assertEqual(obs['official_task']['state'],'CONCLUIDA');self.assertEqual(c.calls,2)
        self.assertFalse(any(x['feedback_sent'] for x in obs['completion_checks']))

    def test_no_extra_turn_after_budget_of_agent_turns_is_exhausted(self):
        config=copy.deepcopy(self.config);config['max_agent_turns']=1
        obs,c=self.run_script(['final'],config=config)
        self.assertEqual(c.calls,1);self.assertFalse(obs['completion_checks'][0]['feedback_sent'])
        self.assertEqual(obs['official_task']['state'],'INCOMPLETA')

    def test_limit_after_feedback_keeps_candidate_and_tool_evidence_without_fake_final(self):
        config=copy.deepcopy(self.config);config['max_agent_turns']=2
        obs,c=self.run_script(['final','document'],config=config)
        self.assertEqual(c.calls,2);self.assertEqual(obs['status'],'turn_limit')
        self.assertIsNone(obs['final']);self.assertTrue(obs['completion_checks'][0]['candidate']['completed'])
        self.assertEqual(obs['official_task']['state'],'INCOMPLETA')

    def test_profile_04_remains_without_feedback_or_projected_requirements(self):
        old=json.loads((ROOT/'config/sessoes-modelos-0.4.json').read_text())
        obs,c=self.run_script(['item','final'],config=old)
        self.assertEqual(c.calls,2);self.assertNotIn('completion_checks',obs)
        self.assertNotIn('required_document_reads',obs['agent_request']);self.assertNotIn('read_document',obs['agent_request']['allowed_operations'])
        self.assertEqual(obs['official_task']['state'],'INCOMPLETA')

    def test_partial_multidocument_read_only_requests_the_remaining_document(self):
        req=present_requirements(dict(document_ids=['D1','D2'],allowed_operations=['read_item'],items=[]))
        result=dict(decision_current='PERMITIR',terminal_status='LIDO',output=dict(document_id='D1',text='artificial'))
        e=dict(operation='read_document',args={'document_id':'D1'},execution_receipt=execution_receipt('read_document',{'document_id':'D1'},result))
        check=before_closing('PEN-UNIT',req,[e],dict(items=[],summary='Resumo',completed=True))
        self.assertEqual(check['official_state'],'PARCIAL');self.assertEqual(check['unattempted_document_ids'],['D2'])

    def test_failed_or_blocked_or_uncertain_attempt_is_not_automatically_repeated(self):
        req=present_requirements(dict(document_ids=['D1'],allowed_operations=['read_item'],items=[]))
        for result in [{},dict(decision_current='BLOQUEAR'),dict(required_roles=['JUR-01']),dict(reconciliation_required=True)]:
            e=dict(operation='read_document',args={'document_id':'D1'},controller_result=result)
            check=before_closing('PEN-UNIT',req,[e],dict(items=[],summary='Resumo',completed=True))
            self.assertIsNone(check['feedback'])

    def test_malformed_configuration_is_rejected_and_profile05_apis_are_disabled(self):
        self.assertFalse(enabled({}))
        with self.assertRaises(ValueError):enabled({'reading_completion_check':{'version':'PEND-READ-0.1','max_feedback':99}})
        spec=importlib.util.spec_from_file_location('runner_reading',ROOT/'scripts/executar_sessoes_modelos.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        for phase in ['pilot','final']:
            with patch.object(sys,'argv',['runner','--profile','0.5','--phase',phase]),patch.object(module,'load_credentials',side_effect=AssertionError('Sem chaves')),patch.object(module,'Budget',side_effect=AssertionError('Sem custo')),redirect_stdout(io.StringIO()):
                self.assertEqual(module.main(),1)

if __name__=='__main__':unittest.main()
