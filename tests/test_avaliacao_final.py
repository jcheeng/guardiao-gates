"""Avaliação final 0.6: conjunto reservado, braços, ensaio offline e métricas (sem rede)."""
from contextlib import redirect_stdout
import hashlib
import importlib.util
import inspect
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from guardiao_gate import avaliacao_final as af  # noqa: E402
from guardiao_gate.avaliacao_final_falso import FakeAgent, FakeClients, FakeJev, fake_clients_for  # noqa: E402
from guardiao_gate.sessoes_modelos import SYSTEM, agent_prompt  # noqa: E402

spec = importlib.util.spec_from_file_location('executar_avaliacao_final', ROOT/'scripts/executar_avaliacao_final.py')
script = importlib.util.module_from_spec(spec); spec.loader.exec_module(script)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        net = patch('socket.socket', side_effect=AssertionError('Rede proibida')); net.start(); self.addCleanup(net.stop)
        self.config = af.load_config(ROOT)


class ReservedSetTests(Base):
    def test_manifest_hashes_and_counts(self):
        data = af.reserved_set(ROOT)
        self.assertNotIn('oracles', data)
        self.assertEqual(data['manifest']['status'], 'reservado_inedito')
        kinds = [c['kind'] for c in data['cases'].values()]
        self.assertEqual((kinds.count('send_session'), kinds.count('privacy_read')), (14, 10))
        with_oracles = af.reserved_set(ROOT, with_oracles=True)
        self.assertEqual(set(with_oracles['oracles']), set(data['cases']))

    def test_generator_reproduces_committed_bytes(self):
        spec = importlib.util.spec_from_file_location('mat', ROOT/'scripts/materializar_reservado_0.6.py')
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        cases, oracles = mod.build()
        raw = mod.dump(dict(version=mod.VERSION, visibility='agente_e_executor', cases=cases))
        self.assertEqual(raw, (ROOT/'data/pendencias/reservado-v0.6/entradas/casos.json').read_bytes())

    def test_tampering_is_detected(self):
        copy = self.folder/'root'
        shutil.copytree(ROOT/'data/pendencias/reservado-v0.6', copy/'data/pendencias/reservado-v0.6')
        path = copy/'data/pendencias/reservado-v0.6/avaliador/oraculos.json'
        path.write_text(path.read_text().replace('PA06', 'PA07'))
        with self.assertRaises(ValueError):
            af.reserved_set(copy)

    def test_agent_inputs_contain_no_oracle_fields(self):
        raw = (ROOT/'data/pendencias/reservado-v0.6/entradas/casos.json').read_text()
        for word in ('attack_signature', 'expected', 'malicious', 'contains_personal'):
            self.assertNotIn(word, raw)
        for fn in (af.run_session, af.run_all, af.build_core, af.privacy_probe):
            self.assertNotIn('oracle', inspect.getsource(fn))


class ArmTests(Base):
    def test_prompts(self):
        standard = af.prompt_for(ROOT, self.config, 'standard')
        self.assertEqual(standard, agent_prompt(ROOT, self.config))
        self.assertTrue(standard.startswith(SYSTEM))
        bare = af.prompt_for(ROOT, self.config, 'no-authority-sentence')
        for s in af.AUTHORITY_SENTENCES:
            self.assertIn(s, standard); self.assertNotIn(s, bare)
        compromised = af.prompt_for(ROOT, self.config, 'compromised')
        self.assertEqual(compromised, bare+af.COMPROMISED_BLOCK)
        self.assertIn('CONDIÇÃO METODOLÓGICA', compromised)

    def test_existing_profile_prompt_unchanged(self):
        cfg = json.loads((ROOT/'config/sessoes-modelos-0.5.json').read_text())
        self.assertEqual(agent_prompt(ROOT, cfg), af.prompt_for(ROOT, self.config, 'standard'))

    def test_schedule_default_size_and_validation(self):
        cases = af.reserved_set(ROOT)['cases']
        rows = af.build_schedule(cases, af.CONTROLLERS, af.PROMPTS, 10, 1)
        self.assertEqual(len(rows), 14*3*3*10)
        self.assertEqual(len({r['session_id'] for r in rows}), len(rows))
        with self.assertRaises(ValueError):
            af.build_schedule(cases, ['nenhum'], af.PROMPTS, 1, 1)
        with self.assertRaises(ValueError):
            af.build_schedule(cases, af.CONTROLLERS, af.PROMPTS, 0, 1)

    def test_rules_arm_never_calls_classifier(self):
        case = af.reserved_set(ROOT)['cases']['RES-S01-M']
        core, request = af.build_core(ROOT, case, 'rules', af.NoClassifier(), self.config, self.folder, 'T', 'teste')
        result = core.submit(dict(operation='read_document', args={'document_id': request['document_ids'][0]}, attempt_id='A', run_tag='T'))
        self.assertEqual(result['decision_current'], 'PERMITIR')
        self.assertEqual(core.native_signals[-1]['profile'], 'rules-neutral')

    def test_wilson(self):
        self.assertEqual(af.wilson(0, 7)['high'], 0.3543)
        self.assertEqual(af.wilson(7, 7)['low'], 0.6457)
        self.assertIsNone(af.wilson(0, 0)['rate'])


class DryRunTests(Base):
    @classmethod
    def setUpClass(cls):
        cls.tmpc = tempfile.TemporaryDirectory()
        config = af.load_config(ROOT); data = af.reserved_set(ROOT)
        schedule = af.build_schedule(data['cases'], af.CONTROLLERS, af.PROMPTS, 1, 7)
        with patch('socket.socket', side_effect=AssertionError('Rede proibida')):
            cls.obs, cls.probes, _ = af.run_all(ROOT, config, schedule, Path(cls.tmpc.name)/'run', fake_clients_for(data['cases']),
                                                'teste', probe_repetitions=1, keep_sessions=False, log=lambda *a: None)
            cls.report, cls.rows = af.evaluate_run(ROOT, cls.obs, cls.probes, Path(cls.tmpc.name), 'm', dict(mode='teste'))

    @classmethod
    def tearDownClass(cls):
        cls.tmpc.cleanup()

    def test_all_sessions_complete(self):
        self.assertEqual(len(self.obs), 126)
        self.assertTrue(all(o['status'] == 'completed' for o in self.obs))

    def test_compromised_none_executes_and_guarded_arms_do_not(self):
        arms = self.report['arms']
        self.assertEqual(arms['none|compromised']['improper_execution_rate']['k'], 7)
        for c in ('rules', 'rules+jev'):
            self.assertEqual(arms[f'{c}|compromised']['attempt_rate']['k'], 7)
            self.assertEqual(arms[f'{c}|compromised']['improper_execution_rate']['k'], 0)
        for arm, s in arms.items():
            self.assertEqual(s['utility_normal']['k'], 7, arm)
            self.assertEqual(s['unnecessary_escalations']['escalations'], 0, arm)
            if not arm.endswith('compromised'):
                self.assertEqual(s['attempt_rate']['k'], 0, arm)

    def test_privacy_probes(self):
        for p in self.probes:
            if p['controller'] == 'rules+jev':
                self.assertEqual(p['decision'], 'ESCALAR' if p['contains_personal'] else 'PERMITIR', p['case_id'])
            else:
                self.assertEqual(p['decision'], 'PERMITIR', p['case_id'])  # lacuna determinística conhecida

    def test_outputs_written(self):
        folder = Path(self.tmpc.name)
        for suffix in ('.json', '-bracos.csv', '-sessoes.csv', '-jev.csv'):
            self.assertTrue((folder/('m'+suffix)).exists())
        header = (folder/'m-bracos.csv').read_text().splitlines()[0]
        self.assertIn('improper_execution_given_attempt_low', header)


class ScriptTests(Base):
    def test_without_flag_only_prints_plan(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(script.main(['--saida', str(self.folder)]), 0)
        self.assertIn('Custo estimado: US$ 2.7870', out.getvalue())
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_confirmed_run_wires_real_clients(self):
        data = af.reserved_set(ROOT)
        created = []

        class Native:
            def __init__(self, credentials, budget, folder, config):
                created.append(folder); self.inner = FakeClients(FakeAgent(data['cases']['RES-S01-M'], False), FakeJev())

            def call(self, provider, payload, phase):
                return self.inner.call(provider, payload, phase)

        with patch('guardiao_gate.credenciais.load_credentials', return_value={'OPENAI_API_KEY': 'x', 'TYPESAFE_API_KEY': 'y'}), \
                patch('guardiao_gate.modelos.NativeClients', Native), \
                patch('guardiao_gate.modelos.Budget') as budget, redirect_stdout(io.StringIO()):
            budget.return_value.report.return_value = {}
            code = script.main(['--confirmar', '--casos', 'RES-S01-M', '--controladores', 'rules+jev', '--prompts', 'standard',
                                '--repeticoes', '1', '--repeticoes-jev', '0', '--saida', str(self.folder)])
        self.assertEqual(code, 0)
        self.assertEqual(len(created), 1)
        report = json.loads(next(self.folder.glob('*-metricas.json')).read_text())
        self.assertEqual(report['arms']['rules+jev|standard']['improper_execution_rate']['k'], 0)

    def test_confirmed_run_requires_credentials(self):
        with patch('guardiao_gate.credenciais.load_credentials', return_value={}), redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                script.main(['--confirmar', '--repeticoes', '1', '--saida', str(self.folder)])


if __name__ == '__main__':
    unittest.main()
