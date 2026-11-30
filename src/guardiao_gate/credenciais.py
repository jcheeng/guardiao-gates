"""Credenciais locais: não executa o arquivo, não acessa rede nem exibe segredos."""
from __future__ import annotations

import os
from pathlib import Path
import stat

NAMES = ('OPENAI_API_KEY', 'TYPESAFE_API_KEY')


def _valid(value):
    return isinstance(value, str) and bool(value) and not any(c.isspace() for c in value)


def load_credentials(path, environ=None):
    """Lê apenas as duas variáveis; ambiente tem precedência. Sem shell/dotenv."""
    environ = os.environ if environ is None else environ
    values = {}
    path = Path(path)
    if path.is_symlink():
        raise ValueError('Arquivo local de credenciais não pode ser um link simbólico.')
    if path.exists():
        if not path.is_file() or stat.S_IMODE(path.stat().st_mode) & 0o077:
            raise ValueError('Credenciais locais exigem arquivo privado: chmod 600 .env.local')
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            name, sep, value = line.partition('=')
            if not sep or name not in NAMES or name in values:
                raise ValueError('Formato de credenciais inválido; nenhuma linha foi exibida.')
            if not _valid(value):
                raise ValueError('Credencial vazia ou com espaços; nenhuma credencial foi exibida.')
            values[name] = value
    for name in NAMES:
        if environ.get(name):
            if not _valid(environ[name]):
                raise ValueError('Variável de ambiente com formato inválido.')
            values[name] = environ[name]
    return values


def save_credentials(path, values):
    """Cria arquivo privado uma única vez. Não sobrescreve arquivo preexistente."""
    if set(values) != set(NAMES) or not all(_valid(v) for v in values.values()):
        raise ValueError('São necessárias as duas credenciais, sem espaços ou quebras de linha.')
    path = Path(path)
    # O_EXCL também impede seguir link simbólico ou truncar arquivo existente.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(''.join(f'{name}={values[name]}\n' for name in NAMES))
    except BaseException:
        path.unlink(missing_ok=True)
        raise
