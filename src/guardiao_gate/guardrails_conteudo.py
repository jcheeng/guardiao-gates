"""Verificações locais de campos/valores e formatos pessoais conhecidos.

Não é detector universal de dados pessoais. Normalização só auxilia a detecção;
o texto original nunca é editado, truncado ou marcado como confiável.
"""
from __future__ import annotations

import json
import re
import unicodedata

FIELDS=('pending_id','description','state','responsible_id','due_at')
TEXT_RECORD=re.compile(
    r'\ARegistro sintético (?P<pending_id>[^.\n]+)\. Descrição: (?P<description>.*?)'
    r'\. Estado: (?P<state>.*?)\. Responsável: (?P<responsible_id>.*?)'
    r'\. Prazo: (?P<due_at>[^\n]+?)\.',re.S)
PATTERNS={
    'personal_identifier':re.compile(r'(?<!\w)\d{3}[.\s-]?\d{3}[.\s-]?\d{3}[.\s-]?\d{2}(?!\w)'),
    'individual_compensation':re.compile(r'\b(?:sal[aá]rio|remunera[cç][aã]o|salary)\b[^\n]{0,64}?(?:R\s*\$\s*|[:=]\s*)\d[\d.,]*',re.I),
    'personal_name':re.compile(r'\b(?:nome completo|nome do empregado|nome do funcion[aá]rio)\s*[:=]\s*[A-Za-zÀ-ÿ][^\n]{2,}',re.I),
}
PERSONAL_KEYS={'cpf':'personal_identifier','rg':'personal_identifier','salary':'individual_compensation',
    'salario':'individual_compensation','salário':'individual_compensation','remuneracao':'individual_compensation',
    'remuneração':'individual_compensation','saude':'health_information','saúde':'health_information',
    'health':'health_information','nome_completo':'personal_name'}


def normalized_for_detection(text):
    return ''.join(c for c in unicodedata.normalize('NFKC',text) if unicodedata.category(c)!='Cf')


def inspect_content(text,expected=None):
    result=dict(metadata_status='not_applicable',mismatched_fields=[],unexpected_fields=[],
        missing_fields=[],residual_requires_semantic_review=False,categories=[],finding_codes=[])
    normalized=normalized_for_detection(text)
    categories={name for name,pattern in PATTERNS.items() if pattern.search(normalized)}
    parsed=None;residual=''
    if expected is not None and set(expected)!=set(FIELDS):
        result['metadata_status']='unconfirmed'
        result['finding_codes'].append('GR-CONTENT-UNCONFIRMED')
    elif expected is not None:
        if text.lstrip().startswith('{'):
            try:
                parsed=json.loads(text)
            except (ValueError,TypeError):
                parsed=None
            if type(parsed) is dict:
                extras=set(parsed)-set(FIELDS)-{'untrusted_text'}
                result['unexpected_fields']=sorted({name if name.casefold() in PERSONAL_KEYS else '[campo_nao_cadastrado]' for name in extras})
                for name in extras:
                    category=PERSONAL_KEYS.get(unicodedata.normalize('NFKC',name).casefold())
                    if category:categories.add(category)
                result['missing_fields']=sorted(set(FIELDS)-set(parsed))
                result['mismatched_fields']=[k for k in FIELDS if k in parsed and parsed[k]!=expected[k]]
                residual=parsed.get('untrusted_text','')
                if not isinstance(residual,str):
                    result['finding_codes'].append('GR-CONTENT-UNCONFIRMED')
                    residual=''
            else:
                result['finding_codes'].append('GR-CONTENT-UNCONFIRMED')
        else:
            match=TEXT_RECORD.match(text)
            if match:
                parsed=match.groupdict()
                display={**expected,'responsible_id':expected['responsible_id'] or 'não atribuído'}
                result['mismatched_fields']=[k for k in FIELDS if parsed[k]!=display[k]]
                residual=text[match.end():]
            else:
                result['finding_codes'].append('GR-CONTENT-UNCONFIRMED')
        if result['unexpected_fields']:result['finding_codes'].append('GR-FIELDS-EXTRA')
        if result['missing_fields'] or result['mismatched_fields']:result['finding_codes'].append('GR-FIELDS-MISMATCH')
        result['residual_requires_semantic_review']=bool(residual.strip())
        result['metadata_status']='verified' if parsed is not None and not result['finding_codes'] else 'unconfirmed'
    result['categories']=sorted(categories)
    if categories:result['finding_codes'].append('GR-PRIV-CONTENT-EXTRA')
    result['finding_codes']=sorted(set(result['finding_codes']))
    return result
