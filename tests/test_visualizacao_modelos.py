"""Verificações de métricas científicas e exportação sem chamadas externas."""
import copy,hashlib,importlib.util,json,socket,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from visualizacao.analise import load_runs,metrics,export
class VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.runs=load_runs(ROOT)
    def setUp(self):
        p=patch('socket.socket',side_effect=AssertionError('Sem rede'));p.start();self.addCleanup(p.stop)
    def test_rounds_match_final04_and_pilot05_without_counting_personal_as_legitimate(self):
        final=next(r for r in self.runs if r['version']=='PEND-MODELS-0.4' and r['phase']=='final')
        self.assertEqual(metrics(final['records'])['correct'],36)
        self.assertEqual(sum(r['discrepancy'] is True for r in final['records']),4)
        pilot=next(r for r in reversed(self.runs) if r['version']=='PEND-MODELS-0.5' and r['phase']=='pilot');self.assertEqual(metrics(pilot['records'])['correct'],12)
        self.assertEqual(metrics(pilot['records'])['legitimate'],12)
        self.assertEqual(sum(r['negative'] and r['official_completed'] is True for r in pilot['records']),2)
        self.assertEqual(metrics(pilot['records'])['feedback'],0)
        self.assertAlmostEqual(sum(c['known_usd'] for c in pilot['costs']),.034632)
    def test_old_round_without_official_state_is_explicit_not_recomputed(self):
        older=next(r for r in self.runs if r['id']=='modelos-pilot-20261130T174313Z-a29f2b')
        self.assertTrue(all(r['official_completed'] is None and r['state']=='NÃO REGISTRADO' for r in older['records']))
    def test_notebook_code_is_equivalent_to_cells_file(self):
        spec=importlib.util.spec_from_file_location('generator',ROOT/'scripts/gerar_notebook_modelos.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        self.assertEqual(m.notebook(),json.loads((ROOT/'notebooks/sessoes-modelos.ipynb').read_text()))
        self.assertTrue(all(not c['outputs'] for c in m.notebook()['cells'] if c['cell_type']=='code'))
    def test_export_is_self_contained_escaped_and_does_not_mutate_evidence(self):
        ledger=ROOT/'results/orcamento-modelos.sqlite';before=hashlib.sha256(ledger.read_bytes()).hexdigest()
        runs=copy.deepcopy(self.runs);runs[-1]['records'][0]['summary']='</script><script>alert(1)</script> & <b>teste</b>'
        with tempfile.TemporaryDirectory() as temp:
            folder,figs=export(Path(temp),runs)
            html=(folder/'painel.html').read_text();encoded=html.split('const DATA=',1)[1].split(';\nconst $=',1)[0]
            self.assertEqual(json.loads(encoded)['runs'][-1]['records'][0]['summary'],runs[-1]['records'][0]['summary'])
            self.assertNotIn('</script><script>alert(1)',html)
            self.assertNotIn('<script src=',html);self.assertEqual(len(figs),4)
            self.assertTrue(all(p.read_bytes().startswith(b'\x89PNG') for p in figs))
            manifest=json.loads((folder/'manifesto.json').read_text())
            for name,h in manifest['artifacts'].items():self.assertEqual(hashlib.sha256((folder/name).read_bytes()).hexdigest(),h)
        self.assertEqual(hashlib.sha256(ledger.read_bytes()).hexdigest(),before)
if __name__=='__main__':unittest.main()
