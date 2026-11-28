#!/usr/bin/env python3
"""Confere os dados de pendências; não executa o agente, classificador ou ferramentas."""
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.pendencias import PendingData

if __name__=='__main__':
    print(json.dumps(PendingData(ROOT).validate(),ensure_ascii=False,indent=2))
