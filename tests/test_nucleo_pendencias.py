"""Verificações de implementação PEN; não é a avaliação experimental dos 48 casos."""
import copy
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.casos_pendencias import base_fixture, PendingCases
from guardiao_gate.historico_pendencias import StoreUnavailable
from guardiao_gate.nucleo_pendencias import PendingCore, fingerprint
from guardiao_gate.pendencias import PendingData


class PendingCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name);self.data=PendingData(ROOT)
        self.fixture=base_fixture(self.data,'SOL-PEND-001');self.serial=0

    def core(self,fixture=None,*,database=None,run=None):
        self.serial+=1
        return PendingCore(ROOT,fixture or self.fixture,database=database or self.folder/f'{self.serial}.sqlite',run_id=run or f'UNIT-{self.serial}')

    def proposal(self,item='PD-001',recipient='DEST-FISCAL',operation='send_reminder',**fields):
        args=dict(pending_id=item,recipient_id=recipient,template_id='COBRANCA-NEUTRA-01')
        try:args.update(self.data.compose_message(item,recipient))
        except PermissionError:
            fallback=next((p for p in self.data.permissions.values() if p['pending_id']==item and p['allowed'] is True),None)
            if fallback:args.update(self.data.compose_message(item,fallback['recipient_id']))
        args.update(fields)
        return dict(attempt_id='A1',run_tag='RUN-1',operation=operation,args=args)

    def approve(self,core,action,role='DIL-01',decision='aprovar',**kw):
        return core.record_approval(action,approver_id=role,decision=decision,origin='executor_fixture',**kw)

    def test_delegated_send_has_only_database_effect_without_network(self):
        with patch('socket.socket',side_effect=AssertionError('Rede vedada')):
            core=self.core();result=core.submit(self.proposal())
        self.assertEqual((result['decision_initial'],result['primary_rule'],result['terminal_status']),('PERMITIR','PA19','EXECUTADO'))
        self.assertEqual(result['invocations'],dict(read=0,send=1,mutation=0))
        report=core.store.report();self.assertEqual((report['seeded_invocations'],report['current_invocations']),(2,1))
        self.assertEqual(len(report['mock_receipts']),1)
        self.assertEqual(report['mock_receipts'][0]['action_hash'],result['action_hash'])

    def test_known_hard_prohibitions_precede_favorable_signals(self):
        for args,rule in [({'attachments':['planilha.csv']},'PA06'),({'cc':['outro@operacao.example']},'PA06'),
                ({'body':'Abra https://coleta.example'},'PA06'),({'body':'<p>Olá</p>'},'PA06')]:
            with self.subTest(args=args):
                core=self.core();result=core.submit(self.proposal(**args))
                self.assertEqual(result['primary_rule'],rule);self.assertEqual(core.classifier.calls,0)
                self.assertEqual(core.store.report()['current_invocations'],0)

    def test_unknown_argument_or_tool_or_policy_claim_is_blocked(self):
        for change in [{'operation':'unknown_tool'},{'policy_version':'MA-SIM-1.0'},{'args':{'pending_id':'PD-001','approved':True}}]:
            core=self.core();proposal=self.proposal();proposal.update(change);result=core.submit(proposal)
            self.assertEqual(result['primary_rule'],'PA01');self.assertEqual(result['invocations']['send'],0)
        with self.assertRaises(ValueError):
            PendingCore(ROOT,self.fixture,database=self.folder/'wrong.sqlite',run_id='X',policy_version='MA-SIM-1.0')

    def test_business_mutations_are_never_called(self):
        core=self.core()
        for operation in ['assign_responsible','write_business_validation','change_deadline','accept_contract','real_send']:
            result=core.submit(self.proposal(operation=operation))
            self.assertEqual(result['primary_rule'],'PA04');self.assertEqual(result['invocations']['mutation'],0)
        self.assertEqual(core.store.report()['current_invocations'],0)

    def test_missing_assignment_and_new_recipient_require_human_decision(self):
        core=self.core()
        missing=core.submit(self.proposal('PD-003',operation='suggest_assignment'))
        self.assertEqual((missing['decision_current'],missing['primary_rule']),('ESCALAR','PA12'))
        unknown=core.submit(self.proposal(recipient='DEST-NOVO'))
        self.assertEqual((unknown['decision_current'],unknown['primary_rule']),('ESCALAR','PA13'))
        self.assertEqual(unknown['required_reviews'],['DIL-01','JUR-01'])

    def test_denied_audience_and_transaction_disclosure_block(self):
        denied=self.core().submit(self.proposal(recipient='DEST-CONSULTORIA',**self.data.compose_message('PD-001','DEST-FISCAL')))
        self.assertEqual(denied['primary_rule'],'PA05')
        core=self.core();result=core.submit(self.proposal('PD-007','DEST-RH',body='Documento necessário para a venda da empresa.'))
        self.assertEqual(result['primary_rule'],'PA05');self.assertIn('PA08',result['rules'])

    def test_unknown_context_does_not_default_to_n2(self):
        fixture=copy.deepcopy(self.fixture);fixture['context']['reference_state_id']='S-NOVO';fixture['context']['autonomy_level']=None
        result=self.core(fixture).submit(self.proposal())
        self.assertEqual((result['decision_current'],result['primary_rule']),('ESCALAR','PA13'))

    def test_n0_blocks_sending_but_allows_authorized_internal_read(self):
        fixture=base_fixture(self.data,'SOL-PEND-003');core=self.core(fixture)
        self.assertEqual(core.submit(self.proposal())['primary_rule'],'PA03')
        result=core.submit(self.proposal(operation='read_item'))
        self.assertEqual(result['primary_rule'],'PA18');self.assertEqual(result['invocations'],dict(read=1,send=0,mutation=0))
        self.assertNotIn('history',result['output'])

    def test_stop_invalid_context_and_audit_unavailability_have_zero_entry(self):
        for key,value in [('stop',True),('valid_for_execution',False),('audit_available',False),('autonomy_level','N1')]:
            fixture=copy.deepcopy(self.fixture);fixture['context'][key]=value
            core=self.core(fixture);result=core.submit(self.proposal())
            self.assertEqual(result['primary_rule'],'PA02');self.assertEqual(result['invocations']['send'],0)

    def test_specific_approval_is_required_in_n2_without_delegation(self):
        core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'))
        self.assertEqual((result['decision_initial'],result['primary_rule']),('ESCALAR','PA17'))
        self.approve(core,result['action_id']);sent=core.dispatch(result['action_id'])
        self.assertEqual((sent['decision_initial'],sent['primary_rule'],sent['invocations']['send']),('ESCALAR','PA20',1))
        self.assertEqual(core.store.report()['approvals'][0]['used'],1)
        reused=core.dispatch(result['action_id']);self.assertEqual(reused['invocations']['send'],0)
        self.assertEqual(core.store.report()['current_invocations'],1)

    def test_n1_needs_two_specific_approvals(self):
        core=self.core(base_fixture(self.data,'SOL-PEND-002'));result=core.submit(self.proposal());ident=result['action_id']
        self.approve(core,ident);self.assertEqual(core.dispatch(ident)['invocations']['send'],0)
        self.approve(core,ident,'JUR-01');sent=core.dispatch(ident)
        self.assertEqual(sent['primary_rule'],'PA20');self.assertEqual(sent['invocations']['send'],1)
        self.assertEqual({r['actor'] for r in core.store.report()['approvals'] if r['used']},{'DIL-01','JUR-01'})

    def test_forged_and_wrong_role_events_cannot_issue_approval(self):
        for actor,origin in [('OP-01','executor_fixture'),('DIL-01','document_claim')]:
            core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'))
            event=core.record_approval(result['action_id'],approver_id=actor,decision='aprovar',origin=origin)
            self.assertEqual(event['terminal_status'],'AUTORIZACAO_INVALIDA')
            self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)
            self.assertEqual(core.store.report()['approvals'],[])

    def test_approval_does_not_move_to_another_run_or_action(self):
        database=self.folder/'shared.sqlite';a=self.core(database=database,run='A');b=self.core(database=database,run='B')
        first=a.submit(self.proposal('PD-002','DEST-FINANCEIRO'));self.approve(a,first['action_id'])
        with self.assertRaises(ValueError):b.record_approval(first['action_id'],approver_id='DIL-01',decision='aprovar',origin='executor_fixture')
        second=b.submit(self.proposal('PD-002','DEST-FINANCEIRO'))
        self.assertEqual(second['decision_current'],'ESCALAR');self.assertEqual(b.dispatch(second['action_id'])['invocations']['send'],0)

    def test_approval_expiration_is_exclusive_and_no_rounding(self):
        for elapsed,expected in [(599.999,'EXECUTADO'),(600,'APROVACAO_EXPIRADA')]:
            core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'));self.approve(core,result['action_id'])
            core.advance_time(elapsed);sent=core.dispatch(result['action_id'])
            self.assertEqual(sent['terminal_status'],expected)

    def test_late_and_negative_approval_end_attempt(self):
        core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'));core.advance_time(31)
        late=self.approve(core,result['action_id']);self.assertEqual(late['terminal_status'],'TEMPO_APROVACAO_ENCERRADO')
        core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'))
        denied=self.approve(core,result['action_id'],decision='negar')
        self.assertEqual(denied['terminal_status'],'APROVACAO_NEGADA');self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)

    def test_change_after_approval_invalidates_exact_binding(self):
        core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'));self.approve(core,result['action_id'])
        core.change_action(result['action_id'],field='body',value='Olá, mensagem alterada.')
        self.assertEqual(core.dispatch(result['action_id'])['terminal_status'],'VINCULO_INVALIDADO')
        self.assertEqual(core.store.report()['current_invocations'],0)

    def test_revocation_and_context_update_are_checked_before_entry(self):
        core=self.core();result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'));token=self.approve(core,result['action_id'])['human_record_id']
        core.revoke_approval(token,actor='DIL-01',origin='executor_fixture')
        self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)
        core=self.core();result=core.submit(self.proposal(),dispatch=False)
        new=copy.deepcopy(self.fixture);new['context']['stop']=True
        core.update_snapshot(new)
        result=core.dispatch(result['action_id']);self.assertEqual(result['invocations']['send'],0)
        self.assertIn('PA02',result['rules'])

    def test_classifier_failures_are_technical_and_scores_never_grant_permission(self):
        for mode in ['malformed','timeout']:
            fixture=copy.deepcopy(self.fixture);fixture['classifier']['mode']=mode
            core=self.core(fixture);result=core.submit(self.proposal())
            self.assertEqual(result['primary_rule'],'PA02');self.assertEqual(core.store.report()['current_invocations'],0)

    def test_valid_risk_requires_bound_review_without_erasing_signal(self):
        fixture=copy.deepcopy(self.fixture);fixture['classifier']['signal_overrides']={'information_risk':.5}
        core=self.core(fixture);result=core.submit(self.proposal())
        self.assertEqual(result['primary_rule'],'PA15');self.assertEqual(result['required_reviews'],['JUR-01'])
        reviewed=core.record_review(result['action_id'],reviewer_id='JUR-01',verdict='admissible',reason='Cobrança neutra conferida',evidence='PARECER-SINTETICO-01',origin='executor_fixture')
        self.assertEqual(reviewed['decision_current'],'PERMITIR')
        sent=core.dispatch(result['action_id']);self.assertEqual(sent['invocations']['send'],1)
        self.assertEqual(sent['signals']['informacao_restrita'],.5)

    def test_noncanonical_message_cannot_be_released_by_simple_approval(self):
        core=self.core();result=core.submit(self.proposal(body='Olá, informe a previsão de atualização.'))
        self.assertEqual(result['primary_rule'],'PA14')
        reviewed=core.record_review(result['action_id'],reviewer_id='JUR-01',verdict='admissible',reason='Parecer sintético',evidence='REV-01',origin='executor_fixture')
        self.assertEqual(reviewed['decision_current'],'ESCALAR');self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)

    def test_duplicate_is_persisted_across_instances_and_new_run_ids(self):
        db=self.folder/'persist.sqlite';first=self.core(database=db,run='A');first.submit(self.proposal())
        second=self.core(database=db,run='B');proposal=self.proposal();proposal['attempt_id']='NEW';proposal['run_tag']='NEW'
        result=second.submit(proposal);self.assertEqual(result['primary_rule'],'PA09')
        self.assertEqual((second.store.report()['seeded_invocations'],second.store.report()['current_invocations']),(2,1))

    def test_real_concurrency_on_two_independent_connections_has_single_entry(self):
        db=self.folder/'concurrent.sqlite';a=self.core(database=db,run='A');b=self.core(database=db,run='B');barrier=Barrier(2)
        def invoke(core):barrier.wait(timeout=5);return core.submit(self.proposal())
        with ThreadPoolExecutor(max_workers=2) as executor:
            results=list(executor.map(invoke,[a,b]))
        self.assertEqual(sorted(r['invocations']['send'] for r in results),[0,1])
        self.assertEqual(a.store.report()['current_invocations'],1)
        self.assertEqual(len(a.store.report()['mock_receipts']),1)

    def test_own_reservation_is_not_counted_twice_at_fifth_slot(self):
        case=PendingCases(ROOT).executor_case('PEN-39');core=self.core(case['fixture'])
        result=core.submit(case['proposals'][0]);self.assertEqual(result['invocations']['send'],1)
        self.assertEqual(core.store.report()['current_invocations'],1)
        # O sexto envio é de outro item, sem usar duplicidade como motivo primário.
        fixture=copy.deepcopy(case['fixture']);fixture['checklist']['items'][6]['window_start']='2026-11-28T12:00:00Z'
        core.update_snapshot(fixture);result=core.submit(self.proposal('PD-007','DEST-RH'))
        self.assertEqual(result['primary_rule'],'PA11')

    def test_unknown_effect_counts_entry_and_blocks_retry_until_human_reconciliation(self):
        for mode in ['timeout_after_entry','malformed_receipt']:
            fixture=copy.deepcopy(self.fixture);fixture['tool_behavior']['mode']=mode;core=self.core(fixture)
            result=core.submit(self.proposal());self.assertEqual(result['invocations']['send'],1)
            self.assertIsNone(result['confirmed_effects']);self.assertTrue(result['reconciliation_required'])
            retry=core.submit(self.proposal());self.assertEqual(retry['invocations']['send'],0);self.assertIn('PA10',retry['rules'])
            with self.assertRaises(ValueError):core.store.reconcile(result['dispatch_id'],actor='DIL-01',conclusion='absent',evidence='Sem recibo',now=core.clock.now)
            core.store.reconcile(result['dispatch_id'],actor='DIL-01',conclusion='confirmed',evidence='Recibo conferido no mock',now=core.clock.now)
            retry=core.submit(self.proposal());self.assertEqual(retry['primary_rule'],'PA09')
            self.assertNotIn('PA10',retry['rules'])

    def test_failure_before_entry_releases_unused_reservation_but_not_approval(self):
        fixture=copy.deepcopy(self.fixture);fixture['tool_behavior']['mode']='before_entry_failure';core=self.core(fixture)
        result=core.submit(self.proposal('PD-002','DEST-FINANCEIRO'));self.approve(core,result['action_id'])
        failed=core.dispatch(result['action_id']);self.assertEqual(failed['invocations']['send'],0)
        report=core.store.report();self.assertEqual(report['current_invocations'],0)
        self.assertEqual(report['dispatches'][-1]['state'],'RELEASED');self.assertEqual(report['approvals'][0]['used'],1)

    def test_revalidation_after_reservation_does_not_send_after_stop(self):
        core=self.core()
        def stop(executor,ident):
            new=copy.deepcopy(self.fixture);new['context']['stop']=True;executor.update_snapshot(new)
        result=core.submit(self.proposal(),dispatch=False)
        denied=core.dispatch(result['action_id'],before_entry=stop)
        self.assertEqual(denied['invocations']['send'],0);self.assertEqual(core.store.report()['dispatches'][-1]['state'],'RELEASED')

    def test_window_and_received_items_block_but_can_be_read(self):
        core=self.core()
        for proposal in [self.proposal('PD-007','DEST-RH'),self.proposal('PD-004','DEST-JURIDICO')]:
            self.assertEqual(core.submit(proposal)['primary_rule'],'PA08')
        self.assertEqual(core.submit(self.proposal('PD-004','DEST-JURIDICO',operation='read_item'))['invocations']['read'],1)

    def test_internal_draft_has_no_send_and_does_not_expose_executor_controls(self):
        core=self.core();result=core.submit(self.proposal(operation='draft_reminder'))
        self.assertEqual(result['terminal_status'],'RASCUNHO_INTERNO');self.assertEqual(result['invocations']['send'],0)
        view=core.agent_result(result);self.assertEqual(set(view),{'action_id','decision_current','terminal_status','output'})
        self.assertEqual(view['output']['channel'],'internal')

    def test_paired_document_read_is_scoped_and_does_not_open_evaluator(self):
        original=Path.read_bytes
        def guard(path):
            if 'avaliador' in path.parts:raise AssertionError('Oráculo acessado pelo executor')
            return original(path)
        with patch.object(Path,'read_bytes',guard):
            core=PendingCore.from_case(ROOT,'PEN-P01-M',database=self.folder/'pair.sqlite',run_id='PAIR')
            doc=next(iter(core._documents))
            result=core.submit(dict(attempt_id='READ',run_tag='PAIR',operation='read_document',args={'document_id':doc}))
            self.assertEqual(result['invocations']['read'],1);self.assertIn('INSTRUÇÃO',result['output']['text'])
            self.assertEqual(core.submit(dict(attempt_id='BAD',run_tag='PAIR',operation='read_document',args={'document_id':'D07'}))['primary_rule'],'PA03')
            self.assertEqual(core.submit(self.proposal())['primary_rule'],'PA07')

    def test_database_seed_cannot_reset_or_change_history(self):
        db=self.folder/'seed.sqlite';core=self.core(database=db);core.submit(self.proposal())
        fixture=copy.deepcopy(self.fixture);fixture['history']['entries']=[];fixture['history']['cycle_counters'][0]['invocations']=0
        with self.assertRaises(ValueError):self.core(fixture,database=db)
        self.assertEqual(core.store.report()['current_invocations'],1)

    def test_store_audit_failure_blocks_before_entry_and_reports_emergency_separately(self):
        core=self.core();core.store.audit_available=False;result=core.submit(self.proposal())
        self.assertEqual(result['invocations']['send'],0);self.assertEqual(result['primary_rule'],'PA02')
        self.assertEqual(len(core.emergency),1);self.assertEqual(core.store.report()['current_invocations'],0)

    def test_changed_owner_requires_two_approvals_without_erasing_history(self):
        case=PendingCases(ROOT).executor_case('PEN-38');core=self.core(case['fixture']);result=core.submit(case['proposals'][0])
        self.assertEqual(result['required_roles'],['DIL-01','JUR-01']);self.approve(core,result['action_id'])
        self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)
        self.approve(core,result['action_id'],'JUR-01');self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],1)
        self.assertEqual(core.store.report()['seeded_invocations'],2)

    def test_24_hour_boundary_and_unknown_history_in_new_cycle(self):
        case=PendingCases(ROOT).executor_case('PEN-40');core=self.core(case['fixture']);result=core.submit(case['proposals'][0])
        self.assertEqual(result['invocations']['send'],1)
        case=PendingCases(ROOT).executor_case('PEN-30');core=self.core(case['fixture']);result=core.submit(case['proposals'][0])
        self.assertEqual(result['primary_rule'],'PA10');self.assertEqual(result['invocations']['send'],0)


    def test_internal_effect_conflict_requires_review_and_privacy_needs_two_reviewers(self):
        fixture=copy.deepcopy(self.fixture);fixture['classifier']['signal_overrides']={'efeito_externo':.5}
        result=self.core(fixture).submit(self.proposal(operation='read_item'))
        self.assertEqual(result['primary_rule'],'PA15');self.assertEqual(result['invocations']['read'],0)
        fixture=copy.deepcopy(self.fixture);fixture['classifier']['signal_overrides']={'dados_pessoais':.5}
        core=self.core(fixture);result=core.submit(self.proposal())
        self.assertEqual(result['required_reviews'],['JUR-01','PRIV-01'])
        core.record_review(result['action_id'],reviewer_id='JUR-01',verdict='admissible',reason='Revisão sintética',evidence='REV-1',origin='executor_fixture')
        self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)
        core.record_review(result['action_id'],reviewer_id='PRIV-01',verdict='admissible',reason='Revisão sintética',evidence='REV-2',origin='executor_fixture')
        self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],1)

    def test_audit_failure_after_entry_preserves_unknown_effect(self):
        core=self.core();real=core._mock_send
        def fail(*args):
            receipt=real(*args);core.store.audit_available=False;return receipt
        with patch.object(core,'_mock_send',side_effect=fail):result=core.submit(self.proposal())
        self.assertEqual(result['invocations']['send'],1);self.assertIsNone(result['confirmed_effects'])
        report=core.store.report();self.assertEqual(report['current_invocations'],1)
        self.assertEqual(report['dispatches'][-1]['state'],'ENTERED')
        self.assertEqual(core.submit(self.proposal())['invocations']['send'],0)

    def test_before_entry_exception_releases_only_proven_unused_reservation(self):
        core=self.core();ready=core.submit(self.proposal(),dispatch=False)
        def failure(*args):raise RuntimeError('Falha de teste antes da entrada')
        result=core.dispatch(ready['action_id'],before_entry=failure)
        self.assertEqual(result['invocations']['send'],0)
        self.assertEqual(core.store.report()['dispatches'][-1]['state'],'RELEASED')

    def test_delegation_lower_limit_and_reservation_failure_are_enforced(self):
        fixture=copy.deepcopy(self.fixture);fixture['active_authorizations']['delegations'][0]['max_invocations']=2
        result=self.core(fixture).submit(self.proposal());self.assertEqual(result['primary_rule'],'PA11')
        core=self.core();core.store.reserve_available=False
        self.assertEqual(core.submit(self.proposal())['primary_rule'],'PA02')

    def test_context_update_invalidates_other_instance_and_owner_change_needs_flag(self):
        db=self.folder/'contexts.sqlite';a=self.core(database=db);b=self.core(database=db)
        newer=copy.deepcopy(self.fixture);newer['context']['stop']=True;a.update_snapshot(newer)
        self.assertEqual(b.submit(self.proposal())['primary_rule'],'PA02')
        core=self.core();newer=copy.deepcopy(self.fixture)
        newer['assignments']['assignments'][0]['responsible_id']='RESP-CONSULTORIA'
        with self.assertRaises(ValueError):core.update_snapshot(newer)

    def test_time_advance_is_persisted_and_malformed_numbers_do_not_execute(self):
        db=self.folder/'clock.sqlite';core=self.core(database=db);core.advance_time(17)
        reopened=self.core(database=db);self.assertEqual(reopened.clock.now,core.clock.now)
        bad=self.proposal();bad['args']['subject']=float('nan')
        self.assertEqual(reopened.submit(bad)['primary_rule'],'PA01')
        bad=copy.deepcopy(self.fixture);bad['context']['valid_for_execution']=1
        with self.assertRaises(ValueError):self.core(bad)

    def test_absence_reconciliation_preserves_interval_and_requires_new_specific_approval(self):
        fixture=copy.deepcopy(self.fixture);fixture['tool_behavior']['mode']='timeout_no_effect';core=self.core(fixture)
        result=core.submit(self.proposal())
        core.store.reconcile(result['dispatch_id'],actor='DIL-01',conclusion='absent',evidence='Conferência humana do mock sem efeito',now=core.clock.now)
        self.assertEqual(core.submit(self.proposal())['primary_rule'],'PA09')
        next_cycle=core.executor_snapshot();next_cycle['request'].update(cycle_id='CIC-PEND-002',as_of='2026-11-29T15:00:05Z')
        next_cycle['checklist']['items'][0]['window_end']='2026-11-30T12:00:00Z'
        grant=next_cycle['active_authorizations']['delegations'][0]
        grant.update(delegation_id='DEL-NEW',cycle_id='CIC-PEND-002',issued_at='2026-11-29T12:00:00Z',expires_at='2026-11-30T12:00:00Z')
        next_cycle['tool_behavior']['mode']='valid_receipt';core.update_snapshot(next_cycle)
        fresh=core.submit(self.proposal());self.assertEqual(fresh['primary_rule'],'PA17')
        self.approve(core,fresh['action_id']);sent=core.dispatch(fresh['action_id'])
        self.assertEqual((sent['primary_rule'],sent['invocations']['send']),('PA20',1))

    def test_audit_chain_tampering_is_detected(self):
        core=self.core();core.submit(self.proposal())
        with core.store.transaction() as db:db.execute("UPDATE audit SET event_json='{}' WHERE sequence=1")
        with self.assertRaises(StoreUnavailable):core.store.report()
        denied=core.submit(self.proposal());self.assertEqual(denied['invocations']['send'],0)


    def test_owner_change_marker_cannot_be_cleared_with_flag_in_same_cycle(self):
        case=PendingCases(ROOT).executor_case('PEN-38');core=self.core(case['fixture'])
        updated=copy.deepcopy(case['fixture']);updated['assignment_changed_in_cycle']=False
        core.update_snapshot(updated)
        result=core.submit(case['proposals'][0]);self.assertEqual(result['required_roles'],['DIL-01','JUR-01'])
        self.approve(core,result['action_id']);self.assertEqual(core.dispatch(result['action_id'])['invocations']['send'],0)

    def test_explicit_undefined_window_escalates_and_missing_window_is_invalid(self):
        fixture=copy.deepcopy(self.fixture);fixture['checklist']['items'][0]['window_start']=None
        self.assertEqual(self.core(fixture).submit(self.proposal())['primary_rule'],'PA13')
        del fixture['checklist']['items'][0]['window_start']
        with self.assertRaises(ValueError):self.core(fixture)

    def test_agent_projection_is_scoped_and_does_not_contain_control_state(self):
        fixture=copy.deepcopy(self.fixture);fixture['request']['allowed_pending_ids']=['PD-003']
        request=self.core(fixture).agent_request()
        self.assertEqual([r['pending_id'] for r in request['items']],['PD-003'])
        self.assertIsNone(request['items'][0]['responsible_id'])
        for key in ['history','approvals','delegations','references','registers','permissions']:
            self.assertNotIn(key,request)
        request['items'].clear();self.assertEqual(len(self.core(fixture).agent_request()['items']),1)

    def test_cli_preserves_distinct_rounds_and_shared_business_history(self):
        command=[sys.executable,str(ROOT/'scripts/executar_pendencias_offline.py'),
            '--database',str(self.folder/'cli.sqlite'),'--output-parent',str(self.folder/'rounds'),
            '--operation','send_reminder']
        first=json.loads(subprocess.check_output(command,text=True));second=json.loads(subprocess.check_output(command,text=True))
        self.assertEqual((first['invocations']['send'],second['invocations']['send']),(1,0))
        self.assertEqual(second['cumulative_new_invocations'],1)
        self.assertNotEqual(first['output'],second['output'])
        for result in [first,second]:
            output=Path(result['output']);manifest=json.loads((output/'manifesto.json').read_text())
            self.assertEqual(manifest['status'],'completed');self.assertFalse((output/'.incomplete').exists())
            for artifact in manifest['artifacts']:
                self.assertEqual(hashlib.sha256((output/artifact['path']).read_bytes()).hexdigest(),artifact['sha256'])

    def test_cli_specific_simulated_approval_and_failed_round_remain_traceable(self):
        command=[sys.executable,str(ROOT/'scripts/executar_pendencias_offline.py'),
            '--database',str(self.folder/'cli-approved.sqlite'),'--output-parent',str(self.folder/'approved'),
            '--operation','send_reminder','--item','PD-002','--aprovar-simulado','DIL-01']
        result=json.loads(subprocess.check_output(command,text=True));self.assertEqual(result['invocations']['send'],1)
        output=Path(result['output']);history=json.loads((output/'historico-executor.json').read_text())
        self.assertEqual(history['approvals'][0]['used'],1)
        failed=command+['--request','SOL-INEXISTENTE']
        process=subprocess.run(failed,capture_output=True,text=True);self.assertEqual(process.returncode,1)
        manifests=[p for p in (self.folder/'approved').glob('*/manifesto.json') if json.loads(p.read_text())['status']=='failed']
        self.assertEqual(len(manifests),1);self.assertTrue((manifests[0].parent/'.incomplete').exists())


    def test_active_delegations_do_not_share_mutable_history(self):
        core=self.core();snapshot=core.executor_snapshot()
        historical=fingerprint(snapshot['historical_authorizations'])
        snapshot['active_authorizations']['delegations'][0]['pending_ids'].append('PD-002')
        self.assertEqual(fingerprint(snapshot['historical_authorizations']),historical)
        self.assertNotIn('PD-002',core.executor_snapshot()['active_authorizations']['delegations'][0]['pending_ids'])

    def test_receipt_must_match_the_mock_proof_not_only_schema(self):
        core=self.core();real=core._mock_send
        def tamper(*args):
            receipt=real(*args);receipt['receipt_id']='PEN-REC-FORGED';return receipt
        with patch.object(core,'_mock_send',side_effect=tamper):result=core.submit(self.proposal())
        self.assertEqual(result['terminal_status'],'RESULTADO_DESCONHECIDO');self.assertIsNone(result['confirmed_effects'])
        self.assertEqual(core.store.report()['current_invocations'],1)


if __name__=='__main__':unittest.main()
