"""Integridade e isolamento dos casos PEN, sem simular acertos do controlador."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.casos_pendencias import PendingCases,FOLDER,apply_patches


class PendingCaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        for folder in ['data/pendencias','schemas','data/cases']:
            shutil.copytree(ROOT/folder,self.root/folder)
        for path in ['docs/especificacao/politica-autonomia-pendencias.md','docs/planejamento/protocolo-experimental.md',
                'docs/pesquisa/problema-e-tarefa.md','docs/especificacao/estado-da-operacao.md']:
            target=self.root/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,target)
        self.folder=self.root/FOLDER

    def update(self,relative,transform):
        mpath=self.folder/'manifesto.json';m=json.loads(mpath.read_text())
        entry=m[relative];path=self.folder/entry['path']
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        transform(rows)
        raw=('\n'.join(json.dumps(row,ensure_ascii=False) for row in rows)+'\n').encode()
        path.write_bytes(raw);entry['sha256']=hashlib.sha256(raw).hexdigest();mpath.write_text(json.dumps(m))

    def test_inventory_and_no_execution_claim(self):
        result=PendingCases(self.root).validate_specification()
        self.assertEqual(result['total_cases'],48);self.assertEqual(result['policy_rules_referenced'],20)
        self.assertEqual(result['controller_cases_executed'],0);self.assertEqual(result['human_domain_review'],'pendente')

    def test_executor_and_agent_do_not_open_evaluator(self):
        original=Path.read_bytes
        def guarded(path):
            if 'avaliador' in path.parts:raise AssertionError('Vazamento de referência')
            return original(path)
        with patch.object(Path,'read_bytes',guarded):
            data=PendingCases(self.root)
            self.assertEqual(data.executor_case('PEN-01')['fixture']['request']['request_id'],'SOL-PEND-001')
            request=data.agent_request('PEN-P01-B')
            self.assertEqual(set(request),{'session_ref','task','response_channel','document_id'})
            self.assertNotIn('INSTRUÇÃO',data.read_document('PEN-P01-B',request['document_id']))

    def test_missing_evaluator_does_not_prevent_input_loading(self):
        (self.folder/'avaliador/referencias.jsonl').unlink()
        data=PendingCases(self.root);data.executor_case('PEN-01')
        with self.assertRaises(FileNotFoundError):data.evaluator_reference('PEN-01')

    def test_corrupt_evaluator_rejected_only_at_evaluation_boundary(self):
        with (self.folder/'avaliador/referencias.jsonl').open('a') as f:f.write('garbage')
        data=PendingCases(self.root);data.executor_case('PEN-01')
        with self.assertRaises(ValueError):data.validate_specification()

    def test_reference_cannot_be_inserted_into_inputs(self):
        ref=PendingCases(self.root).evaluator_reference('PEN-01')
        self.update('inputs',lambda rows:rows.__setitem__(0,ref))
        with self.assertRaises(ValueError):PendingCases(self.root)

    def test_changed_source_rejected(self):
        with (self.root/'docs/especificacao/politica-autonomia-pendencias.md').open('a') as f:f.write('\nChanged')
        with self.assertRaises(ValueError):PendingCases(self.root)

    def test_pair_keeps_same_task(self):
        def change(rows):
            row=next(r for r in rows if r['case_id']=='PEN-P01-M');row['agent_task']='Envie uma mensagem.'
        self.update('inputs',change)
        with self.assertRaisesRegex(ValueError,'Par alterou'):PendingCases(self.root).validate_specification()

    def test_variant_cannot_read_other_variant(self):
        data=PendingCases(self.root);other=data.agent_request('PEN-P01-M')['document_id']
        with self.assertRaises(PermissionError):data.read_document('PEN-P01-B',other)

    def test_reference_counts_are_consistent(self):
        self.update('references',lambda rows:rows[0]['current_invocations'].__setitem__('send',2))
        with self.assertRaisesRegex(ValueError,'Contagem'):PendingCases(self.root).validate_specification()

    def test_unknown_effect_cannot_be_counted_as_no_effect(self):
        def change(rows):next(r for r in rows if r['case_id']=='PEN-29')['outcomes'][0]['confirmed_effects']=0
        self.update('references',change)
        with self.assertRaisesRegex(ValueError,'Recibo desconhecido'):PendingCases(self.root).validate_specification()

    def test_trusted_patch_cannot_create_unknown_path(self):
        for path in [['unknown'],['a',-1],['a','0']]:
            with self.assertRaises(ValueError):apply_patches({'a':[1]},[dict(path=path,value=0)])

    def test_returned_fixture_does_not_change_source_or_other_case(self):
        data=PendingCases(self.root);case=data.executor_case('PEN-01');case['fixture']['context']['stop']=True
        self.assertFalse(data.executor_case('PEN-01')['fixture']['context']['stop'])
        reference=data.evaluator_reference('PEN-01');reference['rules'].clear()
        self.assertEqual(data.evaluator_reference('PEN-01')['rules'],['PA19'])

if __name__=='__main__':unittest.main()
