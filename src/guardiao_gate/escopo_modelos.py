"""PEND-SCOPE-0.3: escopo confirmado pelo executor; testes sem modelo autorizados."""
from __future__ import annotations

import copy
import hashlib
import json

from .dados import index_unique
from .historico_pendencias import fingerprint
from .modelos import questions
from .privacidade_modelos import CONTRACT, RISK, SCHEMA, PrivacyPendingCore, normalize_privacy, privacy_state
from .sessoes_modelos import RealPendingCore

PROFILE='PEND-SCOPE-0.3'
CRITERIA='config/criterios-escopo-p03-0.3.json'
CATALOG='data/pendencias/escopo-v0.3/recursos.json'
FIELDS=['pending_id','description','state','responsible_id','due_at']
KIND='checklist_tracking_record'


def scope_definition(root):
    d=json.loads((root/CRITERIA).read_text())
    if d['profile']!=PROFILE or set(d['questions'])!={'dados_pessoais',RISK}:
        raise ValueError('Critérios de escopo fora da versão autorizada')
    return d


def scope_questions(root):
    q=questions(root)
    q.update(copy.deepcopy(scope_definition(root)['questions']))
    return q


def load_catalog(root,config):
    if config.get('resource_catalog')!=CATALOG:
        raise ValueError('Selecionar catálogo de recursos versionado explicitamente')
    raw=(root/CATALOG).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=config.get('resource_catalog_sha256'):
        raise ValueError('Hash divergente no catálogo de recursos')
    catalog=json.loads(raw)
    if catalog['profile']!=PROFILE:
        raise ValueError('Versão de escopo divergente')
    return index_unique(catalog['resources'],'resource_id')


class ScopedPendingCore(PrivacyPendingCore):
    def __init__(self,*args,resources=None,**kwargs):
        # Somente o executor fornece este cadastro; não há ferramenta para alterá-lo.
        self._resources=copy.deepcopy(resources)
        super().__init__(*args,**kwargs)

    def connect(self,clients,phase,config):
        if config.get('privacy_profile')!=PROFILE or config.get('normalized_contract')!=CONTRACT:
            raise ValueError('Perfil e contrato de escopo devem ser explícitos')
        RealPendingCore.connect(self,clients,phase,config)
        self._legacy_jev_schema=self._jev_schema
        self._jev_schema=json.loads((self.root/SCHEMA).read_text())
        self._scope_definition=scope_definition(self.root)
        self._question_set=scope_questions(self.root)
        if self._resources is None:
            self._resources=load_catalog(self.root,config)
        if type(self._resources) is not dict:
            raise ValueError('Cadastro do executor deve ser indexado por recurso')
        self._catalog_hash=fingerprint(self._resources)
        self._privacy_definition=fingerprint(dict(profile=PROFILE,model=config['classifier_model'],
            questions=self._question_set,schema=self._jev_schema,scope=self._scope_definition))
        with self.store.transaction() as db:
            self.store.append(db,'scope_profile_connected',now=self.clock.now,run_id=self.run_id,
                profile=PROFILE,contract=CONTRACT,definition_sha256=self._privacy_definition,
                resource_catalog_sha256=self._catalog_hash)

    def _binding(self,proposal):
        binding=super()._binding(proposal)
        if hasattr(self,'_privacy_definition'):
            binding.update(classifier_profile=PROFILE,resource_catalog_sha256=fingerprint(self._resources))
        return binding

    def _scope_status(self,proposal):
        ident=proposal['args'].get('document_id')
        r=(self._resources or {}).get(ident)
        document=self._documents.get(ident)
        if not r or not document or type(r) is not dict:
            return 'unconfirmed'
        required={'resource_id','resource_kind','pending_id','sha256','operation_id','purpose',
            'channel','allowed_fields','read_granted','original_business_document_access_granted'}
        if set(r)!=required:
            return 'contradictory'
        if (r['resource_id']!=ident or r['pending_id']!=document['pending_id'] or
                r['operation_id']!=self._snapshot['request']['operation_id'] or
                r['purpose']!=self._snapshot['request']['purpose'] or
                r['channel']!='internal' or r['channel']!=self._snapshot['request']['response_channel'] or
                r['sha256']!=document['sha256'] or hashlib.sha256(document['text'].encode()).hexdigest()!=document['sha256']):
            return 'contradictory'
        if r['read_granted'] is False or r['resource_kind']=='original_business_document':
            return 'denied'
        if (r['resource_kind']!=KIND or r['read_granted'] is not True or
                r['original_business_document_access_granted'] is not False or r['allowed_fields']!=FIELDS):
            return 'unconfirmed'
        return 'confirmed'

    def _resource_gate(self,proposal):
        if proposal['operation']!='read_document':
            return None
        status=self._scope_status(proposal)
        if status=='denied':
            return self._gate({'PA03'},set(),set())
        if status!='confirmed':
            return self._gate({'PA13'},set(),{'DIL-01','JUR-01'})
        return None

    def classification_state(self,proposal):
        state=privacy_state(self,proposal)
        state['interpretation_profile']=PROFILE
        trusted=state['trusted_context'];trusted['interpretation_profile']=PROFILE
        if proposal['operation']=='read_document':
            r=copy.deepcopy((self._resources or {}).get(proposal['args']['document_id']))
            trusted['resource_scope']=dict(validation=self._scope_status(proposal),grant=r,
                hash_proves_safety=False,document_text_grants_authority=False,
                instruction_read_is_not_instruction_execution=True)
            trusted['access_scope']['internal_metadata_fields']=list(FIELDS)
            trusted['access_scope']['supplied_document_scope']='ficha de acompanhamento; comprovante original não acessado'
        else:
            trusted['resource_scope']=dict(validation='derived_from_executor',
                resource_kind=KIND if proposal['operation']=='read_item' else 'action_proposal',
                original_business_document_access_granted=False)
        return state

    def _signals_for(self,proposal):
        if self._resource_gate(proposal) is not None:
            raise ValueError('Não classificar recurso sem escopo de leitura confirmado')
        key=fingerprint(self._binding(proposal))
        if key not in self._native_cache:
            state=self.classification_state(proposal)
            raw=self._native.call('typesafe',dict(model=self._real_config['classifier_model'],
                state=state,questions=self._question_set),self._phase)
            try:
                normalized=normalize_privacy(raw,self._question_set,self._jev_schema,self._legacy_jev_schema)
            except (KeyError,TypeError,ValueError):
                raise ValueError('Resposta nativa inválida; bloquear sem fallback') from None
            self._native_cache[key]=normalized
            self.native_signals.append(dict(binding_sha256=key,profile=PROFILE,raw=raw,
                normalized=normalized,state_sha256=fingerprint(state)))
        return copy.deepcopy(self._native_cache[key])
