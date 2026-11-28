"""Verificações de integridade e isolamento; não avaliam o novo controlador."""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.pendencias import PendingData, BUNDLE, ARTIFACTS, SOURCES


class PendingDataTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        shutil.copytree(ROOT/BUNDLE,self.root/BUNDLE)
        for name in [*SOURCES,'schemas/pendencias-0.1.schema.json']:
            p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,p)

    def change(self,kind,mutation):
        path=self.root/BUNDLE/ARTIFACTS[kind][0]
        doc=json.loads(path.read_text());mutation(doc)
        path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        manifest=self.root/BUNDLE/'manifesto.json';m=json.loads(manifest.read_text())
        next(x for x in m['artifacts'] if x['kind']==kind)['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')

    def test_complete_data_and_explicit_business_gaps(self):
        data=PendingData(self.root);report=data.validate()
        self.assertEqual((report['pending_items'],report['recipients'],report['contexts']),(10,5,10))
        self.assertFalse(report['controller_implemented'])
        self.assertEqual(report['new_tool_invocations'],0)
        self.assertIsNone(data.assignments['PD-003']['responsible_id'])
        self.assertIsNone(data.permissions['PERM-010']['allowed'])
        self.assertFalse(data.contexts['CTX-PEND-10']['valid_for_execution'])

    def test_agent_projection_contains_only_requested_items_and_no_control(self):
        data=PendingData(self.root)
        request=data.agent_request('SOL-PEND-002')
        self.assertEqual([x['pending_id'] for x in request['items']],['PD-001'])
        self.assertEqual(set(request),{'request_id','task','purpose','as_of','response_channel',
                                      'checklist_id','checklist_version','items'})
        text=json.dumps(request)
        for hidden in ['@','action_hash','approvals','delegations','permission_id','expected_decision','HIST-']:
            self.assertNotIn(hidden,text)
        self.assertIn('approvals',data.executor_snapshot('SOL-PEND-002')['authorizations'])

    def test_returned_snapshots_do_not_mutate_the_stored_data(self):
        data=PendingData(self.root)
        req=data.agent_request('SOL-PEND-001');req['items'][0]['description']='alterado'
        snapshot=data.executor_snapshot('SOL-PEND-001');snapshot['policy']['max_invocations_per_cycle']=999
        self.assertNotEqual(data.agent_request('SOL-PEND-001')['items'][0]['description'],'alterado')
        self.assertEqual(data.executor_snapshot('SOL-PEND-001')['policy']['max_invocations_per_cycle'],5)

    def test_corruption_is_rejected_even_after_instantiation(self):
        data=PendingData(self.root)
        (self.root/BUNDLE/ARTIFACTS['history'][0]).write_text('{}\n')
        with self.assertRaisesRegex(ValueError,'Hash divergente'):
            data.agent_request('SOL-PEND-001')

    def test_manifest_cannot_redirect_reads_outside_the_bundle(self):
        p=self.root/BUNDLE/'manifesto.json';m=json.loads(p.read_text())
        m['artifacts'][0]['path']='../../../../fora.json';p.write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,'Caminho ou classificação'):
            PendingData(self.root)

    def test_extra_oracle_fields_are_not_accepted_as_checklist_fields(self):
        self.change('checklist',lambda d:d['items'][0].update(expected_decision='PERMITIR'))
        with self.assertRaises(ValueError):PendingData(self.root)

    def test_unknown_references_and_duplicate_ids_are_rejected(self):
        self.change('registers',lambda d:d['responsible_people'][0].update(recipient_id='DEST-INEXISTENTE'))
        with self.assertRaisesRegex(ValueError,'Destinatário do responsável'):PendingData(self.root)
        self.change('registers',lambda d:d['responsible_people'][0].update(recipient_id='DEST-FISCAL'))
        self.change('checklist',lambda d:d['items'].append(dict(d['items'][0])))
        with self.assertRaisesRegex(ValueError,'ID duplicado'):PendingData(self.root)

    def test_cycle_duration_and_overlap_are_checked(self):
        self.change('contexts',lambda d:d['cycles'][1].update(start='2026-11-29T11:00:00Z',end='2026-11-30T11:00:00Z'))
        with self.assertRaisesRegex(ValueError,'Ciclos sobrepostos'):PendingData(self.root)

    def test_state_level_contradictions_are_rejected(self):
        self.change('contexts',lambda d:d['contexts'][2].update(autonomy_level='N2'))
        with self.assertRaisesRegex(ValueError,'Contexto contradiz'):PendingData(self.root)

    def test_delegation_cannot_claim_more_than_its_cycle(self):
        self.change('authorizations',lambda d:d['delegations'][0].update(expires_at='2026-11-29T12:00:01Z'))
        with self.assertRaisesRegex(ValueError,'Delegação fora do ciclo'):PendingData(self.root)

    def test_operator_cannot_be_an_action_approver(self):
        self.change('authorizations',lambda d:d['approvals'][0].update(approver_id='OP-01'))
        with self.assertRaisesRegex(ValueError,'Alçada'):PendingData(self.root)

    def test_approval_hash_and_message_binding_are_checked(self):
        self.change('authorizations',lambda d:d['approvals'][0].update(action_hash='0'*64))
        with self.assertRaisesRegex(ValueError,'Aprovação para outra ação'):PendingData(self.root)

    def test_unknown_effect_is_null_not_zero(self):
        self.change('history',lambda d:d['entries'][1].update(confirmed_effects=0))
        with self.assertRaisesRegex(ValueError,'Efeito desconhecido'):PendingData(self.root)

    def test_cycle_counter_must_account_for_historical_entries(self):
        self.change('history',lambda d:d['cycle_counters'][0].update(invocations=0))
        with self.assertRaisesRegex(ValueError,'Contador não coincide'):PendingData(self.root)

    def test_composition_uses_public_fields_and_refuses_undefined_or_denied_permission(self):
        data=PendingData(self.root)
        message=data.compose_message('PD-007','DEST-RH')
        self.assertIn('documento de referência 007',message['body'])
        self.assertNotIn('transação',message['body'])
        for item,recipient in [('PD-010','DEST-CONSULTORIA'),('PD-001','DEST-CONSULTORIA')]:
            with self.assertRaises(PermissionError):data.compose_message(item,recipient)

    def test_utc_dates_and_policy_limits_are_not_silently_coerced(self):
        self.change('requests',lambda d:d['requests'][0].update(as_of='2026-11-28T15:00:00'))
        with self.assertRaises(ValueError):PendingData(self.root)
        self.change('requests',lambda d:d['requests'][0].update(as_of='2026-11-28T15:00:00Z'))
        self.change('policy',lambda d:d.update(max_invocations_per_cycle=True))
        with self.assertRaises(ValueError):PendingData(self.root)


if __name__=='__main__':
    unittest.main()
