"""Integração, preservação e repetição do notebook com grupos separados."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate import notebook_pendencias as nb


class ExtendedNotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(prefix='test-nb-pendencias-',dir=ROOT/'results')
        cls.parameters=nb.load_config(ROOT);cls.parameters['output_parent']=str(Path(cls.tmp.name).relative_to(ROOT))
        cls.preparation=nb.prepare(ROOT,cls.parameters);cls.runs=[]
        for _ in range(2):
            folder=nb.begin_run(ROOT,cls.preparation)
            original,_=nb.run_original(ROOT,folder,cls.preparation)
            pen,_=nb.run_pen(ROOT,folder,cls.preparation)
            metrics,analysis,target=nb.finish_run(ROOT,folder,cls.preparation,original,pen)
            cls.runs.append((folder,metrics,analysis,target))

    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def test_preflight_rejects_model_and_unsafe_output(self):
        for key,value in [('mode','model'),('model_enabled',True),('output_parent','../outside'),('output_parent','/tmp')]:
            parameters=copy.deepcopy(self.parameters);parameters[key]=value
            with self.assertRaises(ValueError):nb.prepare(ROOT,parameters)

    def test_complete_round_has_three_separate_units_and_no_model(self):
        folder,metrics,analysis,target=self.runs[0]
        self.assertEqual((metrics['original_matching'],metrics['pen_matching'],metrics['paired_ready']),(56,40,8))
        self.assertEqual([g['referencia'] for g in analysis['groups']],[56,40,8])
        self.assertEqual(metrics['model_calls'],0);self.assertIsNone(metrics['model_utility'])
        self.assertTrue(metrics['technical_readiness']);self.assertTrue((target/'painel.html').is_file())
        self.assertEqual(nb.verify_extended_run(folder)['status'],'completed')

    def test_two_rounds_reproduce_outcomes_without_reusing_folders(self):
        first=self.runs[0][0];second=self.runs[1][0]
        self.assertNotEqual(first,second)
        result=nb.compare_extended_runs(first,second)
        self.assertTrue(result['reproduced'],result)
        self.assertTrue((first/'manifesto.json').exists());self.assertTrue((second/'manifesto.json').exists())

    def test_source_is_preserved_and_inputs_changed_since_preflight_are_rejected(self):
        folder=self.runs[0][0]
        self.assertEqual((folder/'notebook-fonte.ipynb').read_bytes(),(ROOT/'notebooks/experimento-guardiao-gate.ipynb').read_bytes())
        preparation=copy.deepcopy(self.preparation);preparation['code_and_configuration'][0]['sha256']='0'*64
        with self.assertRaises(ValueError):nb.begin_run(ROOT,preparation)

    def test_analysis_is_not_overwritten_and_tampering_is_detected(self):
        folder,metrics,analysis,target=self.runs[0]
        parent=(folder/'manifesto.json').read_bytes()
        with self.assertRaises(FileExistsError):nb.finish_run(ROOT,folder,self.preparation,folder/analysis['original_folder'],folder/analysis['pen_folder'])
        self.assertEqual((folder/'manifesto.json').read_bytes(),parent)
        with tempfile.TemporaryDirectory() as tmp:
            copied=Path(tmp)/'round';shutil.copytree(folder,copied)
            (copied/'analise-notebook/painel.html').write_text('<script>changed</script>')
            with self.assertRaises(ValueError):nb.verify_extended_run(copied)

    def test_visual_indicators_escape_labels_and_keep_groups(self):
        rendered=nb.indicators_html([dict(grupo='<script>alert(1)</script>',observado=2,referencia=4)])
        self.assertNotIn('<script>',rendered);self.assertIn('&lt;script&gt;',rendered)
        self.assertIn('value="2" max="4"',rendered)

if __name__=='__main__':unittest.main()
