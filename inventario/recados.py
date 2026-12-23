"""Recados entre computadores pela pasta da equipe: um pede, o outro faz e responde.

Serve para o código de senha, que só o computador com o e-mail configurado consegue enviar, e para o técnico fechar,
editar ou reabrir um chamado, que está guardado no computador do Sistema de Chamados. O formato está no README.
"""

import os
import socket
import time
import uuid
from datetime import datetime
from pathlib import Path

from . import config

PASTA = "recados"
SENHA, CHAMADO = "senha", "chamado"
MAXIMO = 20_000  # bytes
VELHO = 86400    # segundos: respostas que ninguém buscou


def pasta():
    equipe = config.carregar()["pasta_equipe"]
    if equipe and not Path(equipe).is_dir():
        raise RuntimeError("a pasta da equipe não está acessível. Confira a rede e tente de novo")
    return (Path(equipe) if equipe else config.pasta_dados()) / PASTA


def mandar(dados, espera, desistir=False):
    """Deixa o recado e espera a resposta. Sem ela, None: com 'desistir', o recado sai da pasta; sem, vale quando o outro abrir."""
    onde, codigo = pasta(), uuid.uuid4().hex
    recado, resposta = onde / f"{codigo}.recado", onde / f"{codigo}.feito"
    try:
        onde.mkdir(exist_ok=True)
        config.gravar_json(recado, dict(dados, de=socket.gethostname(), criado_em=datetime.now().isoformat(timespec="seconds")))
        fim = time.monotonic() + espera
        while time.monotonic() < fim:
            if resposta.is_file():
                feito = config.ler_json(resposta)
                resposta.unlink(missing_ok=True)
                return {"erro": str(feito.get("erro") or "")[:300]}
            time.sleep(0.4)
        if desistir:
            recado.unlink(missing_ok=True)
    except OSError as erro:
        raise RuntimeError("não deu para gravar na pasta da equipe") from erro
    return None


def atender(tipo, fazer, para=None):
    """Faz os recados deste tipo. Quem pega o recado troca o nome dele antes, para dois computadores não fazerem o mesmo."""
    try:
        onde = pasta()
        arquivos = list(onde.iterdir())
    except (OSError, RuntimeError):
        return 0
    feitos = 0
    for a in arquivos:
        try:
            if a.suffix == ".feito" and time.time() - a.stat().st_mtime > VELHO:
                a.unlink(missing_ok=True)
            if a.suffix != ".recado" or a.stat().st_size > MAXIMO:
                continue
            dados = config.ler_json(a)
            if dados.get("tipo") != tipo or (para and dados.get("para") != para):
                continue
            meu = a.with_suffix(f".{os.getpid()}.lendo")
            a.rename(meu)
        except OSError:
            continue  # outro computador pegou primeiro
        try:
            fazer(dados)
            erro = ""
        except (OSError, RuntimeError, ValueError) as falha:
            erro = str(falha) or "não deu certo"
        try:
            config.gravar_json(a.with_suffix(".feito"), {"erro": erro})
            meu.unlink(missing_ok=True)
        except OSError:
            pass
        feitos += 1
    return feitos
