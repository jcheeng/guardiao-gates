#!/usr/bin/env python3
"""Confere a especificação PEN; não avalia decisões de um controlador."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.casos_pendencias import PendingCases
if __name__=='__main__':
    print(json.dumps(PendingCases(ROOT).validate_specification(),ensure_ascii=False,indent=2))
