#!/usr/bin/env python3
"""Executa todas as células de análise em kernel local e preserva o notebook executado."""
import json,os,sys,tempfile,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from executar_notebook import _execute_cell, _reply
from jupyter_client import KernelManager

def execute():
    nb=json.loads((ROOT/'notebooks/sessoes-modelos.ipynb').read_text());manager=None;client=None
    with tempfile.TemporaryDirectory(prefix='gg-vis-',dir='/tmp') as runtime:
        try:
            manager=KernelManager(connection_file=str(Path(runtime)/'connection.json'),transport='ipc',ip=str(Path(runtime)/'sock'))
            manager.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
            manager.start_kernel(cwd=str(ROOT/'notebooks'),env=dict(os.environ, IPYTHONDIR=str(Path(runtime)/'ipython'), JUPYTER_RUNTIME_DIR=runtime, MPLCONFIGDIR=str(Path(runtime)/'mpl'), XDG_CACHE_HOME=str(Path(runtime)/'cache')))
            client=manager.blocking_client();client.start_channels();client.wait_for_ready(timeout=30)
            for cell in nb['cells']:
                if cell['cell_type']=='code':_execute_cell(client,cell,90)
            msg=client.execute('',silent=True,user_expressions={'folder':'str(PASTA_VISUAL)'})
            reply=_reply(client,msg,10)['user_expressions']['folder'];import ast
            folder=Path(ast.literal_eval(reply['data']['text/plain']))
            p=folder/'notebook.executado.ipynb';p.write_text(json.dumps(nb,ensure_ascii=False,indent=2)+'\n')
            manifest=json.loads((folder/'manifesto.json').read_text())
            manifest['artifacts'][p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
            (folder/'manifesto.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
            print(p)
            return p
        finally:
            if manager is not None and manager.has_kernel:manager.shutdown_kernel(now=True)
            if client is not None:client.stop_channels()
if __name__=='__main__':execute()
