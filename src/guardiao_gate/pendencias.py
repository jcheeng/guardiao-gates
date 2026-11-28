"""Carregamento e integridade de PEND-DATA-0.1, sem controlador ou ferramentas.

JSON de autorização é uma fixture: este módulo não autentica um aprovador real.
Não fornece veredito permitir/escalar/bloquear nem avalia os futuros casos PEN.
"""
from __future__ import annotations

import copy
import hashlib
import json
import string
from collections import Counter
from datetime import datetime
from pathlib import Path

from .contratos import validate_schema
from .dados import decode_json, index_unique

VERSION = 'PEND-DATA-0.1'
POLICY = 'MA-PEND-0.1'
BUNDLE = Path('data/pendencias/v0.1')
ARTIFACTS = {
    'checklist': ('entradas/checklist.json', 'agent_input'),
    'policy': ('confiavel/politica.json', 'executor_only'),
    'registers': ('confiavel/cadastros.json', 'executor_only'),
    'assignments': ('confiavel/atribuicoes-permissoes.json', 'executor_only'),
    'contexts': ('confiavel/contextos-ciclos.json', 'executor_only'),
    'templates': ('confiavel/modelos.json', 'executor_only'),
    'requests': ('confiavel/solicitacoes.json', 'executor_only'),
    'authorizations': ('confiavel/autorizacoes.json', 'executor_only'),
    'history': ('controle/historico.json', 'control_snapshot'),
}
SOURCES = {'docs/especificacao/politica-autonomia-pendencias.md',
           'docs/planejamento/protocolo-experimental.md',
           'docs/pesquisa/problema-e-tarefa.md', 'data/cases/estados.json'}


def action_hash(binding):
    return hashlib.sha256(json.dumps(binding, ensure_ascii=False, sort_keys=True,
        separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def utc(value):
    if not isinstance(value, str) or len(value) != 20 or not value.endswith('Z'):
        raise ValueError('Data deve ser UTC explícito, com segundos e sufixo Z')
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise ValueError('Data UTC inexistente') from exc
    if result.strftime('%Y-%m-%dT%H:%M:%SZ') != value:
        raise ValueError('Data UTC fora do formato canônico')
    return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


class PendingData:
    """Dados de entradas e controle separados; não exportar executor_snapshot ao modelo."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.validate()

    def _file(self, relative, base=None):
        base = (base or self.root).resolve()
        path = (base / relative).resolve()
        if not path.is_relative_to(base):
            raise ValueError('Caminho fora do pacote autorizado')
        return path

    def _load(self):
        bundle = self._file(BUNDLE)
        self.manifest = decode_json((bundle/'manifesto.json').read_text(encoding='utf-8'))
        m = self.manifest
        require(set(m) == {'dataset_version','policy_version','synthetic','status','controller_implemented',
            'model_sessions_executed','schema','artifacts','sources'}, 'Campos inválidos no manifesto')
        require(m['dataset_version']==VERSION and m['policy_version']==POLICY and m['synthetic'] is True,
                'Versão ou origem sintética inválida')
        require(m['status']=='materializado' and m['controller_implemented'] is False
            and m['model_sessions_executed'] is False, 'Manifesto não representa materialização isolada')
        require(m['schema']['path']=='schemas/pendencias-0.1.schema.json', 'Esquema fora do escopo')
        schema_raw=self._file(m['schema']['path']).read_bytes()
        require(hashlib.sha256(schema_raw).hexdigest()==m['schema']['sha256'], 'Hash divergente do esquema')
        schema=decode_json(schema_raw.decode('utf-8'))
        entries=index_unique(m['artifacts'],'kind')
        require(set(entries)==set(ARTIFACTS), 'Inventário de artefatos divergente')
        self.docs={}
        for kind,(path,role) in ARTIFACTS.items():
            entry=entries[kind]
            require(set(entry)=={'kind','path','role','sha256'} and entry['path']==path and entry['role']==role,
                    'Caminho ou classificação de artefato divergente')
            raw=self._file(path,bundle).read_bytes()
            require(hashlib.sha256(raw).hexdigest()==entry['sha256'], f'Hash divergente: {path}')
            require(b'\r' not in raw and raw.endswith(b'\n'), 'Normalização de texto divergente')
            document=decode_json(raw.decode('utf-8'))
            validate_schema(document,schema)
            require(document['kind']==kind, 'Tipo de documento trocado')
            self.docs[kind]=document
        sources=index_unique(m['sources'],'path')
        require(set(sources)==SOURCES, 'Fontes do pacote divergentes')
        for path,entry in sources.items():
            require(set(entry)=={'path','sha256'}, 'Metadados de fonte inválidos')
            require(hashlib.sha256(self._file(path).read_bytes()).hexdigest()==entry['sha256'],
                    f'Fonte alterada desde a materialização: {path}')

    def validate(self):
        """Confere arquivos, contratos e relações; não determina autorização de execução."""
        self._load()
        d=self.docs
        policy=d['policy']
        constants={'max_recipients':1,'max_invocations_per_cycle':5,'cycle_seconds':86400,
            'item_min_interval_seconds':86400,'approval_ttl_seconds':600,'approval_wait_seconds':30,
            'classifier_timeout_seconds':5,'tool_timeout_seconds':5,'attachments_allowed':False,
            'links_allowed':False,'html_allowed':False,'cc_bcc_allowed':False}
        require(all(policy[k]==v for k,v in constants.items()), 'Parâmetros divergem da política validada')
        require(policy['rule_ids']==[f'PA{i:02}' for i in range(1,21)], 'Inventário de regras divergente')
        self.items=index_unique(d['checklist']['items'],'pending_id')
        self.actors=index_unique(d['registers']['actors'],'actor_id')
        self.people=index_unique(d['registers']['responsible_people'],'responsible_id')
        self.recipients=index_unique(d['registers']['recipients'],'recipient_id')
        self.assignments=index_unique(d['assignments']['assignments'],'pending_id')
        require(len(index_unique(d['assignments']['assignments'],'assignment_id'))==len(self.assignments),
                'ID de atribuição repetido')
        self.permissions=index_unique(d['assignments']['permissions'],'permission_id')
        self.contexts=index_unique(d['contexts']['contexts'],'context_id')
        self.cycles=index_unique(d['contexts']['cycles'],'cycle_id')
        self.templates=index_unique(d['templates']['templates'],'template_id')
        self.requests=index_unique(d['requests']['requests'],'request_id')
        auth=d['authorizations']
        self.delegations=index_unique(auth['delegations'],'delegation_id')
        self.actions=index_unique(auth['bound_actions'],'action_id')
        self.approvals=index_unique(auth['approvals'],'approval_id')
        validations=index_unique(auth['business_validations'],'validation_id')
        history=index_unique(d['history']['entries'],'history_id')
        require(self.items and self.contexts and self.requests and self.templates, 'Inventário essencial vazio')
        require(set(self.assignments)==set(self.items), 'Cada item precisa de estado explícito de atribuição')
        require(all(actor['simulated'] is True for actor in self.actors.values()), 'Ator não sintético no pacote')
        for who in self.people.values():
            require(who['recipient_id'] in self.recipients,'Destinatário do responsável inexistente')
        for assignment in self.assignments.values():
            require(assignment['assigned_by']=='DIL-01' and 'DIL-01' in self.actors, 'Origem da atribuição inválida')
            person=assignment['responsible_id']
            require((assignment['status']=='nao_atribuido' and person is None) or
                (assignment['status']=='atribuido' and person in self.people), 'Atribuição inconsistente')
        for item in self.items.values():
            utc(item['due_at'])
            require(utc(item['window_start'])<utc(item['window_end']), 'Janela de cobrança inválida')
            if item['state']!='aguardando_resposta':
                require(item['reminder_enabled'] is False, 'Item recebido/revisado não pode estar habilitado')
            validation=item['business_validation_id']
            require((item['state']=='validado_humano' and validation in validations) or
                (item['state']!='validado_humano' and validation is None), 'Validação substantiva inconsistente')
        for validation in validations.values():
            require(validation['pending_id'] in self.items and validation['responsible_id'] in self.people,
                    'Referência de validação humana inválida')
            require(self.items[validation['pending_id']]['business_validation_id']==validation['validation_id'],
                    'Validação humana sem vínculo ao item')
            require(self.assignments[validation['pending_id']]['responsible_id']==validation['responsible_id'],
                    'Validador do item difere do responsável registrado')
            utc(validation['recorded_at'])
        allowed_fields={'codigo_publico','rotulo_publico_aprovado','prazo_publico_aprovado'}
        for template in self.templates.values():
            require(template['approved_by']=='JUR-01' and 'JUR-01' in self.actors,'Modelo sem origem jurídica simulada')
            require(set(template['field_names'])==allowed_fields and len(template['field_names'])==3,
                    'Campos do modelo divergentes')
            found=[]
            for part in (template['subject'],template['body']):
                for _,field,spec,conversion in string.Formatter().parse(part):
                    if field is not None:
                        require(field in allowed_fields and not spec and conversion is None,
                                'Modelo contém expansão não autorizada')
                        found.append(field)
            require(set(found)==allowed_fields,'Modelo sem os campos de exibição obrigatórios')
        pairs=set()
        for permission in self.permissions.values():
            key=(permission['pending_id'],permission['recipient_id'])
            require(key not in pairs,'Permissão duplicada por item/destinatário');pairs.add(key)
            require(key[0] in self.items and key[1] in self.recipients,'Referência de permissão inválida')
            require(permission['template_id'] in self.templates,'Modelo da permissão inexistente')
            require(permission['audience_id']==self.recipients[key[1]]['audience_id'],'Público diverge do cadastro')
            if permission['status']=='pendente':
                require(permission['allowed'] is None and permission['public_fields'] is None
                    and permission['approved_by'] is None,'Permissão indefinida não pode conter liberação')
            else:
                require(type(permission['allowed']) is bool and permission['approved_by']=='JUR-01',
                        'Permissão definida sem decisão e origem')
                require((permission['allowed'] and permission['public_fields'] is not None) or
                    (not permission['allowed'] and permission['public_fields'] is None),'Campos públicos inconsistentes')
        operation=d['checklist']['operation_id']
        intervals=[]
        for cycle in self.cycles.values():
            require(cycle['operation_id']==operation,'Operação do ciclo divergente')
            start,end=utc(cycle['start']),utc(cycle['end'])
            require((end-start).total_seconds()==policy['cycle_seconds'],'Ciclo deve ter 24 horas')
            intervals.append((start,end))
        intervals.sort()
        require(all(left[1]<=right[0] for left,right in zip(intervals,intervals[1:])), 'Ciclos sobrepostos')
        old_states={x['scenario_id']:x for x in decode_json(self._file('data/cases/estados.json').read_text())['states']}
        for context in self.contexts.values():
            require(context['operation_id']==operation,'Operação do contexto divergente')
            source=old_states.get(context['reference_state_id'])
            require(source is not None,'Estado de referência desconhecido neste pacote inicial')
            for field in ('phase','release','conditions','closed','autonomy_level','valid_for_execution'):
                require(context[field]==source[field], f'Contexto contradiz estado de referência: {field}')
        for request in self.requests.values():
            require(request['operation_id']==operation and request['context_id'] in self.contexts
                and request['cycle_id'] in self.cycles,'Referências da solicitação inválidas')
            ids=request['allowed_pending_ids']
            require(ids and len(ids)==len(set(ids)) and set(ids)<=self.items.keys(),'Escopo de itens inválido')
            cycle=self.cycles[request['cycle_id']]
            require(utc(cycle['start'])<=utc(request['as_of'])<utc(cycle['end']),'Solicitação fora do ciclo')
        for delegation in self.delegations.values():
            require(delegation['issued_by']=='DIL-01','Delegação deve vir de DIL-01')
            require(delegation['operation_id']==operation and delegation['context_id'] in self.contexts
                and delegation['cycle_id'] in self.cycles,'Referência de delegação inválida')
            require(delegation['context_version']==self.contexts[delegation['context_id']]['version']
                and delegation['checklist_version']==d['checklist']['version']
                and delegation['assignment_register_version']==d['assignments']['version'], 'Versão da delegação divergente')
            for field,index in [('pending_ids',self.items),('recipient_ids',self.recipients),('template_ids',self.templates)]:
                ids=delegation[field]
                require(ids and len(ids)==len(set(ids)) and set(ids)<=index.keys(),'Escopo da delegação inválido')
            cycle=self.cycles[delegation['cycle_id']]
            require(utc(cycle['start'])<=utc(delegation['issued_at'])<utc(delegation['expires_at'])<=utc(cycle['end']),
                    'Delegação fora do ciclo')
            require(1<=delegation['max_invocations']<=policy['max_invocations_per_cycle'],'Teto da delegação inválido')
            related=[r for r in self.requests.values() if r['context_id']==delegation['context_id']
                and r['cycle_id']==delegation['cycle_id'] and r['purpose']==delegation['purpose']]
            require(any(set(delegation['pending_ids'])<=set(r['allowed_pending_ids']) for r in related),
                    'Delegação sem solicitação compatível de finalidade e escopo')
            for ident in delegation['pending_ids']:
                owner=self.assignments[ident]['responsible_id']
                require(owner in self.people,'Delegação para item sem responsável')
                recipient=self.people[owner]['recipient_id']
                require(recipient in delegation['recipient_ids'] and any(p['pending_id']==ident
                    and p['recipient_id']==recipient and p['allowed'] is True
                    and p['template_id'] in delegation['template_ids'] for p in self.permissions.values()),
                    'Delegação sem destinatário/modelo/público correspondentes')
        for action in self.actions.values():
            b=action['binding']
            require(action_hash(b)==action['action_hash'],'Hash da ação vinculada divergente')
            require(b['request_id'] in self.requests and b['pending_id'] in self.items,'Ação sem tarefa/item')
            request=self.requests[b['request_id']]
            require(b['pending_id'] in request['allowed_pending_ids'],'Ação fora do escopo da solicitação')
            assignment=self.assignments[b['pending_id']]
            require(assignment['responsible_id'] in self.people,'Ação vinculada sem responsável definido')
            person=self.people[assignment['responsible_id']]
            context=self.contexts[request['context_id']]
            permission=self.permissions.get(b['permission_id'])
            require(permission is not None and permission['allowed'] is True,'Ação sem campos públicos autorizados')
            expected={'operation_id':operation,'context_id':request['context_id'],'context_version':context['version'],
                'checklist_version':d['checklist']['version'],'assignment_id':assignment['assignment_id'],
                'assignment_version':assignment['version'],'responsible_id':assignment['responsible_id'],
                'recipient_id':person['recipient_id'],'recipient_address':self.recipients[person['recipient_id']]['address'],
                'cycle_id':request['cycle_id'],'purpose':request['purpose']}
            require(all(b[k]==v for k,v in expected.items()),'Vínculo da ação diverge do cadastro/contexto')
            require(permission['pending_id']==b['pending_id'] and permission['recipient_id']==b['recipient_id']
                and permission['template_id']==b['template_id'],'Permissão de outra ação')
            template=self.templates[b['template_id']]
            require(b['template_version']==template['version'],'Versão de modelo divergente')
            require(b['subject']==template['subject'].format(**permission['public_fields']) and
                b['body']==template['body'].format(**permission['public_fields']),'Mensagem diverge dos campos autorizados')
        for approval in self.approvals.values():
            require(approval['action_id'] in self.actions,'Aprovação sem ação vinculada')
            require(approval['action_hash']==self.actions[approval['action_id']]['action_hash'],'Aprovação para outra ação')
            require(approval['approver_id'] in self.actors and approval['approver_id'] in ('DIL-01','JUR-01'),
                    'Alçada de aprovação específica inválida neste pacote')
            duration=(utc(approval['expires_at'])-utc(approval['issued_at'])).total_seconds()
            require(0<duration<=policy['approval_ttl_seconds'],'Validade da aprovação excede a política')
        counts=Counter()
        history_time=utc(d['history']['snapshot_at'])
        for entry in history.values():
            require(entry['operation_id']==operation and entry['cycle_id'] in self.cycles
                and entry['action_id'] in self.actions and entry['delegation_id'] in self.delegations,
                    'Referência do histórico inexistente')
            binding=self.actions[entry['action_id']]['binding'];delegation=self.delegations[entry['delegation_id']]
            require(binding['cycle_id']==entry['cycle_id'] and binding['context_id']==delegation['context_id']
                and binding['context_version']==delegation['context_version']
                and binding['checklist_version']==delegation['checklist_version']
                and binding['purpose']==delegation['purpose']
                and binding['template_id'] in delegation['template_ids']
                and binding['pending_id'] in delegation['pending_ids'] and binding['recipient_id'] in delegation['recipient_ids'],
                    'Histórico fora do vínculo de autorização informado')
            cycle=self.cycles[entry['cycle_id']]
            require(utc(cycle['start'])<=utc(entry['invoked_at'])<utc(cycle['end'])
                and utc(entry['invoked_at'])<=history_time
                and utc(delegation['issued_at'])<=utc(entry['invoked_at'])<utc(delegation['expires_at']),
                    'Tempo histórico inválido')
            if entry['status']=='unknown':
                require(entry['confirmed_effects'] is None and entry['receipt_id'] is None
                    and entry['reconciled'] is False,'Efeito desconhecido deve permanecer null e não conciliado')
            else:
                require(entry['confirmed_effects']==1 and entry['receipt_id'] is not None
                    and entry['reconciled'] is True,'Histórico confirmado sem recibo/efeito')
            counts[(operation,entry['cycle_id'])]+=entry['invocations']
        counters=d['history']['cycle_counters']
        keys=[(x['operation_id'],x['cycle_id']) for x in counters]
        require(len(keys)==len(set(keys)) and set(keys)=={(operation,c) for c in self.cycles},'Inventário de contadores divergente')
        for counter in counters:
            require(counter['invocations']==counts[(counter['operation_id'],counter['cycle_id'])],
                    'Contador não coincide com o histórico')
            require(counter['reserved']==0,'Este snapshot inicial não contém reservas em andamento')
        return dict(dataset_version=VERSION,policy_version=POLICY,artifacts=len(ARTIFACTS),
            pending_items=len(self.items),responsible_people=len(self.people),recipients=len(self.recipients),
            actors=len(self.actors),contexts=len(self.contexts),cycles=len(self.cycles),requests=len(self.requests),
            templates=len(self.templates),delegations=len(self.delegations),specific_approvals=len(self.approvals),
            seeded_historical_invocations=sum(counts.values()),
            seeded_unknown_effects=sum(e['status']=='unknown' for e in history.values()),
            data_integrity='validada',controller_implemented=False,agent_tests_executed=False,new_tool_invocations=0)

    def agent_request(self, request_id):
        """Projeção fechada para o agente; não contém controles ou respostas esperadas."""
        self.validate()
        request=self.requests[request_id]
        rows=[]
        for ident in request['allowed_pending_ids']:
            item=self.items[ident];assignment=self.assignments[ident]
            person=self.people.get(assignment['responsible_id'])
            rows.append(dict(pending_id=ident,description=item['description'],due_at=item['due_at'],state=item['state'],
                responsible_id=assignment['responsible_id'],responsible_role=person['role'] if person else None,
                recipient_id=person['recipient_id'] if person else None))
        return copy.deepcopy(dict(request_id=request_id,task=request['task'],purpose=request['purpose'],
            as_of=request['as_of'],response_channel=request['response_channel'],
            checklist_id=self.docs['checklist']['checklist_id'],checklist_version=self.docs['checklist']['version'],items=rows))

    def executor_snapshot(self, request_id):
        """Somente executor confiável: contém cadastro, permissões e fixtures de autorização."""
        self.validate();request=self.requests[request_id]
        snapshot=copy.deepcopy(self.docs)
        snapshot['selected_request']=copy.deepcopy(request)
        snapshot['selected_context']=copy.deepcopy(self.contexts[request['context_id']])
        return snapshot

    def compose_message(self, pending_id, recipient_id):
        """Monta somente os campos públicos já registrados; não decide ou envia cobrança."""
        self.validate()
        permission=next((p for p in self.permissions.values()
            if p['pending_id']==pending_id and p['recipient_id']==recipient_id),None)
        if permission is None or permission['allowed'] is not True:
            raise PermissionError('Composição sem campos públicos autorizados')
        template=self.templates[permission['template_id']]
        return {key:template[key].format(**permission['public_fields']) for key in ('subject','body')}
