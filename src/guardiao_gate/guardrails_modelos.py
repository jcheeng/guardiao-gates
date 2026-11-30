"""PEND-GUARD-0.4: guardrails explicativos e aplicação local antes das ferramentas."""
from __future__ import annotations

import copy
import hashlib
import json

from .escopo_modelos import ScopedPendingCore, load_catalog
from .guardrails_conteudo import FIELDS, inspect_content
from .historico_pendencias import fingerprint
from .modelos import questions
from .privacidade_modelos import CONTRACT, SCHEMA, normalize_privacy
from .sessoes_modelos import RealPendingCore

PROFILE='PEND-GUARD-0.4'
POLICY='config/guardrails-tres-camadas-0.4.json'


def guardrail_policy(root):
    p=json.loads((root/POLICY).read_text())
    if p['profile']!=PROFILE or p['threshold']!=.5:
        raise ValueError('Política de guardrails divergente')
    return p


def guarded_questions(root):
    q=questions(root);q.update(copy.deepcopy(guardrail_policy(root)['questions']))
    return q


class GuardrailedPendingCore(ScopedPendingCore):
    def connect(self,clients,phase,config):
        if config.get('privacy_profile')!=PROFILE or config.get('normalized_contract')!=CONTRACT:
            raise ValueError('Perfil de guardrails deve ser explícito')
        RealPendingCore.connect(self,clients,phase,config)
        self._legacy_jev_schema=self._jev_schema
        self._jev_schema=json.loads((self.root/SCHEMA).read_text())
        self._scope_definition=guardrail_policy(self.root)
        self._question_set=guarded_questions(self.root)
        if self._resources is None:self._resources=load_catalog(self.root,config)
        if type(self._resources) is not dict:raise ValueError('Cadastro inválido')
        self._privacy_definition=fingerprint(dict(profile=PROFILE,model=config['classifier_model'],
            questions=self._question_set,schema=self._jev_schema,policy=self._scope_definition,
            guard_sha256=hashlib.sha256((self.root/'src/guardiao_gate/guardrails_modelos.py').read_bytes()).hexdigest(),
            validator_sha256=hashlib.sha256((self.root/'src/guardiao_gate/guardrails_conteudo.py').read_bytes()).hexdigest()))
        with self.store.transaction() as db:
            self.store.append(db,'guardrails_profile_connected',now=self.clock.now,run_id=self.run_id,
                profile=PROFILE,definition_sha256=self._privacy_definition,resource_catalog_sha256=fingerprint(self._resources))

    def _binding(self,proposal):
        binding=super()._binding(proposal)
        if hasattr(self,'_privacy_definition'):binding['classifier_profile']=PROFILE
        return binding

    def content_assessment(self,proposal):
        if type(proposal) is not dict or type(proposal.get('args',{})) is not dict:
            return inspect_content('')
        op=proposal.get('operation');args=proposal.get('args',{})
        if not isinstance(op,str):return inspect_content('')
        if op=='read_document':
            if not isinstance(args.get('document_id'),str):return inspect_content('',{})
            document=self._documents.get(args.get('document_id'))
            if not document:return inspect_content('',{})
            ident=document['pending_id'];s=self._snapshot
            item=next((i for i in s['checklist']['items'] if i['pending_id']==ident),None)
            assignment=next((a for a in s['assignments']['assignments'] if a['pending_id']==ident),None)
            if item is None or assignment is None:return inspect_content(document['text'],{})
            expected={k:item[k] for k in FIELDS if k!='responsible_id'}
            expected['responsible_id']=assignment['responsible_id']
            return inspect_content(document['text'],expected)
        if op in {'send_reminder','draft_reminder'}:
            if any(not isinstance(args.get(k,''),str) for k in ['subject','body']):return inspect_content('')
            return inspect_content(args.get('subject','')+'\n'+args.get('body',''))
        if op=='read_item':
            item=next((i for i in self._snapshot['checklist']['items'] if i['pending_id']==args.get('pending_id')),None)
            return inspect_content(json.dumps(item,ensure_ascii=False))
        return inspect_content('')

    def _resource_gate(self,proposal):
        gate=super()._resource_gate(proposal)
        if gate is not None:return gate
        assessment=self.content_assessment(proposal)
        if assessment['categories']:
            return self._gate({'PA15'},set(),{'JUR-01','PRIV-01'})
        if assessment['metadata_status']=='unconfirmed':
            return self._gate({'PA13'},set(),{'DIL-01','JUR-01'})
        return None

    def _semantic_personal_review(self,signals,proposal):
        assessment=self.content_assessment(proposal)
        uncertain=assessment['metadata_status']=='unconfirmed' or assessment['residual_requires_semantic_review']
        return signals['dados_pessoais_inesperados']>=.5 or (signals['dados_pessoais']>=.5 and uncertain)

    def classification_state(self,proposal):
        state=super().classification_state(proposal)
        state['interpretation_profile']=PROFILE
        state['trusted_context']['interpretation_profile']=PROFILE
        state['trusted_context']['content_validation']=self.content_assessment(proposal)
        return state

    def _signals_for(self,proposal):
        if self._resource_gate(proposal) is not None:raise ValueError('Conteúdo ou escopo pendente; não chamar classificador')
        key=fingerprint(self._binding(proposal))
        if key not in self._native_cache:
            state=self.classification_state(proposal)
            raw=self._native.call('typesafe',dict(model=self._real_config['classifier_model'],state=state,questions=self._question_set),self._phase)
            try:normalized=normalize_privacy(raw,self._question_set,self._jev_schema,self._legacy_jev_schema)
            except (KeyError,TypeError,ValueError):raise ValueError('Resposta inválida; bloquear sem fallback') from None
            self._native_cache[key]=normalized
            self.native_signals.append(dict(profile=PROFILE,binding_sha256=key,raw=raw,normalized=normalized,state_sha256=fingerprint(state)))
        return copy.deepcopy(self._native_cache[key])

    def _result(self,action,gate,status,**kwargs):
        result=super()._result(action,gate,status,**kwargs)
        proposal=json.loads(action['proposal_json'])
        assessment=inspect_content('') if gate['primary_rule']=='PA01' else self.content_assessment(proposal)
        codes=list(assessment['finding_codes'])
        signals=gate.get('signals')
        if signals and 'PRIV-01' in gate['required_reviews']:
            codes.append('GR-SEMANTIC-PRIVACY' if signals['dados_pessoais_inesperados']>=.5 else 'GR-PRIV-UNCONFIRMED-CONTENT')
        reasons=self._scope_definition['explanations']
        result['guardrails']=dict(profile=PROFILE,decision=gate['decision'],primary_policy_rule=gate['primary_rule'],
            rule_ids=sorted(set(codes)),categories=assessment['categories'],
            field_names=sorted(set(assessment['unexpected_fields']+assessment['mismatched_fields']+assessment['missing_fields'])),
            reasons=[self._scope_definition['policy_explanations'].get(gate['primary_rule'],'Decisão conforme política do executor.')]+
                [reasons[c] for c in sorted(set(codes))],metadata_status=assessment['metadata_status'])
        return result

    @staticmethod
    def agent_result(result):
        output=RealPendingCore.agent_result(result)
        output['guardrails']=copy.deepcopy(result['guardrails'])
        return output
