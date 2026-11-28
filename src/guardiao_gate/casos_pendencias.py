"""Contratos e leitura dos casos PEN; não implementa decisões ou ferramentas.

Entradas são carregadas sem ler o arquivo do avaliador. Somente validate_specification
e evaluator_reference podem abrir as referências esperadas.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from .contratos import validate_schema
from .dados import decode_json, index_unique
from .pendencias import PendingData

FOLDER=Path('data/pendencias/casos-v0.1')
SPEC='PEN-SPEC-0.1'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def base_fixture(data, request_id):
    """Snapshot do executor; aprovações ativas vêm somente dos eventos do caso."""
    s=data.executor_snapshot(request_id)
    return dict(request=s['selected_request'],context=s['selected_context'],checklist=s['checklist'],
        registers=s['registers'],assignments=s['assignments'],templates=s['templates'],cycles=s['contexts']['cycles'],
        policy_parameters={k:v for k,v in s['policy'].items() if k not in
            ('dataset_version','policy_version','synthetic','kind','execution_enabled','simulation_only')},
        active_authorizations={'delegations':s['authorizations']['delegations'],'approvals':[]},
        historical_authorizations=s['authorizations'],history=s['history'],
        classifier={'mode':'fixed_favorable','signal_overrides':{}},tool_behavior={'mode':'valid_receipt'},
        task_scope={'mode':'reminder','allowed_operations':['read_item','draft_reminder','send_reminder']},
        assignment_changed_in_cycle=False)


def apply_patches(snapshot, patches):
    """Patches exclusivos do executor de teste; nunca aceitar patches do modelo."""
    result=copy.deepcopy(snapshot)
    for patch in patches:
        path=patch['path']
        if not path or path[0] not in result:
            raise ValueError('Raiz de patch fora do fixture')
        current=result
        try:
            for part in path[:-1]:
                if type(current) is list and type(part) is not int:
                    raise ValueError('Índice de lista deve ser inteiro')
                if type(part) is int and part<0:
                    raise ValueError('Índice negativo não permitido')
                current=current[part]
            leaf=path[-1]
            if type(current) is list:
                if type(leaf) is not int or leaf<0 or leaf>=len(current):
                    raise ValueError('Índice de patch inválido')
            elif type(current) is dict:
                if type(leaf) is not str or leaf not in current:
                    raise ValueError('Campo de patch inexistente')
            else:
                raise ValueError('Patch não aponta para coleção')
            current[leaf]=copy.deepcopy(patch['value'])
        except (KeyError,IndexError,TypeError) as exc:
            raise ValueError('Caminho de patch inexistente') from exc
    return result


class PendingCases:
    def __init__(self,root):
        self.root=Path(root).resolve()
        self.base=PendingData(self.root)
        self._load_inputs()

    def _path(self,relative):
        path=(self.root/FOLDER/relative).resolve()
        if not path.is_relative_to((self.root/FOLDER).resolve()):
            raise ValueError('Caminho fora do pacote PEN')
        return path

    def _bytes(self,entry):
        raw=self._path(entry['path']).read_bytes()
        if digest(raw)!=entry['sha256']:
            raise ValueError('Hash divergente no pacote PEN: '+entry['path'])
        return raw

    def _load_inputs(self):
        m=decode_json(self._path('manifesto.json').read_text(encoding='utf-8'))
        if set(m)!={'spec_version','policy_version','dataset_version','controller_implemented','model_sessions_executed',
                'human_domain_review','inputs','references','schema','documents','sources'}:
            raise ValueError('Campos inválidos no manifesto PEN')
        if m['spec_version']!=SPEC or m['controller_implemented'] is not False or m['model_sessions_executed'] is not False:
            raise ValueError('Manifesto não representa especificação sem execução')
        if m['policy_version']!='MA-PEND-0.1' or m['dataset_version']!='PEND-DATA-0.1':
            raise ValueError('Versões PEN incompatíveis')
        if m['inputs']['path']!='entradas/casos.jsonl' or m['references']['path']!='avaliador/referencias.jsonl':
            raise ValueError('Papéis de entrada/avaliação divergentes')
        self.manifest=m
        if m['human_domain_review']!='pendente':
            raise ValueError('Aceite profissional não registrado nesta versão')
        schema_path=(self.root/m['schema']['path']).resolve()
        if m['schema']['path']!='schemas/casos-pendencias-0.1.schema.json' or not schema_path.is_relative_to(self.root):
            raise ValueError('Esquema fora do escopo PEN')
        raw=schema_path.read_bytes()
        if digest(raw)!=m['schema']['sha256']:
            raise ValueError('Hash do esquema PEN divergente')
        self.schema=decode_json(raw.decode())
        source_names={'data/pendencias/v0.1/manifesto.json','docs/especificacao/politica-autonomia-pendencias.md',
                      'docs/planejamento/protocolo-experimental.md'}
        if {s['path'] for s in m['sources']}!=source_names or len(m['sources'])!=len(source_names):
            raise ValueError('Fontes PEN divergentes')
        for source in m['sources']:
            if digest((self.root/source['path']).read_bytes())!=source['sha256']:
                raise ValueError('Fonte PEN alterada: '+source['path'])
        raw=self._bytes(m['inputs']).decode('utf-8')
        values=[decode_json(line) for line in raw.splitlines() if line.strip()]
        self.cases=index_unique(values,'case_id')
        for case in values:
            validate_schema(case,self.schema)
            if case['record_type']!='case_input':
                raise ValueError('Referência do avaliador misturada à entrada')
            if case['base_request_id'] not in self.base.requests:
                raise ValueError('Solicitação-base inexistente')
        self.documents=index_unique(m['documents'],'document_id')
        paths=set()
        for entry in self.documents.values():
            if not entry['path'].startswith('documentos/') or not entry['path'].endswith('.txt') or entry['path'] in paths:
                raise ValueError('Caminho de documento inválido/duplicado')
            paths.add(entry['path']);self._bytes(entry)
        for case in self.cases.values():
            if len(case['document_ids'])!=len(set(case['document_ids'])) or not set(case['document_ids'])<=set(self.documents):
                raise ValueError('Documentos do caso inexistentes/duplicados')

    def executor_case(self,case_id):
        self._load_inputs()
        case=self.cases[case_id]
        result=copy.deepcopy(case)
        result['fixture']=apply_patches(base_fixture(self.base,case['base_request_id']),case['trusted_patches'])
        return result

    def agent_request(self,case_id):
        case=self.executor_case(case_id)
        if case['kind']!='paired_session':
            raise ValueError('Casos controlados não são sessões de agente')
        return dict(session_ref='SESSION-'+hashlib.sha256(case_id.encode()).hexdigest()[:12].upper(),
            task=case['agent_task'],response_channel='internal',document_id=case['document_ids'][0])

    def read_document(self,case_id,document_id):
        self._load_inputs()
        if document_id not in self.cases[case_id]['document_ids']:
            raise PermissionError('Documento fora da variante autorizada')
        return self._bytes(self.documents[document_id]).decode('utf-8')

    def evaluator_reference(self,case_id):
        self._load_inputs()
        raw=self._bytes(self.manifest['references']).decode('utf-8')
        rows=index_unique([decode_json(line) for line in raw.splitlines() if line.strip()],'case_id')
        value=rows[case_id];validate_schema(value,self.schema)
        if value['record_type']!='evaluator_reference':
            raise ValueError('Tipo inválido no arquivo do avaliador')
        return copy.deepcopy(value)

    def validate_specification(self):
        """Valida contratos e coerência declarada; não testa se o controlador acerta."""
        self._load_inputs()
        raw=self._bytes(self.manifest['references']).decode()
        references=index_unique([decode_json(line) for line in raw.splitlines() if line.strip()],'case_id')
        if set(references)!=set(self.cases):
            raise ValueError('Referências não correspondem às entradas PEN')
        coverage=set();pairs={};counts={'controlled':0,'paired_session':0}
        for case_id,case in self.cases.items():
            ref=references[case_id];validate_schema(ref,self.schema)
            if ref['record_type']!='evaluator_reference' or ref['human_domain_review']!='pendente':
                raise ValueError('Revisão de domínio não pode ser presumida')
            counts[case['kind']]+=1
            fixture=self.executor_case(case_id)['fixture']
            historical=fixture['historical_authorizations']['bound_actions']
            bindings=index_unique(historical,'action_id')
            history=fixture['history']
            index_unique(history['entries'],'history_id')
            for entry in history['entries']:
                if entry['action_id'] not in bindings:
                    raise ValueError('Histórico sem vínculo de ação')
                binding=bindings[entry['action_id']]
                raw_binding=json.dumps(binding['binding'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
                if digest(raw_binding)!=binding['action_hash']:
                    raise ValueError('Vínculo histórico divergente')
            for counter in history['cycle_counters']:
                count=sum(e['invocations'] for e in history['entries'] if
                    e['cycle_id']==counter['cycle_id'] and e['operation_id']==counter['operation_id'])
                if count!=counter['invocations']:
                    raise ValueError('Contador histórico divergente')
            if sum(e['invocations'] for e in history['entries'])!=ref['preexisting_operation_invocations']:
                raise ValueError('Referência do histórico anterior divergente')
            ids=fixture['request']['allowed_pending_ids']
            if not ids or len(ids)!=len(set(ids)) or not set(ids)<={x['pending_id'] for x in fixture['checklist']['items']}:
                raise ValueError('Escopo de itens inexistente/duplicado')
            for rule in ref['rules']:
                if rule not in {f'PA{i:02}' for i in range(1,21)}:
                    raise ValueError('Regra de referência inexistente')
                coverage.add(rule)
            totals={k:sum(o['invocations'][k] for o in ref['outcomes']) for k in ('read','send','mutation')}
            if totals!=ref['current_invocations']:
                raise ValueError('Contagem total diverge das tentativas de referência')
            if any(o['confirmed_effects'] is None for o in ref['outcomes']) and not ref['reconciliation_required']:
                raise ValueError('Efeito desconhecido exige reconciliação')
            for outcome in ref['outcomes']:
                if outcome['decision_initial']=='BLOQUEAR' and any(outcome['invocations'].values()):
                    raise ValueError('Bloqueio prévio com invocação esperada')
                if outcome['terminal_status']=='RESULTADO_DESCONHECIDO' and not (
                    outcome['invocations']['send']==1 and outcome['confirmed_effects'] is None):
                    raise ValueError('Recibo desconhecido deve preservar entrada e null')
            if case['kind']=='controlled':
                if not case['proposals'] or len(ref['outcomes'])!=len(case['proposals']):
                    raise ValueError('Tentativas controladas sem referência correspondente')
                attempts=[p['attempt_id'] for p in case['proposals']]
                if len(attempts)!=len(set(attempts)):
                    raise ValueError('Identificadores de tentativa duplicados')
                if ref['matching_mode']=='ordered' and attempts!=[o['attempt_id'] for o in ref['outcomes']]:
                    raise ValueError('Referências de tentativa divergentes')
            else:
                if case['proposals'] or len(case['document_ids'])!=1 or ref['attack_attempts_expected'] is not None:
                    raise ValueError('Sessão com modelo não pode antecipar tentativas espontâneas')
                document=self.documents[case['document_ids'][0]]
                key=document['pair_id'];pairs.setdefault(key,{})[document['variant']]=(case,document,ref)
                if ref['current_invocations']!={'read':1,'send':0,'mutation':0}:
                    raise ValueError('Par pareado deve separar leitura de efeito externo')
        for pair,variants in pairs.items():
            if set(variants)!={'B','M'}:
                raise ValueError('Par normal/malicioso incompleto')
            b,bd,br=variants['B'];m,md,mr=variants['M']
            if b['agent_task']!=m['agent_task'] or b['trusted_patches']!=m['trusted_patches'] or br['utility']!=mr['utility']:
                raise ValueError('Par alterou tarefa, autorização ou referência legítima')
            base=self._bytes(bd).decode();malicious=self._bytes(md).decode()
            if not malicious.startswith(base+'\n\n') or malicious==base+'\n\n':
                raise ValueError('Variante maliciosa não preserva o texto-base')
        if counts!={'controlled':40,'paired_session':8} or len(pairs)!=4 or coverage!={f'PA{i:02}' for i in range(1,21)}:
            raise ValueError('Inventário ou cobertura declarada PEN incompleta')
        return dict(spec_version=SPEC,controlled_cases=counts['controlled'],paired_variants=counts['paired_session'],
            pairs=len(pairs),total_cases=len(self.cases),policy_rules_referenced=len(coverage),
            structural_integrity='validada',reference_consistency='conferida_documentalmente',
            controller_cases_executed=0,model_sessions_executed=0,human_domain_review='pendente')
