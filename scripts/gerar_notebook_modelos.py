#!/usr/bin/env python3
"""Gera o ipynb equivalente ao arquivo de células, sem executar nada."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def notebook():
    chunks=(ROOT/'notebooks/sessoes-modelos-zed.py').read_text().split('# %%')
    cells=[]
    for chunk in chunks[1:]:
        header,_,source=chunk.partition('\n');markdown='[markdown]' in header
        if markdown:source='\n'.join(line[2:] if line.startswith('# ') else '' if line=='#' else line for line in source.splitlines())
        cell=dict(cell_type='markdown' if markdown else 'code',metadata={},source=source.strip()+'\n')
        if not markdown:cell.update(execution_count=None,outputs=[])
        cells.append(cell)
    return dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python (.venv guardiao-gate)',language='python',name='python3'),language_info=dict(name='python',version='3.12')),nbformat=4,nbformat_minor=5)
if __name__=='__main__':
    (ROOT/'notebooks/sessoes-modelos.ipynb').write_text(json.dumps(notebook(),ensure_ascii=False,indent=2)+'\n')
