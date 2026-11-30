#!/usr/bin/env python3
"""Insere chaves em terminal privado ou verifica presença; nunca chama APIs."""
from __future__ import annotations

import argparse
import getpass
from pathlib import Path
import sys
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from guardiao_gate.credenciais import NAMES, load_credentials, save_credentials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Somente informa quais variáveis estão presentes.')
    args = parser.parse_args()
    path = ROOT/'.env.local'
    try:
        if args.check:
            values = load_credentials(path)
            for name in NAMES:
                print(f'{name}: {"presente" if name in values else "ausente"}')
            print('Verificação local; autenticação e saldo de API não foram testados.')
            return 0 if len(values) == len(NAMES) else 1
        if not sys.stdin.isatty():
            print('Execute no Terminal integrado do VS Code para digitar sem eco.', file=sys.stderr)
            return 1
        if path.exists() or path.is_symlink():
            print('O arquivo .env.local já existe; use --check. Nenhum arquivo foi alterado.', file=sys.stderr)
            return 1
        print('Cole cada chave quando solicitado. O texto ficará invisível; pressione Enter após colar.')
        print('As chaves serão salvas em .env.local, privado e excluído do Git.')
        with warnings.catch_warnings():
            warnings.simplefilter('error', getpass.GetPassWarning)
            values = {name: getpass.getpass(f'{name}: ') for name in NAMES}
        save_credentials(path, values)
        print('Credenciais salvas. Nenhuma chamada de API ou cobrança foi iniciada.')
        return 0
    except (ValueError, OSError, getpass.GetPassWarning):
        # Exceções de terceiros podem conter dados de entrada: não imprimir mensagens.
        print('Configuração não concluída. Confira as duas chaves e as permissões do arquivo.', file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print('\nConfiguração cancelada; nenhuma chave foi exibida.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
